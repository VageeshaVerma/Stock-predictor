
import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import MinMaxScaler
from datetime import timedelta

def compute_rsi(series: pd.Series, window: int = 14) -> pd.Series:
    
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window=window, min_periods=window).mean()
    avg_loss = loss.rolling(window=window, min_periods=window).mean()
    rs = avg_gain / (avg_loss + 1e-9)
    rsi = 100 - (100 / (1 + rs))
    return rsi

class StockPredictor:
    def __init__(self, ticker: str, history_period: str = "1y"):
        self.ticker = ticker.upper()
        self.history_period = history_period
        self.model = LinearRegression()
        self.scaler = MinMaxScaler()
        self.feature_cols = ["Day", "SMA20", "EMA12", "RSI14", "Returns"]
        self.df = None
        self.trained = False

    def fetch_data(self):
        
        df = yf.download(self.ticker, period=self.history_period, auto_adjust=False, progress=False)
        if df is None or df.empty:
            raise ValueError(f"No data found for ticker {self.ticker}")

        df = df.reset_index()
        if isinstance(df.columns, pd.MultiIndex):
          df.columns = [c[0] if c[0] else c[1] for c in df.columns]
        print("Columns downloaded:", df.columns.tolist())
        # Ensure Close exists
        if "Close" not in df.columns and "Adj Close" in df.columns:
          df["Close"] = df["Adj Close"]
        elif "Close" not in df.columns:
          raise ValueError("No 'Close' or 'Adj Close' column found in data")

        df["Close"] = pd.to_numeric(df["Close"], errors="coerce")
        df = df.dropna(subset=["Close"]).reset_index(drop=True)

        # Compute technical indicators
        df["SMA20"] = df["Close"].rolling(20, min_periods=1).mean()
        df["EMA12"] = df["Close"].ewm(span=12, adjust=False).mean()
        df["Returns"] = df["Close"].pct_change().fillna(0)
        df["RSI14"] = compute_rsi(df["Close"], 14).fillna(50)
        df["Day"] = np.arange(len(df))

        self.df = df
        return df

    def prepare_training_data(self):
        if self.df is None:
            self.fetch_data()
        df = self.df.copy()
        df["Target"] = df["Close"].shift(-1)
        df = df.dropna().reset_index(drop=True)
        X = df[self.feature_cols].values
        y = df["Target"].values
        X_scaled = self.scaler.fit_transform(X)
        return X_scaled, y, df

    def train(self):
        if self.trained:
            return
        X, y, _ = self.prepare_training_data()
        self.model.fit(X, y)
        self.trained = True

    def _build_feature_vector(self, day_index, recent_closes):
        series = pd.Series(recent_closes, dtype=float).dropna()
        sma20 = float(series.tail(20).mean())
        ema12 = float(series.ewm(span=12, adjust=False).mean().iloc[-1])
        returns = float((series.iloc[-1] - series.iloc[-2]) / (series.iloc[-2] + 1e-9)) if len(series) > 1 else 0.0
        rsi = float(compute_rsi(series, 14).iloc[-1])
        return [float(day_index), sma20, ema12, rsi, returns]

    def predict_next_days(self, days=5):
        if not self.trained:
            self.fetch_data()
            self.train()

        df = self.df.copy()
        last_date = pd.to_datetime(df["Date"].iloc[-1])
        last_day = int(df["Day"].iloc[-1])
        closes = df["Close"].astype(float).tolist()

        preds = []
        for i in range(1, days + 1):
            next_day_index = last_day + i
            features = self._build_feature_vector(next_day_index, closes)
            X_scaled = self.scaler.transform([features])
            pred = float(self.model.predict(X_scaled).flatten()[0])
            closes.append(pred)
            preds.append({
                "date": (last_date + timedelta(days=i)).strftime("%Y-%m-%d"),
                "predicted_close": round(pred, 2)
            })

        return preds

    def analysis_report(self, days=5):
        self.fetch_data()
        self.train()
        predictions = self.predict_next_days(days=days)

        df = self.df.copy()
        last_date = df["Date"].iloc[-1]
        ma50 = round(df["Close"].rolling(50).mean().iloc[-1], 2)
        ma200 = round(df["Close"].rolling(200).mean().iloc[-1], 2)
        rsi = round(df["RSI14"].iloc[-1], 2)

        recent = df["Close"].tail(20).values
        x = np.arange(len(recent)).reshape(-1, 1)
        slope = LinearRegression().fit(x, recent).coef_[0]
        trend = "Bullish" if slope > 0 else "Bearish" if slope < 0 else "Flat"

        n = min(days, len(df))
        actual_vs_predicted = {
            "dates": [d.strftime("%Y-%m-%d") for d in df["Date"].tail(n)],
            "actual": [float(a) for a in df["Close"].tail(n)],
            "predicted": [float(p["predicted_close"]) for p in predictions][:n]
        }

        return {
            "ticker": self.ticker,
            "last_trading_date": last_date.strftime("%Y-%m-%d"),
            "predictions": predictions,
            "moving_averages": {"ma50": ma50, "ma200": ma200},
            "rsi": rsi,
            "trend": trend,
            "actual_vs_predicted": actual_vs_predicted
        }
