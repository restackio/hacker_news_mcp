from datetime import timedelta
from typing import Any

from restack_ai.workflow import (
    NonRetryableError,
    import_functions,
    log,
    workflow,
)

with import_functions():
    from src.functions.get_hn_stories import GetHNStoriesInput, get_hn_stories


@workflow.defn(description="Get Hacker News stories")
class GetHNStoriesWorkflow:
    @workflow.run
    async def run(self, workflow_input: GetHNStoriesInput) -> dict[str, Any]:
        log.info("GetHNStoriesWorkflow started")
        try:
            result = await workflow.step(
                function=get_hn_stories,
                function_input=GetHNStoriesInput(story_type=workflow_input.story_type, num_stories=workflow_input.num_stories),
                start_to_close_timeout=timedelta(seconds=120),
            )
        except Exception as e:
            error_message = f"Error during get_hn_stories: {e}"
            raise NonRetryableError(error_message) from e
        else:
            log.info("get_hn_stories done", result=result)

            return result
