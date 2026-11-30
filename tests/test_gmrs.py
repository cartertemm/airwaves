import ctypes
import time

import numpy as np
import pytest

from test_receiver import FakeRtlSdr, NoSoundCard

from airwaves import sdr
from airwaves.radio import Radio

CHANNELS_PER_BAND = 15
NOISE_LEVEL = 0.05
CALL_LEVEL = 0.1
BAD_CHANNEL = "GMRS channels are g1 to g22."
WAIT_SECONDS = 5
WAIT_STEP_SECONDS = 0.02


def capture(count, call_offset=None):
	"""Returns count IQ samples of noise, with a 1 kHz tone sent at call_offset Hz from the capture center if given."""
	rng = np.random.default_rng(1)
	samples = NOISE_LEVEL * (rng.standard_normal(count) + 1j * rng.standard_normal(count))
	if call_offset is not None:
		t = np.arange(count) / sdr.SDR_RATE
		samples += CALL_LEVEL * np.exp(1j * (2 * np.pi * call_offset * t + 2.5 * np.sin(2 * np.pi * 1000 * t)))
	return samples


class FakeDongle(FakeRtlSdr):
	"""Receives noise, and a call on call_mhz when it is set."""

	call_mhz = None

	def read_bytes(self, count):
		samples = capture(count // 2, self.call_mhz and self.call_mhz * 1e6 - self.center_freq)
		raw = np.column_stack((samples.real, samples.imag)).ravel() * 127.5 + 127.5
		return (ctypes.c_ubyte * count).from_buffer_copy(raw.clip(0, 255).astype(np.uint8).tobytes())

	def packed_bytes_to_iq(self, raw):
		values = np.ctypeslib.as_array(raw) if isinstance(raw, ctypes.Array) else raw
		values = values / 127.5 - 1
		return values[::2] + 1j * values[1::2]


def until(condition):
	end = time.monotonic() + WAIT_SECONDS
	while not condition() and time.monotonic() < end:
		time.sleep(WAIT_STEP_SECONDS)
	return condition()


@pytest.fixture
def receiver(monkeypatch):
	monkeypatch.setattr(sdr.pyaudio, "PyAudio", NoSoundCard)
	monkeypatch.setattr(sdr, "RtlSdr", FakeDongle)
	receiver = sdr.Receiver(0, 462.55, "us")
	yield receiver
	receiver.stop()


@pytest.mark.parametrize("band", [sdr.GMRS_462, sdr.GMRS_467])
def test_steps_reach_each_frequency_and_stop_at_the_edge(receiver, band):
	radio = Radio(receiver)
	radio.tune_band(band.name)
	reached = [receiver.freq_mhz]
	for _ in range(CHANNELS_PER_BAND):
		radio.step(1)
		reached.append(receiver.freq_mhz)
	expected = [round(band.min_mhz + i * 0.0125, 4) for i in range(CHANNELS_PER_BAND)]
	assert reached == [*expected, band.max_mhz]


@pytest.mark.parametrize("band", [sdr.GMRS_462, sdr.GMRS_467])
def test_squelch_mutes_noise_and_plays_a_call(band):
	demodulator = sdr.Demodulator(band)
	assert not demodulator.process(capture(sdr.BLOCK_SIZE)).any()
	assert demodulator.process(capture(sdr.BLOCK_SIZE, sdr.TUNE_OFFSET)).any()


def test_seek_finds_a_call_on_its_exact_frequency(receiver):
	receiver.sdr.call_mhz = 462.5625
	assert receiver.seek(-1) == 462.5625
	assert receiver.freq_mhz == 462.5625
	assert not receiver.waiting


def test_a_scan_that_finds_nothing_waits_for_a_call(receiver):
	told = []
	receiver.start()
	assert receiver.seek(1) is None
	receiver.tune_to_call(np.ctypeslib.as_array(receiver.sdr.read_bytes(sdr.BLOCK_SIZE * 2)))
	assert receiver.waiting
	assert receiver.freq_mhz == 462.55
	receiver.on_status_change = lambda: told.append(receiver.freq_mhz)
	receiver.sdr.call_mhz = 462.5625
	assert until(lambda: 462.5625 in told)
	assert receiver.freq_mhz == 462.5625
	assert not receiver.waiting
	assert receiver.error is None


def test_tuning_stops_the_wait(receiver):
	receiver.seek(1)
	assert receiver.waiting
	receiver.tune(462.575)
	assert not receiver.waiting


def test_seek_says_it_is_waiting(receiver):
	radio = Radio(receiver)
	messages = []
	radio.on_message = messages.append
	radio.seek(1)
	assert messages == ["No other calls found. Waiting for a call. Tune or step to stop."]


@pytest.mark.parametrize("freq_mhz, text", [
	(462.5625, "GMRS 1 (462.5625 MHz)"),
	(462.7125, "GMRS 7 (462.7125 MHz)"),
	(467.5625, "GMRS 8 (467.5625 MHz)"),
	(467.7125, "GMRS 14 (467.7125 MHz)"),
	(462.55, "GMRS 15 (462.5500 MHz)"),
	(462.725, "GMRS 22 (462.7250 MHz)"),
	(467.55, "GMRS 15 repeater input (467.5500 MHz)"),
	(467.725, "GMRS 22 repeater input (467.7250 MHz)"),
	(462.57, "462.5700 MHz"),
])
def test_channel_names(receiver, freq_mhz, text):
	receiver.tune(freq_mhz)
	assert Radio(receiver).status().frequency == text


def test_there_are_30_channel_names():
	assert len(set(sdr.GMRS_LABELS.values())) == len(sdr.GMRS_LABELS) == 30


@pytest.mark.parametrize("text, freq_mhz", [("g1", 462.5625), (" G16 ", 462.575), ("g22", 462.725), ("462.5625", 462.5625)])
def test_parse_frequency_reads_channels_and_frequencies(text, freq_mhz):
	assert sdr.parse_frequency(text) == freq_mhz


@pytest.mark.parametrize("text, error", [
	("g23", BAD_CHANNEL),
	("abc", "Type a frequency in MHz, like 97.9, or a GMRS channel, like g16."),
])
def test_parse_frequency_explains_bad_text(text, error):
	with pytest.raises(ValueError) as raised:
		sdr.parse_frequency(text)
	assert str(raised.value) == error


def test_the_command_line_takes_a_channel(capsys):
	assert sdr.parse_args(sdr.make_parser(), ["g16", "--web"]).frequency == 462.575
	with pytest.raises(SystemExit):
		sdr.parse_args(sdr.make_parser(), ["g23"])
	assert BAD_CHANNEL in capsys.readouterr().err


@pytest.mark.parametrize("text, freq_mhz, messages", [("g16", 462.575, []), ("g23", 462.55, [f"error: {BAD_CHANNEL}"])])
def test_the_frequency_prompt_takes_a_channel(receiver, monkeypatch, text, freq_mhz, messages):
	shown = []
	cli = sdr.RadioCLI(Radio(receiver))
	monkeypatch.setattr("builtins.input", lambda prompt: text)
	monkeypatch.setattr(cli, "show_message", shown.append)
	cli.prompt_frequency()
	assert receiver.freq_mhz == freq_mhz
	assert shown == messages
