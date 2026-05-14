#!/usr/bin/env python
"""Train the ShareAgent model on Indian stocks."""
import sys
import traceback
from data_loader import download_multiple_stocks, INDIAN_STOCKS, add_direction_label
from features import build_feature_matrix
from model import train_model
import pandas as pd


def train_indian_model():
    """Train model on Indian stocks."""
    print("🚀 Training ShareAgent Pro on Indian Stocks")
    print("=" * 50)

    # Download data for top 10 stocks for training
    train_stocks = INDIAN_STOCKS[:10]  # RELIANCE, TCS, HDFC, etc.
    print(f"Downloading data for {len(train_stocks)} stocks...")

    stock_data = download_multiple_stocks(train_stocks, interval="15m", period="30d")

    if not stock_data:
        print("❌ No data downloaded. Check internet connection.")
        return False

    print(f"✅ Downloaded data for {len(stock_data)} stocks")

    # Process and combine data
    all_datasets = []
    for ticker, data in stock_data.items():
        try:
            labeled = add_direction_label(data)
            if len(labeled) > 20:
                dataset = build_feature_matrix(labeled)
                if not dataset.empty:
                    all_datasets.append(dataset)
                    print(f"✓ Processed {ticker}: {len(dataset)} samples")
        except Exception as e:
            print(f"✗ Error processing {ticker}: {e}")
            continue

    if not all_datasets:
        print("❌ No valid datasets created")
        return False

    # Combine all data
    combined_data = pd.concat(all_datasets, ignore_index=True)
    print(f"📊 Combined dataset: {len(combined_data)} total samples")

    # Split features and target
    X = combined_data.drop(columns=["direction"])
    y = combined_data["direction"]

    print("🤖 Training model...")
    model, report, accuracy = train_model(X, y, "share_agent_model.joblib")

    print("✅ Training Complete!")
    print(".4f")
    print("\nClassification Report:")
    print(report)

    return True


if __name__ == "__main__":
    try:
        success = train_indian_model()
        if success:
            print("\n🎉 Model trained successfully! You can now start monitoring.")
            print("Run: python gui.py or double-click Start_GUI.bat")
        else:
            print("\n❌ Training failed. Check the errors above.")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        traceback.print_exc()
        sys.exit(1)