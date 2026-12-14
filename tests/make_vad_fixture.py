"""Create deterministic synthetic speech for the browser microphone regression.

This is test-only audio; no real user's speech or account data is used.
"""
import array
import math
import pathlib
import random
import subprocess
import tempfile
import wave

RATE = 48000
DEST = pathlib.Path("tests/fixtures/vad-microphone.wav")


def speech(text):
    with tempfile.TemporaryDirectory() as tmp:
        name = pathlib.Path(tmp) / "voice.wav"
        subprocess.run(["espeak-ng", "-s", "155", "-v", "en-gb", "-w", str(name), text], check=True)
        with wave.open(str(name), "rb") as reader:
            assert reader.getsampwidth() == 2 and reader.getnchannels() == 1
            source_rate = reader.getframerate()
            values = array.array("h", reader.readframes(reader.getnframes()))
        result = array.array("h")
        for i in range(int(len(values) * RATE / source_rate)):
            index = i * source_rate / RATE
            lo = min(len(values)-1, int(index))
            hi = min(len(values)-1, lo+1)
            fraction = index-lo
            result.append(int((values[lo]*(1-fraction)+values[hi]*fraction)*0.70))
        return result


def silence(seconds):
    return array.array("h", [0]) * round(seconds * RATE)


def write_fixture(path, samples):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(RATE)
        writer.writeframes(samples.tobytes())


def mix_room_noise(samples):
    rng = random.Random(174)
    low = 0.0
    noisy = array.array("h")
    for i, sample in enumerate(samples):
        t = i / RATE
        low = .94 * low + .06 * rng.uniform(-1, 1)
        fan = 550 * math.sin(2 * math.pi * 120 * t) + 200 * math.sin(2 * math.pi * 240 * t)
        air = 1050 * low + 220 * rng.uniform(-1, 1)
        noisy.append(max(-32768, min(32767, round(sample + fan + air))))
    return noisy


def main():
    first = speech("I usually study at home because it is quiet and comfortable.")
    second = speech("However, I sometimes visit the library to read useful books.")
    samples = silence(1.4) + first + silence(.65) + second + silence(5)
    write_fixture(DEST, samples)
    write_fixture(DEST.with_name("vad-microphone-noisy.wav"), mix_room_noise(samples))
    print("Clean and continuous room-noise microphone fixtures:", len(samples)/RATE, "seconds")


if __name__ == "__main__":
    main()
