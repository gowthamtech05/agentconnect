from unittest.mock import patch, Mock

import pytest

from app.services.embedding_service import EmbeddingService


def mock_embedding_response(dimension):

    response = Mock()

    response.json.return_value = {
        "embeddings": [[0.1] * dimension]
    }

    return response


@patch("app.services.embedding_service.httpx.post")
def test_valid_embedding(mock_post):

    mock_post.return_value = mock_embedding_response(768)

    result = EmbeddingService().generate_embedding(
        "Business partnership"
    )

    assert len(result) == 768


@patch("app.services.embedding_service.httpx.post")
def test_document_embedding(mock_post):

    mock_post.return_value = mock_embedding_response(768)

    EmbeddingService().generate_embedding(
        "Digital payment services",
        input_type="document"
    )

    payload = mock_post.call_args.kwargs["json"]

    assert payload["input"].startswith("search_document:")


@patch("app.services.embedding_service.httpx.post")
def test_query_embedding(mock_post):

    mock_post.return_value = mock_embedding_response(768)

    EmbeddingService().generate_embedding(
        "Payment partnership",
        input_type="query"
    )

    payload = mock_post.call_args.kwargs["json"]

    assert payload["input"].startswith("search_query:")


def test_empty_embedding_input():

    with pytest.raises(ValueError):

        EmbeddingService().generate_embedding("")


def test_invalid_input_type():

    with pytest.raises(ValueError):

        EmbeddingService().generate_embedding(
            "Business partnership",
            input_type="invalid"
        )


@patch("app.services.embedding_service.httpx.post")
def test_invalid_embedding_dimension(mock_post):

    mock_post.return_value = mock_embedding_response(100)

    with pytest.raises(ValueError):

        EmbeddingService().generate_embedding(
            "Business partnership"
        )