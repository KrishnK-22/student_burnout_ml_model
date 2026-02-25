from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
import os

app = Flask(__name__)
# Enable CORS for the Vite React frontend
CORS(app, resources={r"/predict": {"origins": "*"}})

# Define the expected feature order to guarantee correct DataFrame construction
EXPECTED_FEATURES = [
    "quiz_avg_3w",
    "delay_avg_3w",
    "attendance_avg_3w",
    "quiz_trend",
    "attendance_trend",
    "quiz_std_3w",
    "study_sessions",
    "deadline_load"
]

# Load model pipeline at startup
MODEL_PATH = os.path.join(os.path.dirname(__file__), "rf_clf.pkl")
SCALER_PATH = os.path.join(os.path.dirname(__file__), "scaler.pkl")
model = None
scaler = None

try:
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    print(f"Successfully loaded model and scaler")
except Exception as e:
    print(f"Warning: Could not load model or scaler. Ensure scripts are run. Error: {e}")

@app.route('/predict', methods=['POST'])
def predict():
    if model is None or scaler is None:
        return jsonify({"error": "Model not loaded on server. Please check backend configuration."}), 500

    try:
        # Parse JSON request
        data = request.get_json()
        if not data:
            return jsonify({"error": "No input data provided"}), 400

        # Validate feature order and existence
        input_data = {}
        for feature in EXPECTED_FEATURES:
            if feature not in data:
                return jsonify({"error": f"Missing required feature: {feature}"}), 400
            input_data[feature] = [data[feature]]

        # Convert input into pandas DataFrame (required for sklearn pipelines to keep column names)
        df = pd.DataFrame(input_data)

        df_scaled = scaler.transform(df)

        # Apply model prediction
        prediction_array = model.predict(df_scaled)
        prediction_proba_array = model.predict_proba(df_scaled)

        # Extract values
        class_prediction = prediction_array[0]
        
        # Determine the probability of the "High Risk" class. 
        # Assuming binary classification where 1 is High Risk, adjust indexing if needed.
        if len(prediction_proba_array[0]) > 1:
            probability = float(prediction_proba_array[0][1])  # Assuming index 1 is burnout/high-risk
        else:
            probability = float(prediction_proba_array[0][0])
            
        # Format the output
        is_high_risk = bool(class_prediction == 1 or probability > 0.5)
        risk_label = "High Risk" if is_high_risk else "Low Risk"
        
        # Personalized AI Advice based on features
        advice = generate_advice(data, is_high_risk)

        return jsonify({
            "prediction": risk_label,
            "probability": round(probability, 4),
            "advice": advice
        }), 200

    except Exception as e:
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500


def generate_advice(features, is_high_risk):
    advice = ""
    if is_high_risk:
        advice = "Based on your academic trends, it's critical you seek support. "
        if features.get('delay_avg_3w', 0) > 2:
            advice += "Your assignment delays are accumulating. Focus on time management. "
        if features.get('attendance_avg_3w', 100) < 80:
            advice += "Consider improving your attendance or reaching out for recorded sessions. "
    else:
        advice = "You are currently at a low risk for academic burnout. Keep it up! "
        if features.get('study_sessions', 0) >= 4:
            advice += "Your consistent study sessions are building a strong foundation."
    return advice.strip()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
