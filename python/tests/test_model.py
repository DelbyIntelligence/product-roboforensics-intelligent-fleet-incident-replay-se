"""
Unit tests for incident embedding model.
"""

import pytest
import torch
from model import (
    IncidentEmbeddingModel,
    create_model,
    ContrastiveLoss,
    AnomalyDetectionLoss,
    PositionalEncoding,
    MultiHeadAttention,
)


@pytest.fixture
def model_config():
    return {
        'input_dim': 32,
        'd_model': 64,
        'num_heads': 4,
        'num_layers': 2,
        'embedding_dim': 32,
        'dropout': 0.1,
        'max_seq_len': 128,
        'num_event_types': 10,
        'pooling': 'cls'
    }


@pytest.fixture
def model(model_config):
    return create_model(model_config)


@pytest.fixture
def sample_input():
    batch_size = 4
    seq_len = 50
    input_dim = 32
    return torch.randn(batch_size, seq_len, input_dim)


def test_model_creation(model_config):
    """Test model creation with custom config."""
    model = create_model(model_config)
    assert isinstance(model, IncidentEmbeddingModel)
    assert model.d_model == 64
    assert model.embedding_dim == 32


def test_model_forward(model, sample_input):
    """Test forward pass through model."""
    batch_size = sample_input.shape[0]
    event_types = torch.randint(0, 10, (batch_size,))

    model.eval()
    with torch.no_grad():
        outputs = model(sample_input, event_types=event_types)

    assert 'embeddings' in outputs
    assert 'anomaly_scores' in outputs
    assert 'pooled_features' in outputs

    # Check shapes
    assert outputs['embeddings'].shape == (batch_size, 32)
    assert outputs['anomaly_scores'].shape == (batch_size,)


def test_embedding_normalization(model, sample_input):
    """Test that embeddings are L2 normalized."""
    batch_size = sample_input.shape[0]
    event_types = torch.randint(0, 10, (batch_size,))

    model.eval()
    with torch.no_grad():
        outputs = model(sample_input, event_types=event_types)
        embeddings = outputs['embeddings']

    # Check L2 normalization
    norms = torch.norm(embeddings, p=2, dim=1)
    assert torch.allclose(norms, torch.ones_like(norms), atol=1e-6)


def test_masking(model):
    """Test that masking works correctly."""
    batch_size = 2
    seq_len = 50
    input_dim = 32

    # Create input with different sequence lengths
    x = torch.randn(batch_size, seq_len, input_dim)
    mask = torch.ones(batch_size, seq_len)
    mask[0, 30:] = 0  # First sequence has length 30
    mask[1, 40:] = 0  # Second sequence has length 40

    model.eval()
    with torch.no_grad():
        outputs = model(x, mask=mask)

    assert outputs['embeddings'].shape == (batch_size, 32)


def test_pooling_methods(model_config):
    """Test different pooling methods."""
    pooling_methods = ['cls', 'mean', 'max']

    for pooling in pooling_methods:
        config = model_config.copy()
        config['pooling'] = pooling
        model = create_model(config)

        x = torch.randn(2, 50, 32)
        model.eval()
        with torch.no_grad():
            outputs = model(x)

        assert outputs['embeddings'].shape == (2, 32)


def test_contrastive_loss():
    """Test contrastive loss computation."""
    loss_fn = ContrastiveLoss(temperature=0.07)

    # Create embeddings with known similarities
    embeddings = torch.tensor([
        [1.0, 0.0, 0.0],
        [0.9, 0.1, 0.0],  # Similar to first
        [0.0, 1.0, 0.0],
        [0.0, 0.9, 0.1],  # Similar to third
    ])
    embeddings = torch.nn.functional.normalize(embeddings, p=2, dim=1)

    labels = torch.tensor([0, 0, 1, 1])

    loss = loss_fn(embeddings, labels)

    assert loss.item() >= 0
    assert not torch.isnan(loss)


def test_anomaly_loss():
    """Test anomaly detection loss."""
    loss_fn = AnomalyDetectionLoss()

    anomaly_scores = torch.tensor([0.1, 0.9, 0.2, 0.8])
    labels = torch.tensor([0, 1, 0, 1])

    loss = loss_fn(anomaly_scores, labels)

    assert loss.item() >= 0
    assert not torch.isnan(loss)


def test_positional_encoding():
    """Test positional encoding."""
    d_model = 64
    max_len = 100
    pos_encoder = PositionalEncoding(d_model, max_len)

    seq_len = 50
    batch_size = 2
    x = torch.randn(seq_len, batch_size, d_model)

    output = pos_encoder(x)

    assert output.shape == (seq_len, batch_size, d_model)


def test_multi_head_attention():
    """Test multi-head attention mechanism."""
    d_model = 64
    num_heads = 8
    attn = MultiHeadAttention(d_model, num_heads)

    batch_size = 2
    seq_len = 50
    x = torch.randn(batch_size, seq_len, d_model)

    output, weights = attn(x, x, x)

    assert output.shape == (batch_size, seq_len, d_model)
    assert weights.shape == (batch_size, num_heads, seq_len, seq_len)


def test_gradient_flow(model, sample_input):
    """Test that gradients flow through the model."""
    batch_size = sample_input.shape[0]
    event_types = torch.randint(0, 10, (batch_size,))

    model.train()
    outputs = model(sample_input, event_types=event_types)

    # Create dummy loss
    loss = outputs['embeddings'].sum() + outputs['anomaly_scores'].sum()
    loss.backward()

    # Check that gradients exist
    for name, param in model.named_parameters():
        if param.requires_grad:
            assert param.grad is not None, f"No gradient for {name}"


def test_model_device_compatibility(model_config):
    """Test model works on CPU (GPU test requires CUDA)."""
    model = create_model(model_config)
    model = model.to('cpu')

    x = torch.randn(2, 50, 32)
    event_types = torch.randint(0, 10, (2,))

    model.eval()
    with torch.no_grad():
        outputs = model(x, event_types=event_types)

    assert outputs['embeddings'].device.type == 'cpu'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
