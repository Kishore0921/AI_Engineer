import os
from openai import OpenAI

client = OpenAI()

def transcribe_audio(audio_path: str, output_txt_path: str = "transcription.txt"):
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    print(f"Transcribing '{audio_path}'...")
    with open(audio_path, "rb") as audio_file:
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="text",
        )

    with open(output_txt_path, "w", encoding="utf-8") as out_file:
        out_file.write(transcript)

    print(f"\nTranscription saved to '{output_txt_path}':\n")
    print(transcript)

if __name__ == "__main__":
    audio_file_path = input("Enter path to audio file (e.g., meeting.mp3): ").strip()
    try:
        transcribe_audio(audio_file_path)
    except Exception as e:
        print(f"Error: {e}")
