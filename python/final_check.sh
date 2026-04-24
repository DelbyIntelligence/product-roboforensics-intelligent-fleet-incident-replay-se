#!/bin/bash
echo "=================================================="
echo "RoboForensics Backend - Final Verification"
echo "=================================================="
echo ""

echo "[1/5] Checking file structure..."
files=(
  "model.py"
  "train.py"
  "inference.py"
  "data/generate_data.py"
  "tests/test_model.py"
  "tests/test_inference.py"
  "weights/best_model.pt"
  "weights/checkpoint_epoch_5.pt"
  "test_integration.py"
  "test_inference_cli.py"
  "ENHANCEMENT_SUMMARY.md"
)

for file in "${files[@]}"; do
  if [ -f "$file" ]; then
    echo "  ✓ $file"
  else
    echo "  ✗ $file (MISSING)"
    exit 1
  fi
done

echo ""
echo "[2/5] Checking training data..."
incident_count=$(ls -1 data/incidents/incident_*.json 2>/dev/null | wc -l)
echo "  ✓ Found $incident_count incident files"

echo ""
echo "[3/5] Running unit tests..."
python3 -m pytest tests/ -q --tb=no
if [ $? -ne 0 ]; then
  echo "  ✗ Tests failed"
  exit 1
fi
echo "  ✓ All tests passed"

echo ""
echo "[4/5] Running integration test..."
python3 test_integration.py > /tmp/integration_test.log 2>&1
if [ $? -ne 0 ]; then
  echo "  ✗ Integration test failed"
  cat /tmp/integration_test.log
  exit 1
fi
echo "  ✓ Integration test passed"

echo ""
echo "[5/5] Checking model weights..."
best_model_size=$(stat -f%z weights/best_model.pt 2>/dev/null || stat -c%s weights/best_model.pt 2>/dev/null)
echo "  ✓ best_model.pt: $(($best_model_size / 1024 / 1024)) MB"

echo ""
echo "=================================================="
echo "✅ All checks passed! Backend is production-ready."
echo "=================================================="
