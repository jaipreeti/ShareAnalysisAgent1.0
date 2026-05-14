import pandas as pd
import pandas_ta as ta


def add_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["sma_10"] = df["close"].rolling(10).mean()
    df["ema_20"] = df["close"].ewm(span=20, adjust=False).mean()
    df["rsi_14"] = ta.rsi(df["close"], length=14)
    macd = ta.macd(df["close"], fast=12, slow=26, signal=9)
    macd_col = [c for c in macd.columns if 'MACD' in c and 'SIGNAL' not in c]
    signal_col = [c for c in macd.columns if 'SIGNAL' in c]
    if macd_col and signal_col:
        df["macd"] = macd[macd_col[0]]
        df["macd_signal"] = macd[signal_col[0]]
    else:
        df["macd"] = 0
        df["macd_signal"] = 0
    df["atr_14"] = ta.atr(df["high"], df["low"], df["close"], length=14)
    bb = ta.bbands(df["close"], length=20, std=2)
    bb_cols = [c for c in bb.columns if 'BBU' in c]
    if bb_cols:
        df["bb_upper"] = bb[bb_cols[0]]
        df["bb_lower"] = bb[[c for c in bb.columns if 'BBL' in c][0]]
        df["bb_pct"] = (df["close"] - df["bb_lower"]) / (df["bb_upper"] - df["bb_lower"])
    else:
        df["bb_upper"] = 0
        df["bb_lower"] = 0
        df["bb_pct"] = 0
    stoch = ta.stoch(df["high"], df["low"], df["close"], k=14, d=3)
    stoch_k = [c for c in stoch.columns if 'STOCHk' in c]
    stoch_d = [c for c in stoch.columns if 'STOCHd' in c]
    if stoch_k and stoch_d:
        df["stoch_k"] = stoch[stoch_k[0]]
        df["stoch_d"] = stoch[stoch_d[0]]
    else:
        df["stoch_k"] = 0
        df["stoch_d"] = 0
    df["obv"] = ta.obv(df["close"], df["volume"])
    df["adx_14"] = ta.adx(df["high"], df["low"], df["close"], length=14)["ADX_14"]

    return df


def add_candlestick_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["body_size"] = abs(df["close"] - df["open"])
    df["range_size"] = df["high"] - df["low"]
    df["body_ratio"] = df["body_size"] / df["range_size"].replace(0, 1)
    df["upper_shadow"] = df["high"] - df[["open", "close"]].max(axis=1)
    df["lower_shadow"] = df[["open", "close"]].min(axis=1) - df["low"]
    df["bullish_engulfing"] = ((df["close"] > df["open"]) & (df["close"].shift(1) < df["open"].shift(1)) &
                                (df["close"] > df["open"].shift(1)) & (df["open"] < df["close"].shift(1))).astype(int)
    df["bearish_engulfing"] = ((df["close"] < df["open"]) & (df["close"].shift(1) > df["open"].shift(1)) &
                                 (df["close"] < df["open"].shift(1)) & (df["open"] > df["close"].shift(1))).astype(int)
    df["doji"] = ((df["body_size"] / df["range_size"].replace(0, 1)) < 0.1).astype(int)
    df["hammer"] = ((df["lower_shadow"] > 2 * df["body_size"]) &
                     (df["upper_shadow"] < df["body_size"]) &
                     (df["close"] > df["open"])).astype(int)
    df["shooting_star"] = ((df["upper_shadow"] > 2 * df["body_size"]) &
                            (df["lower_shadow"] < df["body_size"]) &
                            (df["close"] < df["open"])).astype(int)
    return df


def build_feature_matrix(df: pd.DataFrame) -> pd.DataFrame:
    df = add_technical_indicators(df)
    df = add_candlestick_features(df)

    feature_columns = [
        "open", "high", "low", "close", "volume",
        "sma_10", "ema_20", "rsi_14", "macd", "macd_signal", "atr_14",
        "bb_upper", "bb_lower", "bb_pct", "stoch_k", "stoch_d", "obv", "adx_14",
        "body_size", "range_size", "body_ratio", "upper_shadow", "lower_shadow",
        "bullish_engulfing", "bearish_engulfing", "doji", "hammer", "shooting_star"
    ]

    df = df[feature_columns + ["direction"]].dropna()
    return df
