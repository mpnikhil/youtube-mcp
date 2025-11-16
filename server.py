#!/usr/bin/env python3
"""
YouTube MCP Server
A simple MCP server that provides YouTube video metadata and transcripts.
Built with FastMCP for a cleaner, more Pythonic approach.
"""

import json
from typing import Optional
from urllib.parse import urlparse, parse_qs

from fastmcp import FastMCP
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
import yt_dlp


mcp = FastMCP("youtube-mcp")


def extract_video_id(url_or_id: str) -> str:
    """Extract video ID from YouTube URL or return the ID if already provided."""
    # If it's already just an ID (11 characters, alphanumeric)
    if len(url_or_id) == 11 and url_or_id.replace('-', '').replace('_', '').isalnum():
        return url_or_id
    
    # Try to parse as URL
    try:
        parsed = urlparse(url_or_id)
        if parsed.hostname in ['youtube.com', 'www.youtube.com', 'm.youtube.com']:
            if parsed.path == '/watch':
                params = parse_qs(parsed.query)
                if 'v' in params:
                    return params['v'][0]
        elif parsed.hostname == 'youtu.be':
            return parsed.path.lstrip('/')
    except Exception:
        pass
    
    # If we can't parse it, assume it's an ID
    return url_or_id


def get_video_metadata(video_id: str) -> dict:
    """Get YouTube video metadata using yt-dlp."""
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': False,
    }
    
    url = f"https://www.youtube.com/watch?v={video_id}"
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
            return {
                'title': info.get('title', ''),
                'description': info.get('description', ''),
                'duration': info.get('duration', 0),
                'view_count': info.get('view_count', 0),
                'upload_date': info.get('upload_date', ''),
                'uploader': info.get('uploader', ''),
                'channel': info.get('channel', ''),
                'thumbnail': info.get('thumbnail', ''),
                'video_id': video_id,
                'url': url,
            }
        except Exception as e:
            return {'error': f"Failed to get metadata: {str(e)}"}


def get_video_transcript(video_id: str, language_codes: Optional[list[str]] = None) -> dict:
    """Get YouTube video transcript."""
    try:
        api = YouTubeTranscriptApi()
        
        # Default to English if no language codes provided
        if language_codes is None:
            language_codes = ['en']
        
        # Use the fetch method which handles language fallback automatically
        # First try to get transcript list to check availability and get metadata
        transcript_list = api.list(video_id)
        
        # Try to find transcript in preferred languages
        transcript = None
        for lang_code in language_codes:
            try:
                transcript = transcript_list.find_transcript([lang_code])
                break
            except:
                continue
        
        # If not found, try to get any available transcript
        if not transcript:
            try:
                # Try manually created first
                transcript = transcript_list.find_manually_created_transcript(language_codes)
            except:
                try:
                    # Then try generated
                    transcript = transcript_list.find_generated_transcript(language_codes)
                except:
                    # Finally, try any transcript
                    try:
                        transcript = transcript_list.find_transcript(language_codes)
                    except:
                        # Get first available transcript
                        transcript = list(transcript_list)[0] if transcript_list else None
        
        if not transcript:
            return {'error': 'No transcript found for this video'}
        
        # Fetch the transcript data
        fetched_transcript = transcript.fetch()
        
        # Get raw data (list of dicts with text, start, duration)
        transcript_data = fetched_transcript.to_raw_data()
        
        # Format transcript as text
        full_text = ' '.join([item['text'] for item in transcript_data])
        
        return {
            'transcript': full_text,
            'segments': transcript_data,
            'language': fetched_transcript.language_code,
            'is_generated': fetched_transcript.is_generated,
        }
    except TranscriptsDisabled:
        return {'error': 'Transcripts are disabled for this video'}
    except NoTranscriptFound:
        return {'error': 'No transcript found for this video'}
    except Exception as e:
        return {'error': f"Failed to get transcript: {str(e)}"}


def _get_youtube_video_info_impl(
    video_url_or_id: str,
    language_codes: Optional[list[str]] = None
) -> str:
    """
    Internal implementation for getting YouTube video metadata and transcript.
    
    Args:
        video_url_or_id: YouTube video URL (e.g., https://www.youtube.com/watch?v=VIDEO_ID) or video ID
        language_codes: Optional list of preferred language codes for transcript (e.g., ['en', 'es']). Defaults to English.
    
    Returns:
        JSON string containing video metadata and transcript
    """
    if not video_url_or_id:
        return json.dumps({"error": "video_url_or_id is required"}, indent=2)
    
    # Default to English if no language codes provided
    if language_codes is None:
        language_codes = ["en"]
    
    # Extract video ID
    video_id = extract_video_id(video_url_or_id)
    
    # Get metadata and transcript
    metadata = get_video_metadata(video_id)
    transcript_data = get_video_transcript(video_id, language_codes)
    
    # Combine results
    result = {
        "video_id": video_id,
        "metadata": metadata,
        "transcript": transcript_data
    }
    
    return json.dumps(result, indent=2)


@mcp.tool()
def get_youtube_video_info(
    video_url_or_id: str,
    language_codes: Optional[list[str]] = None
) -> str:
    """
    Get YouTube video metadata and transcript.
    
    Args:
        video_url_or_id: YouTube video URL (e.g., https://www.youtube.com/watch?v=VIDEO_ID) or video ID
        language_codes: Optional list of preferred language codes for transcript (e.g., ['en', 'es']). Defaults to English.
    
    Returns:
        JSON string containing video metadata and transcript
    """
    return _get_youtube_video_info_impl(video_url_or_id, language_codes)


if __name__ == "__main__":
    mcp.run()

