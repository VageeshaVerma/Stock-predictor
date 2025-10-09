import React from "react";
import { useLocation, useNavigate } from "react-router-dom";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import "./App.css";

function Results() {
  const location = useLocation();
  const navigate = useNavigate();
  const { data } = location.state || {};

  if (!data) {
    return (
      <div className="App">
        <p>No data found. Go back and try again.</p>
        <button onClick={() => navigate("/")}>🔙 Go Back</button>
      </div>
    );
  }

  const { predictions, moving_averages, rsi, trend, actual_vs_predicted, ticker, last_trading_date } = data;

  const futureChartData = predictions.map((p) => ({
    date: p.date,
    predicted: p.predicted_close,
  }));

  const actualPredChartData = actual_vs_predicted.dates.map((date, idx) => ({
    date,
    actual: actual_vs_predicted.actual[idx],
    predicted: actual_vs_predicted.predicted[idx],
  }));

  return (
    <div className="App">
      <h1>📊 Stock Predictions for {ticker}</h1>

      <div className="analysis-box">
        <h2>📈 Indicators</h2>
        <p><strong>MA50:</strong> {moving_averages?.ma50}</p>
        <p><strong>MA200:</strong> {moving_averages?.ma200}</p>
        <p><strong>RSI:</strong> {rsi}</p>
        <p><strong>Trend:</strong> {trend}</p>
      </div>
      
      <h2>📉 Future Predictions</h2>
      <p><strong>Last Trading Day:</strong> {last_trading_date}</p>
      <table className="predictions-table">
        <thead>
          <tr>
            <th>Date</th>
            <th>Predicted Close ($)</th>
          </tr>
        </thead>
        <tbody>
          {predictions.map((p, idx) => (
            <tr key={idx}>
              <td>{p.date}</td>
              <td>{p.predicted_close.toFixed(2)}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <h2>📊 Predicted Future Trend</h2>
      <ResponsiveContainer width="90%" height={300}>
        <LineChart data={futureChartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="predicted" stroke="#0d9488" name="Predicted" />
        </LineChart>
      </ResponsiveContainer>

      <h2>📈 Actual vs Predicted (Past)</h2>
      <ResponsiveContainer width="90%" height={300}>
        <LineChart data={actualPredChartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="actual" stroke="#3b82f6" name="Actual" />
          <Line type="monotone" dataKey="predicted" stroke="#f97316" name="Predicted" />
        </LineChart>
      </ResponsiveContainer>

      <button onClick={() => navigate("/")} className="back-btn">
        🔙 Predict Again
      </button>
    </div>
  );
}

export default Results;
