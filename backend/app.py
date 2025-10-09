from flask import Flask, request, jsonify
from flask_cors import CORS
from model import StockPredictor
import traceback
import numpy as np

app = Flask(__name__)
CORS(app)

def convert_numpy(obj):
    
    if isinstance(obj, dict):
        return {k: convert_numpy(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy(i) for i in obj]
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    return obj

@app.route("/predict", methods=["GET"])
def predict():
    ticker = request.args.get("ticker", "").strip().upper()
    days = request.args.get("days", 5)

    try:
        days = int(days)
    except ValueError:
        return jsonify({"error": "Days parameter must be an integer"}), 400

    if not ticker:
        return jsonify({"error": "Ticker symbol is required"}), 400

    try:
        print("Creating StockPredictor for:", ticker)
        predictor = StockPredictor(ticker=ticker, history_period="1y")

        print("Fetching analysis report...")
        report = predictor.analysis_report(days=days)
        print("Report fetched successfully")

       
        report = convert_numpy(report)

        return jsonify(report), 200

    except Exception as e:
        tb = traceback.format_exc()
        print(tb)  
        return jsonify({
            "error": "Internal server error",
            "details": str(e),
            "traceback": tb
        }), 500

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
