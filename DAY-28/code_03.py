# Prerequisites & Setup
# pip install langchain-openai langchain-core llama-index llama-index-multi-modal-llms-openai llama-index-embeddings-clip opencv-python openai moviepy
# export OPENAI_API_KEY="your-api-key-here"
'''
import base64
import os
import cv2
from moviepy.editor import VideoFileClip
from openai import OpenAI

client = OpenAI()


def extract_audio_and_frames(
    video_path: str, interval_seconds: int = 5
) -> tuple[str, list[str]]:
    """Extracts the audio track and samples base64 frames every N seconds."""
    # 1. Extract Audio
    audio_path = "temp_audio.mp3"
    video = VideoFileClip(video_path)
    video.audio.write_audiofile(audio_path, logger=None)

    # 2. Extract Frames
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_interval = int(fps * interval_seconds)

    base64_frames = []
    frame_count = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        if frame_count % frame_interval == 0:
            _, buffer = cv2.imencode(".jpg", frame)
            base64_frames.append(base64.b64encode(buffer).decode("utf-8"))
        frame_count += 1

    cap.release()
    return audio_path, base64_frames


def transcribe_audio(audio_path: str) -> str:
    """Transcribes audio using OpenAI Whisper."""
    with open(audio_path, "rb") as audio_file:
        transcript = client.audio.transcriptions.create(
            model="whisper-1", file=audio_file
        )
    return transcript.text


def generate_video_summary(transcript: str, base64_frames: list[str]) -> str:
    """Combines audio transcript and visual frames into a cohesive summary."""
    # Build the payload with the transcript and sampled frames
    content = [
        {
            "type": "text",
            "text": (
                "You are a video analyzer. Combine the following audio transcript "
                "and chronological video frames into a comprehensive summary covering "
                "both what is said and what is shown.\n\n"
                f"Audio Transcript:\n{transcript}"
            ),
        }
    ]

    # Attach sampled frames (limit to max 10 frames to manage token usage)
    for frame in base64_frames[:10]:
        content.append(
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{frame}"},
            }
        )

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": content}],
        max_tokens=1000,
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    sample_video = "demo_video.mp4"

    if not os.path.exists(sample_video):
        print(f"Error: Please place a video file at '{sample_video}' to run.")
    else:
        print("1. Extracting audio and frames...")
        audio_file, frames = extract_audio_and_frames(
            sample_video, interval_seconds=5
        )

        print("2. Transcribing audio with Whisper...")
        transcript_text = transcribe_audio(audio_file)

        print("3. Analyzing frames and synthesizing summary...")
        final_summary = generate_video_summary(transcript_text, frames)

        print("\n--- FINAL VIDEO SUMMARY ---\n")
        print(final_summary)

        # Clean up temporary audio file
        if os.path.exists(audio_file):
            os.remove(audio_file)
'''