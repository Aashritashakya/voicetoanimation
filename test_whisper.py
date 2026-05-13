import whisper

print("Loading model...")
model = whisper.load_model("base")

print("Transcribing audio...")
result = model.transcribe("uploads/Record (online-voice-recorder.com).mp3")

print("TRANSCRIPTION:")
print(result["text"])
