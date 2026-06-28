import json
import sys

from anthropic import Anthropic
from dotenv import load_dotenv
from youtube_transcript_api import TranscriptsDisabled, YouTubeTranscriptApi

load_dotenv()

VIDEO_ID = "4kYixqen93U"
INTERVIEWER_NAME = "Jon Stewart"


def fetch_transcript(video_id: str) -> list[dict]:
    try:
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id)
        return [
            {"text": s.text, "start": s.start, "duration": s.duration}
            for s in transcript
        ]
    except TranscriptsDisabled:
        print(f"Error: transcript not available for video {video_id}")
        sys.exit(1)


def _merge_segments(transcript: list[dict], target_words: int = 30) -> list[dict]:
    if not transcript:
        return []
    merged = []
    current = dict(transcript[0])
    for seg in transcript[1:]:
        if len(current["text"].split()) < target_words:
            current["text"] += " " + seg["text"]
            current["duration"] = (seg["start"] + seg["duration"]) - current["start"]
        else:
            merged.append(current)
            current = dict(seg)
    merged.append(current)
    return merged


def attribute_speakers(transcript: list[dict], interviewer: str) -> list[dict]:
    merged = _merge_segments(transcript)
    client = Anthropic()
    transcript_text = "\n".join(f"{seg['start']:.1f}s: {seg['text']}" for seg in merged)
    prompt = f"""You are analyzing a YouTube interview transcript.
The interviewer is: {interviewer}
The other person is the guest (use "Guest" as their name).

Here is the transcript with timestamps (seconds):
{transcript_text}

Rules:
- When you see "NAME:" tags in the text, use them as ground truth for speaker attribution.
- For segments without explicit tags, use conversational alternation: the person asking questions is the interviewer, the person answering is the guest.
- Return ONLY a valid JSON array with no extra text. Each element must have these exact keys:
  - "speaker": string (either "{interviewer}" or "Guest")
  - "start": number (the timestamp in seconds)
  - "duration": number (duration in seconds, copy from original)
  - "text": string (the segment text)

Return the full array covering all {len(merged)} segments."""

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=16000,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = message.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        print("Error: could not parse speaker attribution response.")
        sys.exit(1)


def compute_stats(attributed: list[dict]) -> dict:
    totals: dict[str, float] = {}
    for seg in attributed:
        speaker = seg["speaker"]
        totals[speaker] = totals.get(speaker, 0.0) + seg["duration"]
    total_seconds = sum(totals.values())
    return {
        speaker: {
            "seconds": seconds,
            "percentage": (seconds / total_seconds * 100) if total_seconds > 0 else 0.0,
        }
        for speaker, seconds in totals.items()
    }


def main():
    transcript = fetch_transcript(VIDEO_ID)
    attributed = attribute_speakers(transcript, INTERVIEWER_NAME)
    stats = compute_stats(attributed)
    for speaker, data in stats.items():
        print(f"{speaker}: {data['seconds']:.1f}s ({data['percentage']:.1f}%)")


if __name__ == "__main__":
    main()
