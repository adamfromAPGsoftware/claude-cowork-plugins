#!/usr/bin/env python3
"""
generate-caption-pages.py — Group Whisper transcript chunks into Instagram-style caption pages.

Takes a transcript.json (from transcribe-ugc.py) and groups words into display-ready
caption pages of 2-4 words each, timed from Whisper word timestamps.

Usage:
    python3 marketing-plugin/scripts/generate-caption-pages.py \
        --transcript /path/to/transcript.json \
        --output /path/to/caption-pages.json

Output format:
    [
      { "text": "Hey have you", "startMs": 120, "endMs": 680 },
      { "text": "ever spent", "startMs": 700, "endMs": 1100 }
    ]

Grouping rules:
    - Max 4 words per group
    - Break on sentence-ending punctuation (. ? !)
    - Min 400ms display time per group
    - 100ms gap between groups for visual breathing room
"""

import argparse
import json
import re
import sys
from pathlib import Path


# ─── Configuration ────────────────────────────────────────────────────────────

MAX_WORDS_PER_GROUP = 4
MIN_DISPLAY_MS = 400
GAP_MS = 100
SENTENCE_ENDERS = re.compile(r"[.!?]$")


# ─── Main ─────────────────────────────────────────────────────────────────────

def split_chunks_to_words(chunks):
    """Split Whisper chunks (which may be phrases) into individual words with timestamps."""
    words = []
    for chunk in chunks:
        text = chunk["text"].strip()
        ts = chunk["timestamp"]
        start_s, end_s = ts[0], ts[1]

        chunk_words = text.split()
        if not chunk_words:
            continue

        # Distribute time evenly across words in the chunk
        duration_per_word = (end_s - start_s) / len(chunk_words)
        for i, word in enumerate(chunk_words):
            word_start = start_s + i * duration_per_word
            word_end = start_s + (i + 1) * duration_per_word
            words.append({
                "text": word,
                "startMs": int(word_start * 1000),
                "endMs": int(word_end * 1000),
            })

    return words


def group_words_into_pages(words):
    """Group words into caption pages of 2-4 words."""
    pages = []
    current_group = []
    group_start_ms = 0

    for word in words:
        if not current_group:
            group_start_ms = word["startMs"]

        current_group.append(word)

        # Check if we should break here
        should_break = False

        # Break on sentence-ending punctuation
        if SENTENCE_ENDERS.search(word["text"]):
            should_break = True

        # Break at max words
        if len(current_group) >= MAX_WORDS_PER_GROUP:
            should_break = True

        if should_break and current_group:
            group_text = " ".join(w["text"] for w in current_group)
            group_end_ms = current_group[-1]["endMs"]

            # Enforce minimum display time
            if group_end_ms - group_start_ms < MIN_DISPLAY_MS:
                group_end_ms = group_start_ms + MIN_DISPLAY_MS

            pages.append({
                "text": group_text,
                "startMs": group_start_ms,
                "endMs": group_end_ms,
            })
            current_group = []

    # Flush remaining words
    if current_group:
        group_text = " ".join(w["text"] for w in current_group)
        group_end_ms = current_group[-1]["endMs"]
        if group_end_ms - group_start_ms < MIN_DISPLAY_MS:
            group_end_ms = group_start_ms + MIN_DISPLAY_MS

        pages.append({
            "text": group_text,
            "startMs": group_start_ms,
            "endMs": group_end_ms,
        })

    # Add gaps between pages
    for i in range(1, len(pages)):
        if pages[i]["startMs"] < pages[i - 1]["endMs"] + GAP_MS:
            pages[i]["startMs"] = pages[i - 1]["endMs"] + GAP_MS

    return pages


def main():
    parser = argparse.ArgumentParser(description="Generate caption pages from Whisper transcript")
    parser.add_argument("--transcript", required=True, help="Input transcript.json path")
    parser.add_argument("--output", help="Output caption-pages.json path (default: caption-pages.json in same dir)")
    args = parser.parse_args()

    transcript_path = Path(args.transcript)
    if not transcript_path.exists():
        print(f"Error: Transcript not found — {transcript_path}", file=sys.stderr)
        sys.exit(1)

    output_path = Path(args.output) if args.output else transcript_path.parent / "caption-pages.json"

    # Load transcript
    transcript = json.loads(transcript_path.read_text())
    chunks = transcript.get("chunks", [])

    if not chunks:
        print("Error: No chunks found in transcript", file=sys.stderr)
        sys.exit(1)

    # Split chunks into individual words
    words = split_chunks_to_words(chunks)
    print(f"Words: {len(words)}")

    # Group into caption pages
    pages = group_words_into_pages(words)
    print(f"Caption pages: {len(pages)}")

    # Write output
    output_path.write_text(json.dumps(pages, indent=2))

    # Preview
    for i, page in enumerate(pages):
        duration_ms = page["endMs"] - page["startMs"]
        print(f"  [{page['startMs']:>5}ms - {page['endMs']:>5}ms] ({duration_ms:>4}ms) {page['text']}")

    print(f"\nWritten to {output_path}")


if __name__ == "__main__":
    main()
