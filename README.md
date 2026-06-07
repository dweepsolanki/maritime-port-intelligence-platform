# 🚢 Maritime Port Intelligence Platform

An AI-powered maritime intelligence platform that delivers cargo forecasting, port congestion prediction, trade trend analytics, and an integrated Security Operations Center (SOC) for maritime domain awareness.

## Overview

The Maritime Port Intelligence Platform is a full-stack analytics solution designed for government agencies, maritime authorities, logistics operators, and enterprise stakeholders operating within the Indian Ocean region.

The platform combines operational intelligence and cybersecurity monitoring into a single command center, enabling users to:

- Forecast cargo volumes
- Predict port congestion risks
- Analyze import/export trade trends
- Generate operational recommendations
- Monitor cyber threats through an integrated SOC
- Maintain DPDP-aligned audit visibility
- Simulate secure inter-agency collaboration

---

## Key Features

### Cargo Forecasting
- 7-day cargo volume forecasting
- Confidence scoring
- Trend analysis (Bullish / Bearish / Neutral)
- Upper and lower forecast bounds

### Port Congestion Intelligence
- Congestion risk scoring
- Rolling z-score anomaly detection
- Port-wise risk breakdown
- 24-hour congestion outlook

### Trade Analytics
- Import/export trend analysis
- EMA smoothing
- Momentum scoring
- Trade projections

### AI Recommendation Engine
- Priority-based advisories
- Critical / High / Medium / Low recommendations
- Operational decision support

### Security Operations Center (SOC)
- MITRE ATT&CK mapped threat alerts
- Threat severity classification
- Security posture dashboard
- Compliance indicators

### Data Governance
- DPDP Act 2023 compliance indicators
- Four-tier data classification framework
- Tamper-evident audit logging
- Secure collaboration simulation

---

## Architecture

text User Browser      │      ▼ ┌───────────────────────────────┐ │ Streamlit Dashboard           │ │ Port 8501                     │ └──────────────┬────────────────┘                │                ▼ ┌───────────────────────────────┐ │ FastAPI Backend               │ │ Port 8000                     │ └──────┬───────────────┬────────┘        │               │        ▼               ▼  Forecast Engines   Security Engine        │               │        ▼               ▼  NumPy/Pandas      Audit Logs 

---

## Technology Stack

### Frontend
- Streamlit
- Plotly

### Backend
- FastAPI
- Uvicorn
- Pydantic

### Data & Analytics
- Pandas
- NumPy

### Security
- MITRE ATT&CK Mapping
- DPDP Compliance Framework
- Audit Logging
- Data Classification

---

## Project Structure

text maritime-poc/ ├── backend/ │   └── app/ │       ├── routes/ │       ├── services/ │       └── main.py ├── frontend/ │   └── app.py ├── data/ │   └── sample_cargo_data.csv ├── uploads/ ├── README.md ├── LICENSE └── requirements.txt 

---

## API Endpoints

### Health

http GET /health 

### Upload

http POST /upload/ 

### Forecasting

http GET /forecast/cargo GET /forecast/congestion GET /forecast/trade GET /forecast/recommendations 

### Security

http GET /security/audit-logs GET /security/classifications GET /security/threat-alerts GET /security/system-status GET /security/collaboration-status 

---

## Installation

### Clone Repository

bash git clone https://github.com/dweepsolanki/maritime-port-intelligence-platform.git cd maritime-poc 

### Create Virtual Environment

bash python3 -m venv venv311 source venv311/bin/activate 

### Install Dependencies

bash pip install -r requirements.txt 

---

## Run Backend

bash uvicorn backend.app.main:app --reload --port 8000 

Backend:

text http://localhost:8000 

API Docs:

text http://localhost:8000/docs 

---

## Run Frontend

bash streamlit run frontend/app.py 

Dashboard:

text http://localhost:8501 

---

## Security Highlights

- MITRE ATT&CK aligned threat intelligence
- DPDP Act 2023 compliance indicators
- Four-level data classification
- Tamper-evident audit trail
- Secure collaboration framework
- Input validation for uploads
- No hardcoded secrets

---

## Future Enhancements

- Docker deployment
- PostgreSQL integration
- JWT Authentication
- Redis caching
- Kubernetes deployment
- Real AIS vessel tracking integration
- Real-world customs and trade APIs
- Advanced ML forecasting models

---

## Use Cases

- Port Operations Centers
- Maritime Security Agencies
- Government Maritime Departments
- Logistics Operators
- Supply Chain Intelligence Teams
- Trade Monitoring Authorities

---

## License

Released under the MIT License.

---

## Author

Dweep Solanki

Cybersecurity Professional | Maritime Intelligence | AI & Analytics | Security Operations