# Mario

Analyses how much an interviewer speaks vs their guest in a YouTube interview, using transcript data and Claude AI for speaker attribution.

## Run analysis via CLI

```bash
uv run main.py <video_id> "<interviewer_name>"

# with options
uv run main.py <video_id> "<interviewer_name>" --strategy changes --provider serpapi
```

**Options:**
- `--strategy`: `estimate` (default, faster) or `changes` (more precise)
- `--provider`: `free` (default, uses youtube-transcript-api) or `serpapi` (paid, more reliable)

## Run as API

```bash
uv run fastapi dev app.py
```

Fetch a transcript:

```
GET /transcript?video_id=<id>&interviewer_name=<name>&provider=free|serpapi
```

Swagger UI available at `http://127.0.0.1:8000/docs`.

## Setup

```bash
cp .env.example .env  # add ANTHROPIC_API_KEY and optionally SERPAPI_API_KEY
uv sync
```
