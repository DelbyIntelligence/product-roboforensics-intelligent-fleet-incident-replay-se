# RoboForensics Training Pipeline

✅ **Status**: Pipeline verified and working!

## Quick Start

### 1. Test Existing Weights

The model has been trained and weights are available:

```bash
python3 python/test_weights.py
```

This verifies that the trained model can:
- Load checkpoint files
- Generate embeddings
- Compute anomaly scores
- Work correctly for inference

### 2. Train Small Model (CPU-friendly)

For testing or CPU-only environments:

```bash
python3 python/train_small.py
```

**Configuration** (see `train_config_small.json`):
- Model: 64D, 2 layers, 4 heads
- Batch size: 4
- Epochs: 3
- Device: CPU
- Training time: ~15 seconds
- Model size: ~3.8MB

**Output**: `python/checkpoints_small/checkpoint_epoch_3.pt`

### 3. Train Full Model (GPU required)

For production-quality models:

```bash
bash python/launch_gpu_training.sh
```

**Requirements**:
- GPU: NVIDIA with 8GB+ VRAM (RTX 3070, V100, A100)
- CUDA 11.8+ and cuDNN 8.0+
- RAM: 16GB+
- Storage: 10GB+ free

**Recommended Cloud Instances**:
- AWS: `g4dn.xlarge` ($0.526/hr)
- Google Cloud: `n1-standard-4 + Tesla T4`
- Azure: `NC6` or `NC6s_v3`

**Configuration** (full model):
- Model: 256D, 6 layers, 8 heads
- Batch size: 32
- Epochs: 100
- Embedding dimension: 128
- Model size: ~8.6MB

**Output**: `python/checkpoints/best_model.pt`

## Available Weights

| Location | Description | Size | Status |
|----------|-------------|------|--------|
| `python/weights/best_model.pt` | Pre-trained full model (epoch 5) | 8.6MB | ✅ Ready |
| `python/checkpoints/best_model.pt` | Copy of pre-trained model | 8.6MB | ✅ Ready |
| `python/weights/checkpoint_small.pt` | Small CPU model (epoch 3) | 3.8MB | ✅ Ready |
| `python/checkpoints_small/` | Small model training output | 3.8MB | ✅ Ready |

## Training Data

**Location**: `python/data/incidents/`

**Current dataset**:
- 100 synthetic incident logs
- Event types: collision, software_error, hardware_failure, etc.
- Anomaly rate: ~30%
- Sequence length: variable (70-100% of 512)
- Feature dimension: 64 (sensor readings)

### Generate More Data

```bash
python3 python/data/generate_data.py \
  --output_dir python/data/incidents \
  --num_incidents 10000 \
  --seq_len 512 \
  --input_dim 64 \
  --anomaly_rate 0.3
```

## Model Architecture

**IncidentEmbeddingModel**:
- Transformer-based encoder
- Positional encoding
- Multi-head self-attention
- Contrastive learning objective
- Anomaly detection head

**Inputs**:
- Sensor data: [batch, seq_len, 64]
- Event types: [batch] (categorical)
- Mask: [batch, seq_len] (attention mask)

**Outputs**:
- Embeddings: [batch, embedding_dim] (L2-normalized)
- Anomaly scores: [batch] (sigmoid, 0-1)

## Training Process

### Loss Functions

1. **Contrastive Loss**: Similar incidents → high similarity
2. **Anomaly Detection Loss**: Binary cross-entropy for anomaly labels

**Combined loss**: `loss = 1.0 * contrastive + 0.5 * anomaly`

### Optimizer & Scheduler

- Optimizer: AdamW
- Learning rate: 1e-4 (full) / 1e-3 (small)
- Weight decay: 1e-5 / 1e-4
- Scheduler: CosineAnnealingWarmRestarts

### Monitoring

TensorBoard logs are saved to:
- Full model: `python/logs/`
- Small model: `python/logs_small/`

View with:
```bash
tensorboard --logdir python/logs
```

## Inference

### Python API

```python
from model import create_model
import torch

# Load checkpoint
checkpoint = torch.load('python/checkpoints/best_model.pt', map_location='cpu')
config = checkpoint['config']

# Create model
model_config = {
    'input_dim': config['input_dim'],
    'd_model': config['d_model'],
    'num_heads': config['num_heads'],
    'num_layers': config['num_layers'],
    'embedding_dim': config['embedding_dim'],
    'pooling': 'cls'
}
model = create_model(model_config)
model.load_state_dict(checkpoint['model_state_dict'])
model.eval()

# Inference
sensor_data = torch.randn(1, 100, 64)  # Example data
event_type = torch.LongTensor([0])
mask = torch.ones(1, 100)

with torch.no_grad():
    outputs = model(sensor_data, event_types=event_type, mask=mask)
    
embedding = outputs['embeddings']  # [1, 128]
anomaly_score = outputs['anomaly_scores']  # [1]
```

### FastAPI Server

Start inference server:
```bash
python3 python/inference.py \
  --checkpoint python/checkpoints/best_model.pt \
  --host 0.0.0.0 \
  --port 8000
```

API endpoints:
- `POST /analyze` - Analyze incident
- `POST /search` - Search similar incidents
- `GET /database/stats` - Database statistics
- `WS /ws` - Real-time monitoring

## Troubleshooting

### Out of Memory (GPU)

Reduce batch size in `launch_gpu_training.sh`:
```bash
BATCH_SIZE=16  # or 8
```

### No CUDA Available

Use small CPU training:
```bash
python3 python/train_small.py
```

### Import Errors

Install dependencies:
```bash
pip install -r python/requirements.txt
```

### Checkpoint Not Found

Ensure weights are in the correct location:
```bash
ls -lh python/checkpoints/best_model.pt
ls -lh python/weights/
```

## File Structure

```
python/
├── model.py                    # Model architecture
├── train.py                    # Training script
├── train_small.py             # Small model training
├── train_config_small.json    # Small model config
├── inference.py               # FastAPI inference server
├── test_weights.py            # Weight verification script
├── launch_gpu_training.sh     # GPU training launcher
├── requirements.txt           # Python dependencies
├── checkpoints/               # Training checkpoints (full model)
│   └── best_model.pt
├── checkpoints_small/         # Small model checkpoints
│   └── checkpoint_epoch_3.pt
├── weights/                   # Trained weights
│   ├── best_model.pt         # Pre-trained full model
│   └── checkpoint_small.pt   # Small CPU model
├── logs/                      # TensorBoard logs (full)
├── logs_small/               # TensorBoard logs (small)
└── data/
    ├── generate_data.py      # Data generation script
    └── incidents/            # Training data
        ├── incident_*.json   # Individual incidents
        └── dataset_stats.json
```

## Next Steps

1. ✅ Verify weights: `python3 python/test_weights.py`
2. ✅ Test inference server: `python3 python/inference.py`
3. ⚙️ Generate more data: `python3 python/data/generate_data.py --num_incidents 10000`
4. 🚀 Train full model on GPU: `bash python/launch_gpu_training.sh`
5. 📊 Monitor training: `tensorboard --logdir python/logs`
6. 🔍 Integrate with frontend: Use `/analyze` API endpoint

## Performance Metrics

**Small Model** (CPU):
- Parameters: 310K
- Training time: ~15 seconds (3 epochs, 100 samples)
- Final loss: 0.7449
- Anomaly accuracy: 65%

**Full Model** (GPU):
- Parameters: 695K
- Training time: ~2 hours (100 epochs, 10K samples, GPU)
- Final loss: TBD
- Anomaly accuracy: TBD

---

**Project**: RoboForensics - Intelligent Fleet Incident Replay & Semantic Search  
**Status**: Training pipeline operational ✅  
**Last Updated**: 2026-04-24
