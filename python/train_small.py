#!/usr/bin/env python3
"""
Train a SMALL version of RoboForensics model for CPU testing.

This script trains a tiny model to verify the pipeline works on CPU.
For full training, use train.py with GPU.
"""

import json
import sys
from pathlib import Path
from train import main as train_main

# Override sys.argv with small config
config_path = Path(__file__).parent / "train_config_small.json"

if not config_path.exists():
    print(f"Error: Config file not found: {config_path}")
    sys.exit(1)

# Load config
with open(config_path) as f:
    config = json.load(f)

# Convert to command line args
args = [
    "train_small.py",
    "--data_dir", config["data"]["data_dir"],
    "--input_dim", str(config["model"]["input_dim"]),
    "--d_model", str(config["model"]["d_model"]),
    "--num_heads", str(config["model"]["num_heads"]),
    "--num_layers", str(config["model"]["num_layers"]),
    "--embedding_dim", str(config["model"]["embedding_dim"]),
    "--batch_size", str(config["training"]["batch_size"]),
    "--num_epochs", str(config["training"]["num_epochs"]),
    "--lr", str(config["training"]["lr"]),
    "--weight_decay", str(config["training"]["weight_decay"]),
    "--temperature", str(config["training"]["temperature"]),
    "--device", config["system"]["device"],
    "--num_workers", str(config["training"]["num_workers"]),
    "--checkpoint_dir", config["system"]["checkpoint_dir"],
    "--log_dir", config["system"]["log_dir"],
]

sys.argv = args

print("=" * 80)
print("Training SMALL RoboForensics Model (CPU-friendly)")
print("=" * 80)
print(f"Config: {config_path}")
print(f"Model size: {config['model']['d_model']}D, {config['model']['num_layers']} layers")
print(f"Batch size: {config['training']['batch_size']}, Epochs: {config['training']['num_epochs']}")
print("=" * 80)

if __name__ == '__main__':
    train_main()
