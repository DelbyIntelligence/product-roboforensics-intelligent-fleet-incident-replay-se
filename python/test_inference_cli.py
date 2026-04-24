#!/usr/bin/env python3
"""
CLI tool to test the RoboForensics inference server.

Usage:
    python test_inference_cli.py --checkpoint weights/best_model.pt
"""

import argparse
import sys
import numpy as np
import torch
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from model import create_model
from inference import encode_incident, IncidentData, load_model as inference_load_model
import inference

def main():
    parser = argparse.ArgumentParser(
        description='Test RoboForensics inference with trained model'
    )
    parser.add_argument(
        '--checkpoint',
        type=str,
        default='weights/best_model.pt',
        help='Path to model checkpoint'
    )
    parser.add_argument(
        '--num_tests',
        type=int,
        default=5,
        help='Number of test incidents to generate'
    )
    parser.add_argument(
        '--seq_len',
        type=int,
        default=100,
        help='Sequence length for test data'
    )

    args = parser.parse_args()

    print("=" * 80)
    print("RoboForensics Inference Test CLI")
    print("=" * 80)
    print(f"Checkpoint: {args.checkpoint}")
    print(f"Number of tests: {args.num_tests}")
    print(f"Sequence length: {args.seq_len}")
    print("=" * 80)

    # Load model
    print("\n[1/3] Loading model...")
    if not Path(args.checkpoint).exists():
        print(f"❌ Error: Checkpoint not found at {args.checkpoint}")
        return 1

    config = {
        'input_dim': 64,
        'd_model': 128,
        'num_heads': 4,
        'num_layers': 2,
        'embedding_dim': 64,
        'pooling': 'cls'
    }

    inference_load_model(args.checkpoint, config)
    print(f"✓ Model loaded successfully")
    print(f"  Model parameters: {sum(p.numel() for p in inference.model.parameters()):,}")

    # Generate and process test incidents
    print(f"\n[2/3] Processing {args.num_tests} test incidents...")

    results = []
    event_types = ['collision', 'software_error', 'hardware_failure', 'network_timeout', 'battery_critical']

    for i in range(args.num_tests):
        # Generate synthetic incident
        event_type = i % len(event_types)
        sensor_data = np.random.randn(args.seq_len, 64).tolist()

        incident = IncidentData(
            sensor_data=sensor_data,
            event_type=event_type,
            robot_id=f"ROBOT-{i+1:03d}",
            timestamp=f"2024-03-15T12:{i:02d}:00Z",
            metadata={'test_id': i}
        )

        # Run inference
        result = encode_incident(incident)

        results.append({
            'incident': incident,
            'embedding': result['embedding'],
            'anomaly_score': result['anomaly_score']
        })

        print(f"  Test {i+1}/{args.num_tests}: {event_types[event_type]:20s} "
              f"| Anomaly: {result['anomaly_score']:.4f} | Robot: {incident.robot_id}")

    # Analyze results
    print(f"\n[3/3] Analysis...")

    anomaly_scores = [r['anomaly_score'] for r in results]
    embeddings = np.array([r['embedding'] for r in results])

    print(f"  Anomaly scores:")
    print(f"    Mean:   {np.mean(anomaly_scores):.4f}")
    print(f"    Std:    {np.std(anomaly_scores):.4f}")
    print(f"    Min:    {np.min(anomaly_scores):.4f}")
    print(f"    Max:    {np.max(anomaly_scores):.4f}")
    print(f"    Median: {np.median(anomaly_scores):.4f}")

    print(f"\n  Embeddings:")
    print(f"    Shape: {embeddings.shape}")
    print(f"    Mean norm: {np.linalg.norm(embeddings, axis=1).mean():.4f}")

    # Compute pairwise similarities
    print(f"\n  Pairwise similarities (cosine):")
    from sklearn.metrics.pairwise import cosine_similarity
    similarities = cosine_similarity(embeddings)

    # Get most similar pair
    np.fill_diagonal(similarities, -1)  # Exclude self-similarity
    max_idx = np.unravel_index(similarities.argmax(), similarities.shape)
    max_sim = similarities[max_idx]

    print(f"    Most similar pair: Test {max_idx[0]+1} <-> Test {max_idx[1]+1} (similarity: {max_sim:.4f})")

    # Get least similar pair
    min_idx = np.unravel_index(similarities.argmin(), similarities.shape)
    min_sim = similarities[min_idx]

    print(f"    Least similar pair: Test {min_idx[0]+1} <-> Test {min_idx[1]+1} (similarity: {min_sim:.4f})")

    print("\n" + "=" * 80)
    print("✅ Inference test completed successfully")
    print("=" * 80)

    return 0

if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
