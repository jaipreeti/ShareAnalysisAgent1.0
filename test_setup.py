#!/usr/bin/env python
"""Quick test to verify the setup works."""
import sys
import traceback

try:
    print("Step 1: Importing modules...", flush=True)
    from data_loader import download_intraday, add_direction_label
    from features import build_feature_matrix
    from model import train_model, MODEL_PATH
    print("✓ Imports successful", flush=True)
    
    print("\nStep 2: Downloading AAPL data (7d, 15m)...", flush=True)
    data = download_intraday("AAPL", interval="15m", period="7d")
    print(f"✓ Downloaded {len(data)} bars", flush=True)
    
    print("\nStep 3: Adding direction labels...", flush=True)
    labeled = add_direction_label(data)
    print(f"✓ Labeled {len(labeled)} bars", flush=True)
    
    print("\nStep 4: Building feature matrix...", flush=True)
    dataset = build_feature_matrix(labeled)
    print(f"✓ Built feature matrix with {len(dataset)} rows and {len(dataset.columns)} columns", flush=True)
    
    print("\nStep 5: Training model...", flush=True)
    X = dataset.drop(columns=["direction"])
    y = dataset["direction"]
    model, report, accuracy = train_model(X, y)
    print(f"✓ Training complete! Accuracy: {accuracy:.4f}", flush=True)
    print(f"✓ Model saved to {MODEL_PATH}", flush=True)
    print("\nTraining Report:\n", report)
    
except Exception as e:
    print(f"✗ Error: {e}", file=sys.stderr, flush=True)
    traceback.print_exc(file=sys.stderr)
    sys.exit(1)

print("\n✓ Setup verification complete!", flush=True)
