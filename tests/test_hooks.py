from mario.config import Settings
from mario.errors import ErrorCategory
from mario.hooks import check_ingest
from mario.models import AgentSession


def test_allows_ingest_below_limit():
    settings = Settings(_env_file=None, agent_max_ingest=3)
    session = AgentSession(ingest_count=2)
    assert check_ingest(session, settings) is None


def test_blocks_ingest_at_limit():
    settings = Settings(_env_file=None, agent_max_ingest=3)
    session = AgentSession(ingest_count=3)
    result = check_ingest(session, settings)
    assert result is not None
    assert result.errorCategory == ErrorCategory.PERMISSION
    assert result.isRetryable is False


def test_block_message_mentions_limit():
    settings = Settings(_env_file=None, agent_max_ingest=3)
    session = AgentSession(ingest_count=3)
    result = check_ingest(session, settings)
    assert result is not None
    assert "3" in result.message
    assert "ask whether" in result.message.lower()


def test_blocks_ingest_above_limit():
    settings = Settings(_env_file=None, agent_max_ingest=3)
    session = AgentSession(ingest_count=5)
    assert check_ingest(session, settings) is not None
