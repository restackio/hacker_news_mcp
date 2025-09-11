from .util import HN_BASE_API_URL, DEFAULT_NUM_STORIES, _format_hn_story_details
from typing import List, Dict
from pydantic import BaseModel, Field
import requests
from restack_ai.function import function, NonRetryableError

class GetHNStoriesInput(BaseModel):
    """Input parameters for fetching Hacker News stories."""

    model_config = {
        "strict": True,
        "extra": "forbid",
        "validate_assignment": True,
        "str_strip_whitespace": True,
    }

    story_type: str = Field(
        ...,
        title="Story Type",
        description="Type of HN stories to fetch",
        example="top"
    )

    num_stories: int = Field(
        default=DEFAULT_NUM_STORIES,
        title="Number of Stories",
        description="Number of stories to fetch",
        ge=1,
        le=100
    )

@function.defn()
async def get_hn_stories(workflow_input: GetHNStoriesInput) -> List[Dict]:
    """
    Fetches and formats a list of Hacker News stories of the specified type.
    """
    try:
        story_type = workflow_input.story_type.lower().strip()
        if story_type not in ["top", "new", "ask_hn", "show_hn"]:
            raise ValueError("story_type must be one of: top, new, ask_hn, show_hn")

        api_params = {
            "top": {"endpoint": "search", "tags": "front_page"},
            "new": {"endpoint": "search_by_date", "tags": "story"},
            "ask_hn": {"endpoint": "search", "tags": "ask_hn"},
            "show_hn": {"endpoint": "search", "tags": "show_hn"}
        }

        params = api_params[story_type]
        url = f"{HN_BASE_API_URL}/{params['endpoint']}?tags={params['tags']}&hitsPerPage={workflow_input.num_stories}"
        response = requests.get(url)
        response.raise_for_status()
    except Exception as e:
        error_message = f"Error during get_hn_stories: {e}"
        raise NonRetryableError(error_message) from e
    else:
        return [_format_hn_story_details(story) for story in response.json()["hits"]]