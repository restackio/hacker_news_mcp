from .util import _get_hn_story_info, _format_hn_story_details
from typing import Dict

def get_hn_story_info(story_id: int) -> Dict:
    """
    Fetches detailed information about a specific story including comments.
    """
    story = _get_hn_story_info(story_id)
    return _format_hn_story_details(story, basic=False)