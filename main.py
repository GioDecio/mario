import argparse
import json
import sys
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv
from youtube_transcript_api import TranscriptsDisabled, YouTubeTranscriptApi

load_dotenv()

CACHE_DIR = Path("cache")
CHUNK_DURATION = 300  # 5 minutes per chunk


def fetch_transcript(video_id: str) -> list[dict]:
    cache_file = CACHE_DIR / f"{video_id}.json"
    if cache_file.exists():
        return json.loads(cache_file.read_text())
    try:
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id)
        segments = [
            {"text": s.text, "start": s.start, "duration": s.duration}
            for s in transcript
        ]
        CACHE_DIR.mkdir(exist_ok=True)
        cache_file.write_text(json.dumps(segments))
        return segments
    except TranscriptsDisabled:
        print(f"Error: transcript not available for video {video_id}")
        sys.exit(1)


def _make_chunks(transcript: list[dict]) -> list[list[dict]]:
    chunks, current, current_start = [], [], None
    for seg in transcript:
        if current_start is None:
            current_start = seg["start"]
        if seg["start"] - current_start >= CHUNK_DURATION and current:
            chunks.append(current)
            current, current_start = [], seg["start"]
        current.append(seg)
    if current:
        chunks.append(current)
    return chunks


def _parse_json(raw: str):
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    return json.loads(raw)


def _attribute_chunk_estimate(
    client: Anthropic, chunk: list[dict], interviewer: str
) -> dict:
    """Ask Claude to estimate seconds per speaker directly."""
    text = "\n".join(f"{seg['start']:.1f}s: {seg['text']}" for seg in chunk)
    prompt = f"""You are analyzing a segment of a YouTube interview transcript.
The interviewer is: {interviewer}
The other person is the guest.

Read the transcript segment and estimate how many seconds each person spoke.

Transcript segment:
{text}

Return ONLY a JSON object with no extra text:
{{"interviewer_seconds": <number>, "guest_seconds": <number>}}

Use explicit "NAME:" tags as ground truth when present. The two values must sum to approximately the segment duration."""

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=256,
        temperature=0,
        messages=[{"role": "user", "content": prompt}],
    )
    return _parse_json(message.content[0].text)


def _attribute_chunk_changes(
    client: Anthropic, chunk: list[dict], interviewer: str
) -> list[dict]:
    """Ask Claude for speaker change timestamps, then compute durations from real segment data."""
    text = "\n".join(f"{seg['start']:.1f}s: {seg['text']}" for seg in chunk)
    prompt = f"""You are analyzing a segment of a YouTube interview transcript.
The interviewer is: {interviewer}
The other person is the guest.

Identify every point where the speaker changes within this segment.

Transcript segment:
{text}

Return ONLY a JSON array with no extra text. Each element:
  - "start": number (timestamp in seconds where this speaker starts)
  - "speaker": string (either "{interviewer}" or "Guest")

The first element must cover the start of this segment.
Use explicit "NAME:" tags as ground truth when present."""

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=2048,
        temperature=0,
        messages=[{"role": "user", "content": prompt}],
    )
    return _parse_json(message.content[0].text)


def _chunk_totals_from_changes(
    chunk: list[dict], changes: list[dict]
) -> dict[str, float]:
    totals: dict[str, float] = {}
    for seg in chunk:
        speaker = changes[0]["speaker"]
        for change in changes:
            if change["start"] <= seg["start"]:
                speaker = change["speaker"]
        totals[speaker] = totals.get(speaker, 0.0) + seg["duration"]
    return totals


def compute_stats(
    transcript: list[dict], interviewer: str, strategy: str = "estimate"
) -> dict:
    client = Anthropic()
    chunks = _make_chunks(transcript)
    interviewer_total = 0.0
    guest_total = 0.0

    for i, chunk in enumerate(chunks):
        print(f"  Processing chunk {i + 1}/{len(chunks)}...", file=sys.stderr)

        if strategy == "changes":
            changes = _attribute_chunk_changes(client, chunk, interviewer)
            totals = _chunk_totals_from_changes(chunk, changes)
            interviewer_total += totals.get(interviewer, 0.0)
            guest_total += totals.get("Guest", 0.0)
        else:
            result = _attribute_chunk_estimate(client, chunk, interviewer)
            interviewer_total += result.get("interviewer_seconds", 0)
            guest_total += result.get("guest_seconds", 0)

    return _rollup_totals(interviewer_total, guest_total, interviewer)


def _rollup_totals(
    interviewer_total: float, guest_total: float, interviewer: str
) -> dict:
    total = interviewer_total + guest_total
    return {
        interviewer: {
            "seconds": interviewer_total,
            "percentage": interviewer_total / total * 100 if total else 0,
        },
        "Guest": {
            "seconds": guest_total,
            "percentage": guest_total / total * 100 if total else 0,
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Analyse interviewer speaking time")
    parser.add_argument("video_id", help="YouTube video ID")
    parser.add_argument("interviewer", help="Interviewer name")
    parser.add_argument(
        "--strategy", default="estimate", choices=["estimate", "changes"]
    )
    parser.add_argument("--provider", default="free", choices=["free", "serpapi"])
    args = parser.parse_args()

    from transcript_fetcher import get_fetcher

    transcript = get_fetcher(args.provider).fetch(args.video_id)
    stats = compute_stats(transcript, args.interviewer, strategy=args.strategy)
    for speaker, data in stats.items():
        print(f"{speaker}: {data['seconds']:.1f}s ({data['percentage']:.1f}%)")


if __name__ == "__main__":
    main()
