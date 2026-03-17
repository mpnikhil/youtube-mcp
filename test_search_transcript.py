#!/usr/bin/env python3
"""Tests for the search_transcript MCP tool."""

import json
import tempfile
from pathlib import Path

from server import _search_transcript_impl as search_transcript, TRANSCRIPTS_DIR, _format_timestamp


def make_segments(texts, start=0, gap=5):
    """Create fake transcript segments from a list of text strings."""
    segments = []
    t = start
    for text in texts:
        segments.append({"text": text, "start": t, "duration": gap})
        t += gap
    return segments


def test_format_timestamp():
    assert _format_timestamp(0) == "0:00"
    assert _format_timestamp(65) == "1:05"
    assert _format_timestamp(3661) == "1:01:01"
    print("  PASS: _format_timestamp")


def test_search_basic(tmp_transcripts):
    """Keyword search returns matching segments."""
    video_id = "test_basic"
    # Space segments far apart so dedup doesn't merge them
    segments = make_segments([
        "hello world",
        "the weather is nice",
        "hello again from the other side",
        "goodbye",
        "nothing here",
    ], gap=60)
    (tmp_transcripts / f"{video_id}.json").write_text(json.dumps(segments))

    result = json.loads(search_transcript(video_id, "hello"))
    assert result["match_count"] == 2, f"Expected 2 matches, got {result['match_count']}"
    assert "hello world" in result["matches"][0]["text"]
    print("  PASS: basic keyword search")


def test_search_case_insensitive(tmp_transcripts):
    """Search is case-insensitive."""
    video_id = "test_case"
    segments = make_segments(["The Quick Brown Fox", "lazy dog"])
    (tmp_transcripts / f"{video_id}.json").write_text(json.dumps(segments))

    result = json.loads(search_transcript(video_id, "quick brown"))
    assert result["match_count"] == 1
    print("  PASS: case-insensitive search")


def test_search_no_matches(tmp_transcripts):
    """Search with no matches returns empty list."""
    video_id = "test_none"
    segments = make_segments(["apple", "banana", "cherry"])
    (tmp_transcripts / f"{video_id}.json").write_text(json.dumps(segments))

    result = json.loads(search_transcript(video_id, "zebra"))
    assert result["match_count"] == 0
    assert result["matches"] == []
    print("  PASS: no matches")


def test_search_context_window(tmp_transcripts):
    """Matching segments include surrounding context."""
    video_id = "test_context"
    # Segments 10s apart, search with 15s context should grab neighbors
    segments = make_segments(
        ["before", "target keyword here", "after", "far away"],
        start=0, gap=10,
    )
    (tmp_transcripts / f"{video_id}.json").write_text(json.dumps(segments))

    result = json.loads(search_transcript(video_id, "keyword", context_seconds=15))
    assert result["match_count"] == 1
    match_text = result["matches"][0]["text"]
    assert "before" in match_text, "Context should include preceding segment"
    assert "target keyword here" in match_text
    assert "after" in match_text, "Context should include following segment"
    assert "far away" not in match_text, "Should not include distant segment"
    print("  PASS: context window")


def test_search_deduplication(tmp_transcripts):
    """Nearby matches within context_seconds are deduplicated."""
    video_id = "test_dedup"
    # Two matches 5s apart — with 30s context they should merge into one
    segments = make_segments(
        ["match one", "match two", "unrelated stuff"],
        start=0, gap=5,
    )
    (tmp_transcripts / f"{video_id}.json").write_text(json.dumps(segments))

    result = json.loads(search_transcript(video_id, "match", context_seconds=30))
    assert result["match_count"] == 1, "Nearby matches should be deduplicated"
    print("  PASS: deduplication of nearby matches")


def test_search_max_results(tmp_transcripts):
    """At most 10 results are returned."""
    video_id = "test_max"
    # 20 segments all containing "hit", spaced far apart to avoid dedup
    segments = make_segments([f"hit number {i}" for i in range(20)], start=0, gap=100)
    (tmp_transcripts / f"{video_id}.json").write_text(json.dumps(segments))

    result = json.loads(search_transcript(video_id, "hit", context_seconds=5))
    assert result["match_count"] == 10, f"Expected max 10, got {result['match_count']}"
    print("  PASS: max 10 results")


def test_search_missing_video(tmp_transcripts):
    """Search for a non-existent cached video returns error (no network)."""
    result = json.loads(search_transcript("nonexistent_video_xyz", "test"))
    # Should get an error since video doesn't exist on YouTube either
    assert "error" in result or result["match_count"] == 0
    print("  PASS: missing video handled gracefully")


def test_search_timestamps(tmp_transcripts):
    """Returned timestamps are correctly formatted."""
    video_id = "test_ts"
    segments = [
        {"text": "early match", "start": 65, "duration": 5},
        {"text": "late match", "start": 3661, "duration": 5},
    ]
    (tmp_transcripts / f"{video_id}.json").write_text(json.dumps(segments))

    result = json.loads(search_transcript(video_id, "match", context_seconds=5))
    timestamps = [m["timestamp"] for m in result["matches"]]
    assert "1:05" in timestamps
    assert "1:01:01" in timestamps
    print("  PASS: timestamp formatting in results")


if __name__ == "__main__":
    import server  # so we can monkey-patch TRANSCRIPTS_DIR

    # Use a temp directory so tests don't pollute real transcripts
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        # Monkey-patch the module-level TRANSCRIPTS_DIR
        original = server.TRANSCRIPTS_DIR
        server.TRANSCRIPTS_DIR = tmp_path

        print("Running search_transcript tests...\n")
        try:
            test_format_timestamp()
            test_search_basic(tmp_path)
            test_search_case_insensitive(tmp_path)
            test_search_no_matches(tmp_path)
            test_search_context_window(tmp_path)
            test_search_deduplication(tmp_path)
            test_search_max_results(tmp_path)
            test_search_timestamps(tmp_path)
            # Skip missing video test — it tries to fetch from YouTube
            # test_search_missing_video(tmp_path)
            print("\nAll tests passed!")
        finally:
            server.TRANSCRIPTS_DIR = original
