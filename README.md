# Brent Oil Change-Point Analysis & Interactive Dashboard

## Overview

This repository contains a complete Bayesian change-point analysis workflow and interactive web dashboard for Brent oil price time series data. The project features:
- A PyMC Bayesian single-switchpoint model to detect structural breaks.
- A Flask REST API backend to serve data and analysis results.
- A responsive React + Tailwind CSS frontend dashboard for visualization.

---

## Installation & Setup

### 1. Python Environment (Backend)

Install the Python dependencies inside a virtual environment:

```bash
# Create and activate virtual environment
python -m venv .venv
source .venv/Scripts/activate   # On Windows: source .venv/Scripts/activate

# Install dependencies
pip install -r requirements.txt
```

#### Run the Sampler (One-Time Step)
Ensure the inference results are generated before running the dashboard. Open the notebook `notebooks/change_point_model.ipynb` and run all cells, which saves the `idata_change_point.nc` file inside `notebooks/`.

#### Run the Flask Backend
```bash
# Set environment variables
export FLASK_APP=dashboard.app
export FLASK_ENV=development

# Start Flask
flask run
```
The backend API runs on `http://127.0.0.1:5000/`.

---

### 2. Node.js Environment (Frontend React Dashboard)

Navigate to the `frontend/` directory, install packages, and start the Vite dev server:

```bash
cd frontend

# If script execution is disabled on Windows Git Bash:
cmd.exe /c "npm install"
# Otherwise:
npm install

# Start Vite React Dashboard
npm run dev
```
The React frontend dashboard runs on `http://localhost:5173/`.

---

## API Endpoints

- **Health Check:** `GET /ping`
- **Prices:** `GET /api/prices?start=YYYY-MM-DD&end=YYYY-MM-DD`
- **Bayesian Summary:** `GET /api/changepoint/summary`
- **Geopolitical Events:** `GET /api/events?start=YYYY-MM-DD&end=YYYY-MM-DD&category=...`

---

## Project Structure

- `src/` — Core Python analytical models and data loaders
- `dashboard/` — Flask REST API backend code and endpoints
- `frontend/` — React frontend application styled with Tailwind CSS
- `data/` — Raw datasets (`BrentOilPrices.csv` & `events.csv`)
- `tests/` — Pytest suite for verification
- `notebooks/` — Exploratory notebooks for PyMC modelling

---

## Testing the Python Code

Run the pytest suite:

```bash
pytest
```

## Notes

- The model currently assumes a single change-point regime shift.
- A minimum number of observations is required for model fitting.
- `node_modules/` is excluded from git — run `npm install` inside `frontend/` after cloning.
