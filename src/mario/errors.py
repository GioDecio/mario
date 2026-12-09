import logging
from enum import StrEnum
from urllib.error import HTTPError, URLError

import requests
from pydantic import BaseModel
from youtube_transcript_api import (
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeRequestFailed,
)

from mario.models import MalformedVideoId

logger = logging.getLogger(__name__)


class ErrorCategory(StrEnum):
    TRANSIENT = "transient"
    VALIDATION = "validation"
    PERMISSION = "permission"
    INTERNAL = "internal"


class ToolFailure(BaseModel):
    errorCategory: ErrorCategory
    isRetryable: bool
    message: str


def to_failure(error: Exception) -> ToolFailure:
    if isinstance(error, HTTPError) and error.code == 401:
        return ToolFailure(
            errorCategory=ErrorCategory.PERMISSION,
            isRetryable=False,
            message="The owner disabled embedding for this video. Do not retry; tell the user.",
        )
    if isinstance(error, HTTPError) and error.code in (400, 404):
        return ToolFailure(
            errorCategory=ErrorCategory.VALIDATION,
            isRetryable=False,
            message="YouTube has no video with this id. Check the id with the user.",
        )
    if isinstance(error, HTTPError) and error.code >= 500:
        return ToolFailure(
            errorCategory=ErrorCategory.TRANSIENT,
            isRetryable=True,
            message="YouTube server error. Wait a moment, then try again.",
        )
    network_errors = (
        URLError,
        TimeoutError,
        requests.ConnectionError,
        requests.Timeout,
        YouTubeRequestFailed,
    )
    if isinstance(error, network_errors) and not isinstance(error, HTTPError):
        return ToolFailure(
            errorCategory=ErrorCategory.TRANSIENT,
            isRetryable=True,
            message="Could not reach YouTube. Wait a moment, then try again.",
        )
    if isinstance(error, MalformedVideoId):
        return ToolFailure(
            errorCategory=ErrorCategory.VALIDATION,
            isRetryable=False,
            message="Malformed video id. It has 11 characters: letters, digits, - or _. Fix it, then try again.",
        )
    if isinstance(error, FileNotFoundError):
        return ToolFailure(
            errorCategory=ErrorCategory.VALIDATION,
            isRetryable=False,
            message="Video not ingested yet. Call ingest_video, then try again.",
        )
    if isinstance(error, RequestBlocked):
        return ToolFailure(
            errorCategory=ErrorCategory.PERMISSION,
            isRetryable=False,
            message="YouTube is blocking requests from this IP. Do not retry; tell the user.",
        )
    if isinstance(error, (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable)):
        return ToolFailure(
            errorCategory=ErrorCategory.VALIDATION,
            isRetryable=False,
            message="No transcript available for this video. Do not retry; tell the user.",
        )
    logger.error("Unexpected error in a tool call", exc_info=error)
    return ToolFailure(
        errorCategory=ErrorCategory.INTERNAL,
        isRetryable=False,
        message="Unexpected internal error. Tell the user.",
    )
