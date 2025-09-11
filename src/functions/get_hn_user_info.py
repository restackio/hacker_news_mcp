from .util import HN_BASE_API_URL, DEFAULT_NUM_STORIES, _format_hn_story_details
from typing import List, Dict
import requests
from restack_ai.function import function, NonRetryableError

def _get_hn_user_stories(user_name: str, num_stories: int = DEFAULT_NUM_STORIES) -> List[Dict]:
    """
    Fetches stories submitted by a specific user.
    """
    url = f"{HN_BASE_API_URL}/search?tags=author_{user_name},story&hitsPerPage={num_stories}"
    response = requests.get(url)
    response.raise_for_status()
    return [_format_hn_story_details(story) for story in response.json()["hits"]]

@function.defn()
async def get_hn_user_info(user_name: str, num_stories: int = DEFAULT_NUM_STORIES) -> Dict:
    """
    Fetches information about a Hacker News user and their recent submissions.
    """
    try:
        url = f"{HN_BASE_API_URL}/users/{user_name}"
        response = requests.get(url)
        response.raise_for_status()
        response_data = response.json()
        response_data["stories"] = _get_hn_user_stories(user_name, num_stories)
    except Exception as e:
        error_message = f"Error during get_hn_user_info: {e}"
        raise NonRetryableError(error_message) from e
    else:
        return response_data