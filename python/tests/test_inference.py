"""
Unit tests for inference API.
"""

import pytest
import json
from fastapi.testclient import TestClient
import torch
import numpy as np


# Mock model for testing
@pytest.fixture
def mock_model(monkeypatch):
    """Mock the model for testing without requiring trained weights."""
    import inference

    # Create a dummy model
    from model import create_model

    config = {
        'input_dim': 64,
        'd_model': 128,
        'num_heads': 4,
        'num_layers': 2,
        'embedding_dim': 128,
        'pooling': 'cls'
    }
    model = create_model(config)
    model.eval()

    # Patch the global model
    monkeypatch.setattr(inference, 'model', model)
    monkeypatch.setattr(inference, 'device', torch.device('cpu'))

    # Initialize empty database
    monkeypatch.setattr(inference, 'incident_database', {
        'embeddings': torch.randn(10, 128),  # 10 dummy incidents
        'metadata': [
            {
                'incident_id': f'INC-{i:06d}',
                'event_type': i % 10,
                'robot_id': f'ROBOT-{i}',
                'timestamp': '2024-03-15T12:00:00Z',
                'anomaly_score': np.random.rand()
            }
            for i in range(10)
        ]
    })

    return model


@pytest.fixture
def client(mock_model):
    """Create test client."""
    from inference import app
    return TestClient(app)


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/")
    assert response.status_code == 200

    data = response.json()
    assert 'status' in data
    assert data['status'] == 'healthy'
    assert 'model_loaded' in data
    assert 'database_size' in data


def test_analyze_incident(client):
    """Test incident analysis endpoint."""
    incident_data = {
        'sensor_data': np.random.randn(100, 64).tolist(),
        'event_type': 0,
        'robot_id': 'ROBOT-TEST',
        'timestamp': '2024-03-15T12:00:00Z',
        'metadata': {'test': True}
    }

    response = client.post("/analyze", json=incident_data)
    assert response.status_code == 200

    data = response.json()
    assert 'incident_id' in data
    assert 'embedding' in data
    assert 'anomaly_score' in data
    assert 'similar_incidents' in data
    assert 'analysis' in data

    # Check embedding dimension
    assert len(data['embedding']) == 128

    # Check anomaly score range
    assert 0 <= data['anomaly_score'] <= 1

    # Check analysis fields
    analysis = data['analysis']
    assert 'is_anomaly' in analysis
    assert 'anomaly_confidence' in analysis
    assert 'recommendation' in analysis


def test_search_incidents(client):
    """Test incident search endpoint."""
    search_request = {
        'query_incident_id': 'INC-000001',
        'top_k': 5,
        'similarity_threshold': 0.0
    }

    response = client.post("/search", json=search_request)
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)
    assert len(data) <= 5

    # Check result structure
    if len(data) > 0:
        result = data[0]
        assert 'incident_id' in result
        assert 'similarity_score' in result
        assert 'event_type' in result
        assert 'robot_id' in result


def test_search_nonexistent_incident(client):
    """Test searching for non-existent incident."""
    search_request = {
        'query_incident_id': 'INC-999999',
        'top_k': 5,
        'similarity_threshold': 0.5
    }

    response = client.post("/search", json=search_request)
    assert response.status_code == 404


def test_database_stats(client):
    """Test database statistics endpoint."""
    response = client.get("/database/stats")
    assert response.status_code == 200

    data = response.json()
    assert 'total_incidents' in data
    assert 'event_type_distribution' in data
    assert 'anomaly_rate' in data
    assert 'robots_monitored' in data

    assert data['total_incidents'] >= 0
    assert 0 <= data['anomaly_rate'] <= 1


def test_analyze_invalid_data(client):
    """Test analysis with invalid data."""
    # Missing required field
    invalid_data = {
        'event_type': 0
    }

    response = client.post("/analyze", json=invalid_data)
    assert response.status_code == 422  # Validation error


def test_analyze_empty_sensor_data(client):
    """Test analysis with empty sensor data."""
    incident_data = {
        'sensor_data': [],
        'event_type': 0
    }

    response = client.post("/analyze", json=incident_data)
    # Should handle gracefully (either error or process with defaults)
    assert response.status_code in [200, 400, 422]


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
