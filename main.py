import argparse
import os
import pandas as pd
from data_loader import add_direction_label, download_intraday, INDIAN_STOCKS
from features import build_feature_matrix
from model import load_model, train_model, MODEL_PATH, predict_direction


def train(ticker: str, interval: str, period: str):
    """Train model for a specific ticker."""
    print(f"Downloading data for {ticker}...")
    data = download_intraday(ticker, interval=interval, period=period)
    if data.empty:
        print(f"No data available for {ticker}")
        return

    labeled = add_direction_label(data)
    dataset = build_feature_matrix(labeled)
    X = dataset.drop(columns=["direction"])
    y = dataset["direction"]

    print("Training model...")
    model, report, accuracy = train_model(X, y)
    print("Training complete")
    print(f"Accuracy: {accuracy:.4f}")
    print(report)
    print(f"Saved model to {MODEL_PATH}")


def predict(ticker: str, interval: str, period: str):
    """Predict for a specific ticker."""
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model file not found. Run with --train first.")

    print(f"Loading model from {MODEL_PATH}...")
    model = load_model(MODEL_PATH)
    data = download_intraday(ticker, interval=interval, period=period)
    if data.empty:
        print(f"No data available for {ticker}")
        return

    labeled = add_direction_label(data)
    dataset = build_feature_matrix(labeled)
    if dataset.empty:
        print("Not enough data for prediction")
        return

    latest = dataset.tail(1).drop(columns=["direction"])

    direction, probability = predict_direction(model, latest)
    label = "UP" if direction == 1 else "DOWN"
    print(f"Predicted next bar direction: {label} (probability of UP: {probability:.3f})")


def train_indian_stocks():
    """Train model on multiple Indian stocks."""
    from train_indian import train_indian_model
    train_indian_model()


def parse_args():
    parser = argparse.ArgumentParser(description="ShareAgent Pro - Indian Stock Monitor")
    parser.add_argument("--ticker", help="Ticker symbol, e.g. RELIANCE.NS or AAPL")
    parser.add_argument("--interval", default="15m", help="Intraday interval, e.g. 5m, 15m, 30m")
    parser.add_argument("--period", default="30d", help="Historical period for training/prediction")
    parser.add_argument("--train", action="store_true", help="Train the model")
    parser.add_argument("--predict", action="store_true", help="Predict the next intraday direction")
    parser.add_argument("--train-indian", action="store_true", help="Train model on Indian stocks")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    if args.train_indian:
        train_indian_stocks()
    elif args.train:
        if not args.ticker:
            print("Please specify --ticker for training")
        else:
            train(args.ticker, args.interval, args.period)
    elif args.predict:
        if not args.ticker:
            print("Please specify --ticker for prediction")
        else:
            predict(args.ticker, args.interval, args.period)
    else:
        print("ShareAgent Pro - Indian Stock Monitor")
        print("Usage:")
        print("  Train on Indian stocks: python main.py --train-indian")
        print("  Train on specific stock: python main.py --ticker RELIANCE.NS --train")
        print("  Predict for stock: python main.py --ticker RELIANCE.NS --predict")
        print("  Start GUI: python gui.py")
