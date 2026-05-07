import pytest
from unittest.mock import patch, MagicMock
import base64
import os

# We mock google-cloud clients before importing app
with patch('google.cloud.storage.Client'), patch('google.cloud.firestore.Client'):
    import backend.app as app

@pytest.fixture
def client():
    app.app.config['TESTING'] = True
    with app.app.test_client() as client:
        yield client

def test_health_check(client):
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json == {"status": "API is online and ready to serve."}

@patch('backend.app.requests.post')
@patch('backend.app.storage_client')
@patch('backend.app.db')
def test_generate_uncensored_content_success(mock_db, mock_storage, mock_post, client):
    # Setup mock response from GPU
    mock_response = MagicMock()
    mock_response.json.return_value = {"image_data": base64.b64encode(b"fake_image_data").decode('utf-8')}
    mock_response.raise_for_status.return_value = None
    mock_post.return_value = mock_response

    # Setup mock GCS
    mock_bucket = MagicMock()
    mock_blob = MagicMock()
    mock_storage.bucket.return_value = mock_bucket
    mock_bucket.blob.return_value = mock_blob

    # Setup mock Firestore
    mock_doc_ref = MagicMock()
    mock_db.collection.return_value.document.return_value = mock_doc_ref

    response = client.post('/generate', json={"prompt": "test prompt"})

    assert response.status_code == 200
    assert "url" in response.json
    assert response.json["message"] == "Content generated successfully."

    mock_post.assert_called_once()
    mock_storage.bucket.assert_called_once()
    mock_blob.upload_from_string.assert_called_once()
    mock_db.collection.assert_called_once()
    mock_doc_ref.set.assert_called_once()

def test_generate_uncensored_content_no_prompt(client):
    response = client.post('/generate', json={})
    assert response.status_code == 400
    assert response.json == {"error": "A prompt is required to generate content."}

@patch('backend.app.requests.post')
def test_generate_uncensored_content_request_exception(mock_post, client):
    from requests.exceptions import RequestException
    mock_post.side_effect = RequestException("Backend down")

    response = client.post('/generate', json={"prompt": "test prompt"})
    assert response.status_code == 502
    assert response.json == {"error": "Failed to communicate with GPU backend."}

@patch('backend.app.requests.post')
def test_generate_uncensored_content_unexpected_exception(mock_post, client):
    mock_post.side_effect = Exception("Unexpected error")

    response = client.post('/generate', json={"prompt": "test prompt"})
    assert response.status_code == 500
    assert "An unexpected error occurred" in response.json["error"]

@patch('backend.app.requests.post')
def test_generate_uncensored_content_no_image_data(mock_post, client):
    mock_response = MagicMock()
    mock_response.json.return_value = {"some_other_data": "value"}
    mock_response.raise_for_status.return_value = None
    mock_post.return_value = mock_response

    response = client.post('/generate', json={"prompt": "test prompt"})
    assert response.status_code == 200
    assert response.json == {"some_other_data": "value"}
