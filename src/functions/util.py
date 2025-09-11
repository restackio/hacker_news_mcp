from enum import Enum
from typing import Any, List, Dict, Union, Optional

from dotenv import load_dotenv
import requests

from pydantic import BaseModel, Field, ValidationError
from restack_ai.function import NonRetryableError, function, log

load_dotenv()

# Hacker News API constants
HN_BASE_API_URL = "http://hn.algolia.com/api/v1"
DEFAULT_NUM_STORIES = 10
DEFAULT_NUM_COMMENTS = 10
DEFAULT_COMMENT_DEPTH = 2

class HNStoryType(str, Enum):
    """Enum for Hacker News story types."""
    TOP = "top"
    NEW = "new"
    ASK_HN = "ask_hn"
    SHOW_HN = "show_hn"

class GetHNStoriesInput(BaseModel):
    """Input parameters for fetching Hacker News stories."""

    model_config = {
        "strict": True,
        "extra": "forbid",
        "validate_assignment": True,
        "str_strip_whitespace": True,
    }

    story_type: HNStoryType = Field(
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

class SearchHNStoriesInput(BaseModel):
    """Input parameters for searching Hacker News stories."""

    model_config = {
        "strict": True,
        "extra": "forbid",
        "validate_assignment": True,
        "str_strip_whitespace": True,
    }

    query: str = Field(
        ...,
        title="Search Query",
        description="Search terms to find in HN stories",
        min_length=1,
        max_length=200
    )

    num_results: int = Field(
        default=DEFAULT_NUM_STORIES,
        title="Number of Results",
        description="Number of search results to return",
        ge=1,
        le=100
    )

    search_by_date: bool = Field(
        default=False,
        title="Search by Date",
        description="If True, sorts by date. If False, sorts by relevance"
    )

class GetHNStoryInfoInput(BaseModel):
    """Input parameters for fetching detailed HN story information."""

    model_config = {
        "strict": True,
        "extra": "forbid",
        "validate_assignment": True,
    }

    story_id: int = Field(
        ...,
        title="Story ID",
        description="The ID of the HN story to fetch",
        gt=0
    )

class GetHNUserInfoInput(BaseModel):
    """Input parameters for fetching HN user information."""

    model_config = {
        "strict": True,
        "extra": "forbid",
        "validate_assignment": True,
        "str_strip_whitespace": True,
    }

    user_name: str = Field(
        ...,
        title="Username",
        description="HN username to fetch information for",
        min_length=1,
        max_length=50
    )

    num_stories: int = Field(
        default=DEFAULT_NUM_STORIES,
        title="Number of Stories",
        description="Number of user's stories to include",
        ge=1,
        le=100
    )


def _format_hn_comment_details(comment: Dict, depth: int = DEFAULT_COMMENT_DEPTH, num_comments: int = DEFAULT_NUM_COMMENTS) -> Dict:
    """
    Formats a comment and its replies into a standardized structure.
    """
    output = {
        "author": comment["author"],
        "text": comment["text"],
    }
    if depth > 1 and len(comment.get("children", [])) > 0:
        output["comments"] = [
            _format_hn_comment_details(child, depth - 1, num_comments)
            for child in comment["children"][:num_comments]
        ]
    return output

def _validate_comments_is_list_of_dicts(comments: List[Any]) -> bool:
    """
    Validates if the comments list contains dictionaries or just IDs.
    Returns False if comments contains IDs that need to be fetched, True if comments are already dictionaries.
    """
    if not comments:
        return True
    return not isinstance(comments[0], int)

def _get_hn_story_info(story_id: int) -> Dict:
    """
    Fetches detailed information about a Hacker News story.
    """
    url = f"{HN_BASE_API_URL}/items/{story_id}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()

def _format_hn_story_details(story: Union[Dict, int], basic: bool = True) -> Dict:
    """
    Formats a story's details into a standardized dictionary structure.
    """
    if isinstance(story, int):
        story = _get_hn_story_info(story)
    output = {
        "id": story["story_id"],
        "author": story["author"],
    }
    if "title" in story:
        output["title"] = story["title"]
    if "points" in story:
        output["points"] = story["points"]
    if "url" in story:
        output["url"] = story["url"]
    if not basic:
        if "children" in story and _validate_comments_is_list_of_dicts(story["children"]):
            story = _get_hn_story_info(story["story_id"])
        output["comments"] = [
            _format_hn_comment_details(child) for child in story.get("children", [])
        ]
    return output

def validate_and_use_input(input_data: dict, model_class) -> Any:
    """Validate input data and return typed model."""
    try:
        # This will raise ValidationError if extra fields are provided (strict mode)
        validated_input = model_class.model_validate(input_data)
        return validated_input
    except ValidationError as e:
        raise ValueError(f"Invalid input: {e}") from e