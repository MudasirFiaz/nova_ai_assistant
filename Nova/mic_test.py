import sounddevice as sd

print("Available audio devices:\n")
print(sd.query_devices())

print("\nDefault microphone:")
print(sd.query_devices(kind="input"))