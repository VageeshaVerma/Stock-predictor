import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import "./App.css";
import bgImage from './image.jpg'; 
function Home() {
  const [ticker, setTicker] = useState("");
  const [days, setDays] = useState(5);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handlePredict = async () => {
    if (!ticker) {
      setError("Ticker symbol is required");
      return;
    }
    setLoading(true);
    setError("");

    try {
      const response = await axios.get("http://127.0.0.1:5000/predict", {
        params: { ticker, days },
      });

      navigate("/results", { state: { data: response.data } });
    } catch (err) {
      setError(err.response?.data?.error || "Something went wrong");
    }

    setLoading(false);
  };

  return (
    <div className="App home-container"  style={{
          backgroundImage: `url(${bgImage})`,
          position: 'fixed',
          top: 0,
          left: 0,
          width: '100%',
          height: '100%',
          zIndex: -1, 
          backgroundSize: 'cover',
          backgroundPosition: 'center',
          filter: 'brightness(0.6)', 
        }}>
      <h1>📈 Stock Price Predictor</h1>
      <p className="intro-text">
        Enter a stock ticker symbol and see the predicted stock prices for the upcoming days.
        Analyze trends, moving averages, and indicators to make informed decisions.
    </p>
      <div className="input-box">
        <input
          type="text"
          placeholder="Enter ticker (e.g., AAPL)"
          value={ticker}
          onChange={(e) => setTicker(e.target.value.toUpperCase())}
        />
        <input
          type="number"
          min="1"
          placeholder="Days to predict"
          value={days}
          onChange={(e) => setDays(Number(e.target.value))}
        />
      </div>
      <button className="predict-btn" onClick={handlePredict} disabled={loading}>
        {loading ? "Predicting..." : "Predict"}
      </button>
      {error && <p className="error-text">{error}</p>}
      <div className="footer-note">
        <p>Data provided by Yahoo Finance via yfinance API</p>
      </div>
    </div>
  );
}

export default Home;
