
import sounddevice as sd
from scipy.io.wavfile import write
import numpy as np

sample_rate = 16000
duration = 8

print("NOVA VOICE ENROLLMENT")
print("We will record 3 voice samples.")

for i in range(3):
    input(f"\nPress ENTER for recording {i + 1}...")
    print("Speak naturally for 8 seconds...")
    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16"
    )
    sd.wait()

    filename = f"my_voice_{i + 1}.wav"
    write(filename, sample_rate, audio)
    print(f"Saved: {filename}")

print("\nVoice samples recorded successfully!")
