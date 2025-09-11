from .util import _get_hn_story_info, _format_hn_story_details
from typing import Dict
from restack_ai.function import function, NonRetryableError

@function.defn()
async def get_hn_story_info(story_id: int) -> Dict:
    """
    Fetches detailed information about a specific story including comments.
    """
    try:
        story = _get_hn_story_info(story_id)
    except Exception as e:
        error_message = f"Error during get_hn_story_info: {e}"
        raise NonRetryableError(error_message) from e
    else:
        return _format_hn_story_details(story, basic=False)