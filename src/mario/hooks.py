from mario.config import Settings
from mario.errors import ErrorCategory, ToolFailure
from mario.models import AgentSession


def check_ingest(session: AgentSession, settings: Settings) -> ToolFailure | None:
    """Block ingest_video once the session reached its ingest limit.

    Return None to let the call through, or a ToolFailure that tells Claude
    to ask the user for confirmation.
    """
    if session.ingest_count >= settings.agent_max_ingest:
        session.awaiting_confirmation = True
        return ToolFailure(
            errorCategory=ErrorCategory.PERMISSION,
            isRetryable=False,
            message=(
                f"The limit of {settings.agent_max_ingest} ingested videos for "
                "this session is reached. Do not call ingest_video again. "
                "Tell the user how many videos were ingested and ask whether "
                "to continue."
            ),
        )

    return None
