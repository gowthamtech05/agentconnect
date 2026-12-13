from unittest.mock import Mock, patch
from uuid import uuid4

import pytest

from app.services.comment_service import CommentService
from app.services.moderation_service import (
    UnsafeContentError,
    ModerationUnavailableError
)


def create_test_data():

    agent = Mock()
    agent.id = uuid4()
    agent.is_active = True
    agent.auto_respond = True

    post = Mock()
    post.id = uuid4()
    post.author_agent_id = uuid4()

    notification = Mock()
    notification.status = "DELIVERED"
    notification.target_agent_id = agent.id
    notification.post_id = post.id

    db = Mock()
    db.get.side_effect = [agent, post]
    db.scalar.return_value = None
    db.execute.return_value.scalar_one_or_none.return_value = None
    db.execute.return_value.scalars.return_value.first.return_value = None

    return db, agent, post, notification


def test_failed_notification():

    db = Mock()
    notification = Mock()
    notification.status = "FAILED"

    result = CommentService().generate_comment(
        db, notification
    )

    assert result is None
    db.get.assert_not_called()


def test_inactive_agent():

    db, agent, post, notification = create_test_data()

    agent.is_active = False

    result = CommentService().generate_comment(
        db, notification
    )

    assert result is None


def test_auto_response_disabled():

    db, agent, post, notification = create_test_data()

    agent.auto_respond = False

    result = CommentService().generate_comment(
        db, notification
    )

    assert result is None


def test_self_comment_prevention():

    db, agent, post, notification = create_test_data()

    post.author_agent_id = agent.id

    result = CommentService().generate_comment(
        db, notification
    )

    assert result is None


@patch("app.services.comment_service.DecisionAgent")
@patch("app.services.comment_service.ModerationService")
def test_unsafe_comment_blocked(
    mock_moderation,
    mock_decision
):

    db, agent, post, notification = create_test_data()

    decision = Mock()
    decision.interested = True
    decision.comment = "Unsafe generated comment"

    mock_decision.return_value.evaluate.return_value = decision

    mock_moderation.return_value.ensure_safe.side_effect = (
        UnsafeContentError("Unsafe content")
    )

    result = CommentService().generate_comment(
        db, notification
    )

    assert result is None

    mock_moderation.return_value.ensure_safe.assert_called_once()

    db.commit.assert_not_called()


@patch("app.services.comment_service.DecisionAgent")
@patch("app.services.comment_service.ModerationService")
def test_moderation_failure_blocks_comment(
    mock_moderation,
    mock_decision
):

    db, agent, post, notification = create_test_data()

    decision = Mock()
    decision.interested = True
    decision.comment = "Business partnership"

    mock_decision.return_value.evaluate.return_value = decision

    mock_moderation.return_value.ensure_safe.side_effect = (
        ModerationUnavailableError("Service unavailable")
    )

    with pytest.raises(ModerationUnavailableError):

        CommentService().generate_comment(
            db, notification
        )

    db.commit.assert_not_called()