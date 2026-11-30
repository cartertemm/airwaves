import numpy as np
import pytest

from test_receiver import FakeRtlSdr, NoSoundCard

from airwaves import sdr
from airwaves.radio import Radio

CHANNELS_PER_BAND = 15
NOISE_LEVEL = 0.05
CALL_LEVEL = 0.1


def capture(count, call_offset=None):
	"""Returns count IQ samples of noise, with a 1 kHz tone sent at call_offset Hz from the capture center if given."""
	rng = np.random.default_rng(1)
	samples = NOISE_LEVEL * (rng.standard_normal(count) + 1j * rng.standard_normal(count))
	if call_offset is not None:
		t = np.arange(count) / sdr.SDR_RATE
		samples += CALL_LEVEL * np.exp(1j * (2 * np.pi * call_offset * t + 2.5 * np.sin(2 * np.pi * 1000 * t)))
	return samples


@pytest.fixture
def receiver(monkeypatch):
	monkeypatch.setattr(sdr.pyaudio, "PyAudio", NoSoundCard)
	monkeypatch.setattr(sdr, "RtlSdr", FakeRtlSdr)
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
