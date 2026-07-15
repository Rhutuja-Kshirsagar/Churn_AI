import os
import pickle
import pandas as pd
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
CORS(app)

with open(os.path.join(BASE_DIR, "model", "logistic_regression_model.pkl"), "rb") as f:
    model = pickle.load(f)

FEATURE_ORDER = [
    "Gender", "Age", "Married", "Number of Dependents", "City",
    "Number of Referrals", "Tenure in Months", "Offer", "Phone Service",
    "Avg Monthly Long Distance Charges", "Multiple Lines", "Internet Service",
    "Internet Type", "Avg Monthly GB Download", "Contract", "Paperless Billing",
    "Payment Method", "Monthly Charge", "Total Charges", "Total Refunds",
    "Total Extra Data Charges"
]

CITIES = ['Anaheim', 'Bakersfield', 'Berkeley', 'Beverly Hills', 'Burbank', 'Chico',
    'Chula Vista', 'Compton', 'Concord', 'Corona', 'Covina', 'Downey', 'El Cajon',
    'Escondido', 'Fallbrook', 'Fontana', 'Fremont', 'Fresno', 'Fullerton',
    'Garden Grove', 'Gardena', 'Glendale', 'Hayward', 'Hemet', 'Huntington Beach',
    'Inglewood', 'Irvine', 'Lakewood', 'Lancaster', 'Long Beach', 'Los Angeles',
    'Los Gatos', 'Modesto', 'Moreno Valley', 'Mountain View', 'Newport Beach',
    'North Hollywood', 'Novato', 'Oakland', 'Oceanside', 'Ontario', 'Orange',
    'Other (6-10)', 'Other (<=4)', 'Other (<=5)', 'Oxnard', 'Palmdale',
    'Palo Alto', 'Pasadena', 'Pomona', 'Rancho Cucamonga', 'Redding',
    'Redwood City', 'Richmond', 'Riverside', 'Roseville', 'Sacramento',
    'Salinas', 'San Bernardino', 'San Diego', 'San Francisco', 'San Jose',
    'San Leandro', 'San Mateo', 'Santa Ana', 'Santa Barbara', 'Santa Clara',
    'Santa Cruz', 'Santa Maria', 'Santa Monica', 'Santa Rosa', 'Stockton',
    'Sun City', 'Sunnyvale', 'Temecula', 'Torrance', 'Vallejo', 'Van Nuys',
    'Ventura', 'Visalia', 'Walnut Creek', 'West Covina', 'Whittier']


@app.route("/")
def index():
    return render_template("index.html", cities=CITIES, now=datetime.now().strftime("%b %d, %Y"))


@app.route("/predict", methods=["POST"])
def predict():
    try:
        payload = request.get_json()

        row = {
            "Gender": payload["gender"],
            "Age": float(payload["age"]),
            "Married": payload["married"],
            "Number of Dependents": float(payload["dependents"]),
            "City": payload["city"],
            "Number of Referrals": float(payload["referrals"]),
            "Tenure in Months": float(payload["tenure"]),
            "Offer": payload["offer"],
            "Phone Service": payload["phone_service"],
            "Avg Monthly Long Distance Charges": float(payload["long_distance"]),
            "Multiple Lines": payload["multiple_lines"],
            "Internet Service": payload["internet_service"],
            "Internet Type": payload["internet_type"],
            "Avg Monthly GB Download": float(payload["gb_download"]),
            "Contract": payload["contract"],
            "Paperless Billing": payload["paperless_billing"],
            "Payment Method": payload["payment_method"],
            "Monthly Charge": float(payload["monthly_charge"]),
            "Total Charges": float(payload["total_charges"]),
            "Total Refunds": float(payload["total_refunds"]),
            "Total Extra Data Charges": float(payload["extra_data_charges"]),
        }

        df = pd.DataFrame([row], columns=FEATURE_ORDER)

        proba = model.predict_proba(df)[0]
        churn_probability = float(proba[1])
        prediction = int(model.predict(df)[0])

        if churn_probability >= 0.66:
            risk_level = "High"
        elif churn_probability >= 0.33:
            risk_level = "Moderate"
        else:
            risk_level = "Low"

        # Top contributing factors from the linear model (approximate, for display)
        drivers = []
        if float(payload["tenure"]) < 12:
            drivers.append("Short tenure (<12 months)")
        if payload["contract"] == "Month-to-Month":
            drivers.append("Month-to-month contract")
        if float(payload["monthly_charge"]) > 80:
            drivers.append("High monthly charge")
        if payload["internet_type"] == "Fiber Optic":
            drivers.append("Fiber optic service")
        if payload["paperless_billing"] == "Yes" and risk_level != "Low":
            drivers.append("Paperless billing")
        if not drivers:
            drivers.append("No strong single driver — profile is balanced")

        return jsonify({
            "success": True,
            "prediction": prediction,
            "churn_probability": round(churn_probability * 100, 1),
            "retain_probability": round((1 - churn_probability) * 100, 1),
            "risk_level": risk_level,
            "drivers": drivers[:3]
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)
