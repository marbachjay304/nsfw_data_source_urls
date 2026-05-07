import pytest
from unittest import mock
import os

# Mock GCP before importing app
with mock.patch('google.cloud.storage.Client'), mock.patch('google.cloud.firestore.Client'):
    os.environ['GOOGLE_CLOUD_PROJECT'] = 'test-project'
    os.environ['GPU_BACKEND_URL'] = 'http://localhost:5000/generate'
    from backend.app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_check(client):
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json == {"status": "API is online and ready to serve."}
