from datetime import datetime
from openai import OpenAI

client = OpenAI()

def text_to_speech(text: str, output_mp3: str, voice: str = "alloy"):
    print("Generating audio...")
    with client.audio.speech.with_streaming_response.create(
        model="gpt-4o-mini-tts",
        voice=voice,
        input=text,
    ) as response:
        response.stream_to_file(output_mp3)

    print(f"Success! Audio saved to '{output_mp3}'.")

if __name__ == "__main__":
    user_text = input("Enter the text you want converted to speech:\n> ").strip()
    if not user_text:
        user_text = "Hello! This is a demonstration of AI-powered text-to-speech synthesis."

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"speech_{timestamp}.mp3"

    try:
        text_to_speech(user_text, filename, voice="coral")
    except Exception as e:
        print(f"TTS generation failed: {e}")
