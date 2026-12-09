from urllib.error import HTTPError, URLError

import pytest
import requests
from youtube_transcript_api import (
    IpBlocked,
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeRequestFailed,
)

from mario.errors import ErrorCategory, to_failure
from mario.models import MalformedVideoId, validate_video_id

VIDEO_ID = "dQw4w9WgXcQ"


def http_error(code: int) -> HTTPError:
    return HTTPError("https://example.test", code, "reason", None, None)  # type: ignore[arg-type]


# One entry per row of the error table in story 03.
CASES = [
    pytest.param(
        MalformedVideoId("bad"), "validation", False, "11 characters", id="malformed-id"
    ),
    pytest.param(
        FileNotFoundError(), "validation", False, "ingest_video", id="not-ingested"
    ),
    pytest.param(
        TranscriptsDisabled(VIDEO_ID),
        "validation",
        False,
        "No transcript",
        id="no-captions",
    ),
    pytest.param(
        NoTranscriptFound(VIDEO_ID, ["en"], None),  # type: ignore[arg-type]
        "validation",
        False,
        "No transcript",
        id="no-captions-in-language",
    ),
    pytest.param(
        VideoUnavailable(VIDEO_ID),
        "validation",
        False,
        "No transcript",
        id="video-unavailable",
    ),
    pytest.param(http_error(404), "validation", False, "no video", id="oembed-404"),
    pytest.param(
        http_error(401), "permission", False, "embedding", id="embedding-disabled"
    ),
    pytest.param(
        RequestBlocked(VIDEO_ID), "permission", False, "blocking", id="request-blocked"
    ),
    pytest.param(IpBlocked(VIDEO_ID), "permission", False, "blocking", id="ip-blocked"),
    pytest.param(TimeoutError(), "transient", True, "try again", id="timeout"),
    pytest.param(URLError("no route"), "transient", True, "try again", id="url-error"),
    pytest.param(
        requests.ConnectionError(),
        "transient",
        True,
        "try again",
        id="requests-connection",
    ),
    pytest.param(
        requests.Timeout(), "transient", True, "try again", id="requests-timeout"
    ),
    pytest.param(
        YouTubeRequestFailed(VIDEO_ID, requests.HTTPError("500")),
        "transient",
        True,
        "try again",
        id="captions-request-failed",
    ),
    pytest.param(
        http_error(500), "transient", True, "try again", id="server-error-500"
    ),
    pytest.param(
        http_error(503), "transient", True, "try again", id="server-error-503"
    ),
]


@pytest.mark.parametrize(("error", "category", "retryable", "hint"), CASES)
def test_error_is_mapped_to_its_failure(
    error: Exception, category: str, retryable: bool, hint: str
) -> None:
    failure = to_failure(error)

    assert failure.errorCategory == category
    assert failure.isRetryable is retryable
    assert hint in failure.message


def test_unknown_http_status_is_internal_not_retryable() -> None:
    failure = to_failure(http_error(418))

    assert failure.errorCategory == ErrorCategory.INTERNAL
    assert failure.isRetryable is False


def test_unexpected_error_is_internal_and_leaks_no_detail() -> None:
    failure = to_failure(RuntimeError("secret /path/to/file"))

    assert failure.errorCategory == ErrorCategory.INTERNAL
    assert failure.isRetryable is False
    assert "secret" not in failure.message


def test_validate_video_id_raises_the_error_that_maps_to_validation() -> None:
    with pytest.raises(MalformedVideoId) as raised:
        validate_video_id("bad")

    assert to_failure(raised.value).errorCategory == ErrorCategory.VALIDATION
