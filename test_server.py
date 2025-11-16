#!/usr/bin/env python3
"""
Test script for YouTube MCP Server
Tests the server functionality directly without MCP protocol.
"""

import json
import sys
from server import _get_youtube_video_info_impl, extract_video_id

def test_video(url: str):
    """Test the YouTube video info function."""
    print(f"Testing with URL: {url}")
    print("=" * 80)
    
    # Extract video ID
    video_id = extract_video_id(url)
    print(f"Extracted Video ID: {video_id}")
    print()
    
    # Get video info
    try:
        result_json = _get_youtube_video_info_impl(url)
        result = json.loads(result_json)
        
        print("✅ Success!")
        print()
        print("Video Metadata:")
        print("-" * 80)
        metadata = result.get('metadata', {})
        if 'error' in metadata:
            print(f"❌ Metadata Error: {metadata['error']}")
        else:
            print(f"Title: {metadata.get('title', 'N/A')}")
            print(f"Channel: {metadata.get('channel', 'N/A')}")
            print(f"Duration: {metadata.get('duration', 0)} seconds")
            print(f"Views: {metadata.get('view_count', 0):,}")
            print(f"Upload Date: {metadata.get('upload_date', 'N/A')}")
            print(f"Thumbnail: {metadata.get('thumbnail', 'N/A')[:80]}...")
        
        print()
        print("Transcript:")
        print("-" * 80)
        transcript = result.get('transcript', {})
        if 'error' in transcript:
            print(f"❌ Transcript Error: {transcript['error']}")
        else:
            transcript_text = transcript.get('transcript', '')
            language = transcript.get('language', 'N/A')
            is_generated = transcript.get('is_generated', False)
            print(f"Language: {language}")
            print(f"Generated: {'Yes (auto-generated)' if is_generated else 'No (manual)'}")
            print(f"Transcript Length: {len(transcript_text)} characters")
            print()
            print("First 500 characters of transcript:")
            print(transcript_text[:500] + "..." if len(transcript_text) > 500 else transcript_text)
        
        print()
        print("=" * 80)
        print("Full JSON Response:")
        print(json.dumps(result, indent=2))
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_url = "https://www.youtube.com/watch?v=mE7IDf2SmJg"
    if len(sys.argv) > 1:
        test_url = sys.argv[1]
    
    success = test_video(test_url)
    sys.exit(0 if success else 1)

