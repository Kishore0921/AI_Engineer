import os
from openai import OpenAI

client = OpenAI()

def summarize_audio_recording(audio_path: str):
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    # Step 1: Speech-to-Text via Whisper
    print(f"1/2 Transcribing '{audio_path}' with Whisper...")
    with open(audio_path, "rb") as audio_file:
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="text",
        )

    # Step 2: Summarize Transcript via LLM
    print("2/2 Summarizing transcript...")
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an executive assistant. Summarize the provided audio transcript. "
                    "Provide a 2-3 sentence overview followed by bulleted key points and action items."
                ),
            },
            {"role": "user", "content": f"Transcript:\n\n{transcript}"},
        ],
        temperature=0.3,
    )

    summary = response.choices.message.content

    print("\n" + "=" * 50)
    print("AUDIO SUMMARY & KEY POINTS")
    print("=" * 50)
    print(summary)
    print("=" * 50)

if __name__ == "__main__":
    recording_path = input("Enter path to audio recording (e.g., lecture.mp3): ").strip()
    try:
        summarize_audio_recording(recording_path)
    except Exception as e:
        print(f"Error: {e}")
