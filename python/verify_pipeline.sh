#!/bin/bash
#
# Verify RoboForensics Training Pipeline
#
# This script checks that all components are in place and working.
#

set -e

echo "=========================================="
echo "RoboForensics Pipeline Verification"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

SUCCESS=0
WARNINGS=0
FAILURES=0

check_file() {
    local file=$1
    local desc=$2
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓${NC} $desc: $file"
        SUCCESS=$((SUCCESS + 1))
    else
        echo -e "${RED}✗${NC} $desc: $file (NOT FOUND)"
        FAILURES=$((FAILURES + 1))
    fi
}

check_dir() {
    local dir=$1
    local desc=$2
    if [ -d "$dir" ]; then
        local count=$(ls -1 "$dir" 2>/dev/null | wc -l)
        echo -e "${GREEN}✓${NC} $desc: $dir ($count files)"
        SUCCESS=$((SUCCESS + 1))
    else
        echo -e "${RED}✗${NC} $desc: $dir (NOT FOUND)"
        FAILURES=$((FAILURES + 1))
    fi
}

check_command() {
    local cmd=$1
    local desc=$2
    if command -v "$cmd" &> /dev/null; then
        echo -e "${GREEN}✓${NC} $desc: $cmd"
        SUCCESS=$((SUCCESS + 1))
    else
        echo -e "${YELLOW}⚠${NC} $desc: $cmd (NOT FOUND)"
        WARNINGS=$((WARNINGS + 1))
    fi
}

# Check Python
echo "Checking Python environment..."
check_command "python3" "Python 3"
echo ""

# Check core files
echo "Checking core files..."
check_file "python/model.py" "Model definition"
check_file "python/train.py" "Training script"
check_file "python/train_small.py" "Small training script"
check_file "python/train_config_small.json" "Small config"
check_file "python/inference.py" "Inference server"
check_file "python/test_weights.py" "Verification script"
check_file "python/launch_gpu_training.sh" "GPU training launcher"
check_file "python/data/generate_data.py" "Data generator"
check_file "python/requirements.txt" "Requirements"
echo ""

# Check trained weights
echo "Checking trained weights..."
check_file "python/weights/best_model.pt" "Pre-trained model (full)"
check_file "python/checkpoints/best_model.pt" "Checkpoint (full)"
check_file "python/weights/checkpoint_small.pt" "Pre-trained model (small)"
echo ""

# Check data
echo "Checking training data..."
check_dir "python/data/incidents" "Incident data directory"
if [ -d "python/data/incidents" ]; then
    incident_count=$(ls -1 python/data/incidents/incident_*.json 2>/dev/null | wc -l)
    if [ "$incident_count" -gt 0 ]; then
        echo -e "${GREEN}✓${NC} Found $incident_count incident files"
        SUCCESS=$((SUCCESS + 1))
    else
        echo -e "${YELLOW}⚠${NC} No incident files found (run generate_data.py)"
        WARNINGS=$((WARNINGS + 1))
    fi
fi
echo ""

# Test Python imports
echo "Testing Python imports..."
if python3 -c "import torch; import numpy; import tqdm" 2>/dev/null; then
    echo -e "${GREEN}✓${NC} Core dependencies available"
    SUCCESS=$((SUCCESS + 1))
else
    echo -e "${RED}✗${NC} Missing dependencies (run: pip install -r python/requirements.txt)"
    FAILURES=$((FAILURES + 1))
fi
echo ""

# Test model loading
echo "Testing model loading..."
if python3 python/test_weights.py > /tmp/roboforensics_test.log 2>&1; then
    echo -e "${GREEN}✓${NC} Model loads and works correctly"
    SUCCESS=$((SUCCESS + 1))
else
    echo -e "${RED}✗${NC} Model loading failed (see /tmp/roboforensics_test.log)"
    FAILURES=$((FAILURES + 1))
fi
echo ""

# Summary
echo "=========================================="
echo "Summary"
echo "=========================================="
echo -e "${GREEN}Success:${NC}  $SUCCESS checks passed"
if [ $WARNINGS -gt 0 ]; then
    echo -e "${YELLOW}Warnings:${NC} $WARNINGS checks"
fi
if [ $FAILURES -gt 0 ]; then
    echo -e "${RED}Failures:${NC} $FAILURES checks"
fi
echo ""

if [ $FAILURES -eq 0 ]; then
    echo -e "${GREEN}✅ Pipeline is OPERATIONAL${NC}"
    echo ""
    echo "Quick commands:"
    echo "  • Test weights:      python3 python/test_weights.py"
    echo "  • Train small model: python3 python/train_small.py"
    echo "  • Train full model:  bash python/launch_gpu_training.sh"
    echo "  • Start inference:   python3 python/inference.py"
    echo ""
    exit 0
else
    echo -e "${RED}❌ Pipeline has issues${NC}"
    echo ""
    echo "Please fix the failures above before proceeding."
    echo ""
    exit 1
fi
