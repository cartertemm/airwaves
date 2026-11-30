import pytest

from test_receiver import FakeRtlSdr, NoSoundCard

from airwaves import sdr
from airwaves.radio import Radio

CHANNELS_PER_BAND = 15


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
