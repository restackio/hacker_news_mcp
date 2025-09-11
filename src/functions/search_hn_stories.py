from .util import HN_BASE_API_URL, DEFAULT_NUM_STORIES, _format_hn_story_details
from typing import List, Dict
import requests
from restack_ai.function import function, NonRetryableError

@function.defn()
async def search_hn_stories(query: str, num_results: int = DEFAULT_NUM_STORIES, search_by_date: bool = False) -> List[Dict]:
    """
    Searches Hacker News stories using a query string.
    """
    try:
        if search_by_date:
            url = f"{HN_BASE_API_URL}/search_by_date?query={query}&hitsPerPage={num_results}&tags=story"
        else:
            url = f"{HN_BASE_API_URL}/search?query={query}&hitsPerPage={num_results}&tags=story"

        response = requests.get(url)
        response.raise_for_status()
    except Exception as e:
        error_message = f"Error during search_hn_stories: {e}"
        raise NonRetryableError(error_message) from e
    else:
        return [_format_hn_story_details(story) for story in response.json()["hits"]]