from unittest.mock import patch, Mock

import httpx
import pytest

from app.services.moderation_service import (
    ModerationService,
    UnsafeContentError,
    ModerationUnavailableError
)


def mock_response(output):

    response = Mock()
    response.json.return_value = {
        "response": output
    }

    return response


@patch("app.services.moderation_service.httpx.post")
def test_safe_content(mock_post):

    mock_post.return_value = mock_response("safe")

    result = ModerationService().moderate(
        "Business partnership opportunity"
    )

    assert result["safe"] is True
    assert result["categories"] == []


@patch("app.services.moderation_service.httpx.post")
def test_unsafe_content(mock_post):

    mock_post.return_value = mock_response("unsafe\nS2")

    result = ModerationService().moderate(
        "Unsafe content"
    )

    assert result["safe"] is False
    assert result["categories"] == ["S2"]


@patch("app.services.moderation_service.httpx.post")
def test_unsafe_content_rejected(mock_post):

    mock_post.return_value = mock_response("unsafe\nS2")

    with pytest.raises(UnsafeContentError):

        ModerationService().ensure_safe(
            "Unsafe content"
        )


def test_empty_content():

    result = ModerationService().moderate("")

    assert result["safe"] is False


@patch("app.services.moderation_service.httpx.post")
def test_invalid_model_response(mock_post):

    mock_post.return_value = mock_response("unknown")

    with pytest.raises(ModerationUnavailableError):

        ModerationService().moderate("Test content")


@patch("app.services.moderation_service.httpx.post")
def test_moderation_service_unavailable(mock_post):

    mock_post.side_effect = httpx.ConnectError(
        "Connection failed"
    )

    with pytest.raises(ModerationUnavailableError):

        ModerationService().moderate("Test content")


@patch("app.services.moderation_service.httpx.post")
def test_empty_model_response(mock_post):

    mock_post.return_value = mock_response("")

    with pytest.raises(ModerationUnavailableError):

        ModerationService().moderate("Test content")


@patch("app.services.moderation_service.httpx.post")
def test_safe_content_allowed(mock_post):

    mock_post.return_value = mock_response("safe")

    assert ModerationService().ensure_safe(
        "Business collaboration"
    ) is None