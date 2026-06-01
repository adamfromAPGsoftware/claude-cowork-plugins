#!/usr/bin/env python3
"""
transcribe-ugc.py — Transcribe UGC video audio via fal.ai Whisper for caption generation.

Extracts audio from a video file, sends to fal.ai Whisper for word-level transcription,
and outputs structured JSON with timestamps for caption page generation.

Usage:
    python3 marketing-plugin/scripts/transcribe-ugc.py \
        --video /path/to/ugc-raw.mp4 \
        --output /path/to/transcript.json

Cost:
    fal.ai Whisper: ~$0.006/minute
    8s clip = ~$0.001, 16s clip = ~$0.002

Requires:
    pip install requests python-dotenv
    ffmpeg (for audio extraction)
"""

import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

try:
    import requests
except ImportError:
    print("Error: 'requests' not installed. Run: pip install requests python-dotenv", file=sys.stderr)
    sys.exit(1)

try:
    from dotenv import load_dotenv
except ImportError:
    print("Error: 'python-dotenv' not installed. Run: pip install requests python-dotenv", file=sys.stderr)
    sys.exit(1)


# ─── Configuration ────────────────────────────────────────────────────────────

PLUGIN_ROOT = Path(__file__).parent.parent  # marketing-plugin/

FAL_QUEUE_BASE = "https://queue.fal.run"
FAL_UPLOAD_URL = "https://fal.run/fal-ai/whisper"
MODEL_ID = "fal-ai/whisper"

MAX_WAIT_SECONDS = 120
POLL_INTERVAL_SECONDS = 3


# ─── Helpers ──────────────────────────────────────────────────────────────────

def load_env():
    """Load environment variables from .env (plugin dir first, then repo root)."""
    plugin_env = PLUGIN_ROOT / ".env"
    repo_env = PLUGIN_ROOT.parent / ".env"

    if plugin_env.exists():
        load_dotenv(plugin_env)
    elif repo_env.exists():
        load_dotenv(repo_env)

    api_key = os.environ.get("FAL_API_KEY")

    if not api_key:
        print("Error: FAL_API_KEY not set.", file=sys.stderr)
        print("  Add FAL_API_KEY to .env (see .env.example for instructions).", file=sys.stderr)
        print("  Get a key from: https://fal.ai/dashboard/keys", file=sys.stderr)
        print("  Note: only needed for this script — fal-ai MCP handles all other fal.ai operations.", file=sys.stderr)
        sys.exit(1)

    return api_key


def extract_audio(video_path: Path, audio_path: Path):
    """Extract audio from video using ffmpeg."""
    cmd = [
        "ffmpeg", "-y", "-i", str(video_path),
        "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
        str(audio_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ERROR: ffmpeg failed — {result.stderr[:500]}", file=sys.stderr)
        sys.exit(1)


def upload_to_fal(api_key: str, file_path: Path) -> str:
    """Upload a file to fal.ai storage and return the URL."""
    url = "https://fal.ai/api/storage/upload/initiate"
    headers = {"Authorization": f"Key {api_key}", "Content-Type": "application/json"}

    # Initiate upload
    resp = requests.post(url, headers=headers, json={
        "file_name": file_path.name,
        "content_type": "audio/wav",
    }, timeout=30)

    if resp.status_code != 200:
        # Fallback: use data URI instead
        print("  Upload initiate failed, using data URI fallback...")
        data = file_path.read_bytes()
        b64 = base64.b64encode(data).decode()
        return f"data:audio/wav;base64,{b64}"

    upload_info = resp.json()
    upload_url = upload_info.get("upload_url")
    file_url = upload_info.get("file_url")

    if upload_url:
        # Upload the file
        with open(file_path, "rb") as f:
            put_resp = requests.put(upload_url, data=f, headers={"Content-Type": "audio/wav"}, timeout=60)
            if put_resp.status_code not in (200, 201):
                print("  Upload failed, using data URI fallback...")
                data = file_path.read_bytes()
                b64 = base64.b64encode(data).decode()
                return f"data:audio/wav;base64,{b64}"

    return file_url


def submit_job(api_key: str, audio_url: str) -> dict:
    """Submit a transcription job to fal.ai Whisper queue."""
    url = f"{FAL_QUEUE_BASE}/{MODEL_ID}"

    resp = requests.post(
        url,
        headers={
            "Authorization": f"Key {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "audio_url": audio_url,
            "task": "transcribe",
            "chunk_level": "segment",
            "version": "3",
        },
        timeout=30,
    )

    if resp.status_code != 200:
        print(f"  ERROR: Submit failed — {resp.status_code} — {resp.text[:500]}", file=sys.stderr)
        sys.exit(1)

    result = resp.json()
    request_id = result.get("request_id")

    if not request_id:
        print(f"  ERROR: No request_id in response — {result}", file=sys.stderr)
        sys.exit(1)

    return result


def poll_status(api_key: str, status_url: str) -> str:
    """Poll job status until COMPLETED or FAILED."""
    headers = {"Authorization": f"Key {api_key}"}
    start = time.time()
    last_status = ""

    while True:
        elapsed = time.time() - start
        if elapsed > MAX_WAIT_SECONDS:
            print(f"\n  ERROR: Timed out after {MAX_WAIT_SECONDS}s", file=sys.stderr)
            sys.exit(1)

        resp = requests.get(status_url, headers=headers, timeout=30)

        if resp.status_code not in (200, 202):
            print(f"  ERROR: Status check failed — {resp.status_code}", file=sys.stderr)
            sys.exit(1)

        data = resp.json()
        status = data.get("status", "UNKNOWN")

        if status != last_status:
            print(f"  Status: {status} ({elapsed:.0f}s)")
            last_status = status

        if status == "COMPLETED":
            return status

        if status == "FAILED":
            error = data.get("error", "Unknown error")
            print(f"  ERROR: Job failed — {error}", file=sys.stderr)
            sys.exit(1)

        time.sleep(POLL_INTERVAL_SECONDS)


def fetch_result(api_key: str, response_url: str) -> dict:
    """Fetch completed job result with retry on 422."""
    headers = {"Authorization": f"Key {api_key}"}

    for attempt in range(3):
        if attempt > 0:
            wait = attempt * 3
            print(f"  Retry {attempt}/2 after {wait}s...")
            time.sleep(wait)

        resp = requests.get(response_url, headers=headers, timeout=30)

        if resp.status_code == 200:
            return resp.json()

        if resp.status_code == 422 and attempt < 2:
            print(f"  Result fetch returned 422 — retrying...", file=sys.stderr)
            continue

        print(f"  ERROR: Result fetch failed — {resp.status_code}", file=sys.stderr)
        print(f"  Response: {resp.text[:500]}", file=sys.stderr)
        sys.exit(1)

    print("  ERROR: All fetch retries exhausted", file=sys.stderr)
    sys.exit(1)


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Transcribe UGC video via fal.ai Whisper")
    parser.add_argument("--video", required=True, help="Input video file path")
    parser.add_argument("--output", help="Output JSON path (default: transcript.json in same dir as video)")
    args = parser.parse_args()

    video_path = Path(args.video)
    if not video_path.exists():
        print(f"Error: Video not found — {video_path}", file=sys.stderr)
        sys.exit(1)

    output_path = Path(args.output) if args.output else video_path.parent / "transcript.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Load API key
    api_key = load_env()

    print(f"Video: {video_path}")
    print(f"Output: {output_path}")

    # ── Extract audio ──
    print("\nExtracting audio...")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        audio_path = Path(tmp.name)

    try:
        extract_audio(video_path, audio_path)
        audio_size = audio_path.stat().st_size / 1024
        print(f"  Audio: {audio_size:.0f}KB")

        # ── Upload audio ──
        print("Uploading to fal.ai...")
        audio_url = upload_to_fal(api_key, audio_path)
        print(f"  Uploaded")

    finally:
        audio_path.unlink(missing_ok=True)

    # ── Submit ──
    print("Submitting to Whisper...")
    submit_result = submit_job(api_key, audio_url)
    request_id = submit_result["request_id"]
    status_url = submit_result.get("status_url")
    response_url = submit_result.get("response_url")
    print(f"  Request ID: {request_id}")

    if not status_url or not response_url:
        print("  ERROR: Missing status_url or response_url", file=sys.stderr)
        sys.exit(1)

    # ── Poll ──
    print(f"  Waiting for transcription (max {MAX_WAIT_SECONDS}s)...")
    poll_status(api_key, status_url)

    # ── Fetch result ──
    print("  Fetching result...")
    result = fetch_result(api_key, response_url)

    # ── Structure output ──
    # fal.ai Whisper returns { text, chunks: [{ text, timestamp: [start, end] }] }
    text = result.get("text", "")
    chunks = result.get("chunks", [])

    structured = {
        "metadata": {
            "source": video_path.name,
            "model": "whisper-v3",
            "word_count": len(text.split()),
        },
        "text": text,
        "chunks": [
            {
                "text": c.get("text", "").strip(),
                "timestamp": c.get("timestamp", [0, 0]),
            }
            for c in chunks
            if c.get("text", "").strip()
        ],
    }

    output_path.write_text(json.dumps(structured, indent=2))

    print(f"\nTranscribed: {len(structured['chunks'])} chunks, {structured['metadata']['word_count']} words")
    print(f"Text: {text[:100]}{'...' if len(text) > 100 else ''}")
    print(f"Written to {output_path}")


if __name__ == "__main__":
    main()
