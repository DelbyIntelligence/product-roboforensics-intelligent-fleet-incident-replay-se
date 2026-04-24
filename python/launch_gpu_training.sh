#!/bin/bash
#
# GPU Training Launch Script for RoboForensics
#
# REQUIREMENTS:
# - GPU: NVIDIA GPU with at least 8GB VRAM (e.g., RTX 3070, V100, A100)
# - CUDA: CUDA 11.8+ and cuDNN 8.0+
# - RAM: At least 16GB system RAM
# - Storage: At least 10GB free space for checkpoints and logs
#
# RECOMMENDED INSTANCES:
# - AWS: g4dn.xlarge ($0.526/hr) or p3.2xlarge ($3.06/hr)
# - Google Cloud: n1-standard-4 + Tesla T4
# - Azure: NC6 or NC6s_v3
#
# SETUP:
# 1. Install dependencies:
#    pip install -r requirements.txt
#
# 2. Verify GPU:
#    python -c "import torch; print(torch.cuda.is_available())"
#
# 3. Generate data (if not already done):
#    python python/data/generate_data.py --num_incidents 10000
#
# 4. Run this script:
#    bash python/launch_gpu_training.sh
#

set -e

echo "=========================================="
echo "RoboForensics GPU Training Launch"
echo "=========================================="

# Check if CUDA is available
if ! python -c "import torch; assert torch.cuda.is_available(), 'CUDA not available'" 2>/dev/null; then
    echo "ERROR: CUDA not available. Please check your GPU setup."
    echo "Run: python -c 'import torch; print(torch.cuda.is_available())'"
    exit 1
fi

# Print GPU info
echo ""
echo "GPU Information:"
python -c "import torch; print(f'  Device: {torch.cuda.get_device_name(0)}'); print(f'  Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB')"
echo ""

# Check data
DATA_DIR="python/data/incidents"
if [ ! -d "$DATA_DIR" ] || [ -z "$(ls -A $DATA_DIR/*.json 2>/dev/null)" ]; then
    echo "WARNING: No training data found in $DATA_DIR"
    echo "Generating 10,000 synthetic incidents..."
    python python/data/generate_data.py --num_incidents 10000
    echo ""
fi

# Count incidents
NUM_INCIDENTS=$(ls -1 $DATA_DIR/incident_*.json 2>/dev/null | wc -l)
echo "Found $NUM_INCIDENTS training incidents"
echo ""

# Training configuration
# Adjust these based on your GPU memory
BATCH_SIZE=32        # Reduce to 16 or 8 if OOM
NUM_EPOCHS=100       # Full training
D_MODEL=256         # Model dimension
NUM_LAYERS=6        # Transformer layers
NUM_HEADS=8         # Attention heads
EMBEDDING_DIM=128   # Output embedding size
LR=0.0001           # Learning rate
NUM_WORKERS=4       # Data loading workers

echo "Training Configuration:"
echo "  Batch size: $BATCH_SIZE"
echo "  Epochs: $NUM_EPOCHS"
echo "  Model: d_model=$D_MODEL, layers=$NUM_LAYERS, heads=$NUM_HEADS"
echo "  Embedding dimension: $EMBEDDING_DIM"
echo "  Learning rate: $LR"
echo ""

# Create output directories
mkdir -p python/checkpoints
mkdir -p python/logs
mkdir -p python/weights

# Launch training
echo "=========================================="
echo "Starting training..."
echo "=========================================="
echo ""

python python/train.py \
    --data_dir "$DATA_DIR" \
    --input_dim 64 \
    --d_model $D_MODEL \
    --num_heads $NUM_HEADS \
    --num_layers $NUM_LAYERS \
    --embedding_dim $EMBEDDING_DIM \
    --batch_size $BATCH_SIZE \
    --num_epochs $NUM_EPOCHS \
    --lr $LR \
    --weight_decay 1e-5 \
    --temperature 0.07 \
    --device cuda \
    --num_workers $NUM_WORKERS \
    --checkpoint_dir python/checkpoints \
    --log_dir python/logs

echo ""
echo "=========================================="
echo "Training complete!"
echo "=========================================="
echo ""
echo "Model checkpoints saved to: python/checkpoints/"
echo "TensorBoard logs saved to: python/logs/"
echo ""
echo "To view training progress:"
echo "  tensorboard --logdir python/logs"
echo ""
echo "To copy best model to weights directory:"
echo "  cp python/checkpoints/best_model.pt python/weights/"
echo ""
echo "To test inference:"
echo "  python python/inference.py --checkpoint python/checkpoints/best_model.pt"
echo ""
