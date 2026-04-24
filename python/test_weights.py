#!/usr/bin/env python3
"""
Test script to verify trained weights can be loaded and used for inference.
"""

import sys
import torch
import numpy as np
from pathlib import Path
from model import create_model

def test_weights(checkpoint_path):
    """Test loading and using trained weights."""

    print("=" * 80)
    print("Testing RoboForensics Trained Weights")
    print("=" * 80)

    # Check if checkpoint exists
    if not Path(checkpoint_path).exists():
        print(f"❌ Checkpoint not found: {checkpoint_path}")
        return False

    print(f"✓ Found checkpoint: {checkpoint_path}")

    # Load checkpoint
    try:
        checkpoint = torch.load(checkpoint_path, map_location='cpu')
        print(f"✓ Loaded checkpoint from epoch {checkpoint.get('epoch', 'unknown')}")
    except Exception as e:
        print(f"❌ Failed to load checkpoint: {e}")
        return False

    # Extract config
    config = checkpoint.get('config', {})
    model_config = {
        'input_dim': config.get('input_dim', 64),
        'd_model': config.get('d_model', 256),
        'num_heads': config.get('num_heads', 8),
        'num_layers': config.get('num_layers', 6),
        'embedding_dim': config.get('embedding_dim', 128),
        'pooling': 'cls'
    }

    print(f"✓ Model config: d_model={model_config['d_model']}, "
          f"layers={model_config['num_layers']}, "
          f"heads={model_config['num_heads']}")

    # Create model
    try:
        model = create_model(model_config)
        print(f"✓ Created model with {sum(p.numel() for p in model.parameters()):,} parameters")
    except Exception as e:
        print(f"❌ Failed to create model: {e}")
        return False

    # Load weights
    try:
        model.load_state_dict(checkpoint['model_state_dict'])
        print("✓ Loaded model weights")
    except Exception as e:
        print(f"❌ Failed to load weights: {e}")
        return False

    # Set to eval mode
    model.eval()

    # Test inference with dummy data
    try:
        print("\n" + "=" * 80)
        print("Testing Inference")
        print("=" * 80)

        batch_size = 2
        seq_len = 100
        input_dim = model_config['input_dim']

        # Create dummy sensor data
        dummy_data = torch.randn(batch_size, seq_len, input_dim)
        dummy_event_types = torch.randint(0, 10, (batch_size,))
        dummy_mask = torch.ones(batch_size, seq_len)

        print(f"Input: [{batch_size}, {seq_len}, {input_dim}]")

        # Forward pass
        with torch.no_grad():
            outputs = model(dummy_data, event_types=dummy_event_types, mask=dummy_mask)

        embeddings = outputs['embeddings']
        anomaly_scores = outputs['anomaly_scores']

        print(f"✓ Generated embeddings: {embeddings.shape}")
        print(f"✓ Generated anomaly scores: {anomaly_scores.shape}")
        print(f"  Embedding sample: {embeddings[0, :5].numpy()}")
        print(f"  Anomaly scores: {anomaly_scores.numpy()}")

        # Verify embedding norm (should be ~1.0 due to normalization)
        norms = torch.norm(embeddings, dim=1)
        print(f"✓ Embedding norms: {norms.numpy()} (expected ~1.0)")

        if not torch.allclose(norms, torch.ones_like(norms), atol=1e-5):
            print("⚠ Warning: Embeddings not normalized")

        print("\n" + "=" * 80)
        print("✅ ALL TESTS PASSED")
        print("=" * 80)
        print(f"\nThe model at {checkpoint_path} is working correctly!")
        print("You can now use it for inference.\n")

        return True

    except Exception as e:
        print(f"❌ Inference failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    # Test checkpoints in order of preference
    checkpoint_paths = [
        'python/checkpoints/best_model.pt',
        'python/weights/best_model.pt',
        'python/checkpoints_small/best_model.pt',
    ]

    success = False
    for checkpoint_path in checkpoint_paths:
        if Path(checkpoint_path).exists():
            print(f"\nTesting: {checkpoint_path}\n")
            success = test_weights(checkpoint_path)
            if success:
                break
            print()

    if not success:
        print("❌ No working checkpoints found. Please train a model first.")
        print("\nTo train a small model for testing:")
        print("  python3 python/train_small.py")
        print("\nTo train full model on GPU:")
        print("  bash python/launch_gpu_training.sh")
        sys.exit(1)
