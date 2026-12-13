import pytest

from fastapi import HTTPException

from app.core.auth import require_admin
from app.core.config import settings


def test_valid_admin_key():

    assert require_admin(
        settings.ADMIN_API_KEY
    ) is True


def test_invalid_admin_key():

    with pytest.raises(HTTPException) as exc:

        require_admin("invalid-key")

    assert exc.value.status_code == 401


def test_missing_admin_key():

    with pytest.raises(HTTPException) as exc:

        require_admin(None)

    assert exc.value.status_code == 401


def test_empty_admin_key():

    with pytest.raises(HTTPException) as exc:

        require_admin("")

    assert exc.value.status_code == 401