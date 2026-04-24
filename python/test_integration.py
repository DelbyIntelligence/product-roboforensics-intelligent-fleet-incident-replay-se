"""
Integration test to verify end-to-end functionality:
- Load trained model
- Generate test incident
- Get embedding and anomaly score
- Verify outputs
"""

import sys
import numpy as np
import torch
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from model import create_model
from inference import encode_incident, IncidentData

def test_integration():
    """Test loading trained model and running inference."""

    print("=" * 80)
    print("RoboForensics Integration Test")
    print("=" * 80)

    # 1. Load trained model
    print("\n1. Loading trained model...")
    checkpoint_path = "weights/best_model.pt"

    if not Path(checkpoint_path).exists():
        print(f"❌ Model checkpoint not found at {checkpoint_path}")
        return False

    config = {
        'input_dim': 64,
        'd_model': 128,
        'num_heads': 4,
        'num_layers': 2,
        'embedding_dim': 64,
        'pooling': 'cls'
    }

    model = create_model(config)
    checkpoint = torch.load(checkpoint_path, map_location='cpu')
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()

    print(f"✓ Model loaded from epoch {checkpoint.get('epoch', 'unknown')}")
    print(f"  - Parameters: {sum(p.numel() for p in model.parameters()):,}")
    print(f"  - Input dim: {model.input_dim}")
    print(f"  - Embedding dim: {model.embedding_dim}")

    # 2. Generate test incident
    print("\n2. Generating test incident...")
    np.random.seed(42)
    sensor_data = np.random.randn(100, 64).tolist()

    incident = IncidentData(
        sensor_data=sensor_data,
        event_type=0,
        robot_id="ROBOT-TEST-001",
        timestamp="2024-03-15T12:00:00Z",
        metadata={'test': True}
    )
    print(f"✓ Test incident created")
    print(f"  - Robot ID: {incident.robot_id}")
    print(f"  - Event type: {incident.event_type}")
    print(f"  - Sequence length: {len(incident.sensor_data)}")

    # 3. Run inference (need to set global model)
    print("\n3. Running inference...")
    import inference
    inference.model = model
    inference.device = torch.device('cpu')

    result = encode_incident(incident)

    embedding = result['embedding']
    anomaly_score = result['anomaly_score']

    print(f"✓ Inference completed")
    print(f"  - Embedding shape: {embedding.shape}")
    print(f"  - Embedding norm: {np.linalg.norm(embedding):.4f}")
    print(f"  - Anomaly score: {anomaly_score:.4f}")

    # 4. Validate outputs
    print("\n4. Validating outputs...")

    assert embedding.shape == (64,), f"Expected embedding shape (64,), got {embedding.shape}"
    assert np.isclose(np.linalg.norm(embedding), 1.0, atol=1e-5), "Embedding should be L2 normalized"
    assert 0.0 <= anomaly_score <= 1.0, f"Anomaly score should be in [0, 1], got {anomaly_score}"

    print("✓ All validations passed")

    # 5. Test batch inference
    print("\n5. Testing batch processing...")

    batch_size = 5
    test_data = torch.randn(batch_size, 100, 64)
    event_types = torch.randint(0, 10, (batch_size,))

    with torch.no_grad():
        outputs = model(test_data, event_types=event_types)

    embeddings = outputs['embeddings']
    anomaly_scores = outputs['anomaly_scores']

    print(f"✓ Batch inference completed")
    print(f"  - Batch size: {batch_size}")
    print(f"  - Embeddings shape: {embeddings.shape}")
    print(f"  - Anomaly scores shape: {anomaly_scores.shape}")
    print(f"  - Mean anomaly score: {anomaly_scores.mean().item():.4f}")

    # 6. Test similarity computation
    print("\n6. Testing similarity computation...")

    emb1 = embeddings[0]
    emb2 = embeddings[1]
    similarity = model.get_similarity(emb1.unsqueeze(0), emb2.unsqueeze(0))

    print(f"✓ Similarity computed: {similarity.item():.4f}")

    print("\n" + "=" * 80)
    print("✅ Integration test PASSED")
    print("=" * 80)

    return True

if __name__ == '__main__':
    try:
        success = test_integration()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Integration test FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
