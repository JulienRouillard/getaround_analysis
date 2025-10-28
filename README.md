# 🚗 GetAround Analysis & Pricing Prediction

A comprehensive data science project for **GetAround**, combining data analysis, machine learning, and deployment to optimize rental pricing and analyze the impact of checkout delays.

## 🎯 Project Overview

GetAround is a car-sharing platform with over 5 million users and 20,000 available cars worldwide. This project tackles two critical business challenges:

### 1. **Delay Analysis Dashboard** 📊
Analyzes the impact of late checkout returns on subsequent rentals and helps determine the optimal minimum delay between two consecutive rentals to reduce customer friction.

**Key Questions Answered:**
- How often are drivers late for checkout?
- How many rentals would be affected by implementing a minimum delay feature?
- What's the optimal threshold to balance customer satisfaction and revenue?
- Should the feature be applied to all cars or only specific check-in types?

### 2. **Pricing Optimization API** 💰
Machine learning model to predict optimal rental prices based on car characteristics and features, helping car owners maximize their revenue.

---

## 🏗️ Architecture

The project consists of **three deployed components**:

```
┌─────────────────────────────────────────────────────────────┐
│                    GetAround Project                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Streamlit Dashboard     MLflow Server       API            │
│  ├─ Data Analysis        ├─ Run Registry     ├─ FastAPI     │
│  ├─ Interactive Viz      ├─ AWS S3 Storage      ├─ /predict │
│  └─ Recommendations      └─ PostgreSQL DB       └─ /docs    │
│                                                             │
│   HuggingFace Space         HuggingFace + AWS + Neon        │
│                                HuggingFace Space            │
└─────────────────────────────────────────────────────────────┘
```

### Component Details

| Component | Technology | Purpose | Hosting |
|-----------|-----------|---------|---------|
| **Dashboard** | Streamlit | Interactive data exploration and business insights | HuggingFace Spaces |
| **MLflow Server** | MLflow + Docker | Model tracking, versioning, and registry | HuggingFace Spaces (Dockerized) |
| **Prediction API** | FastAPI + Docker | RESTful API for price predictions | HuggingFace Spaces (Dockerized) |

---

## 🌐 Live Applications

All applications are deployed and accessible online:

| Application | URL | Description |
|------------|-----|-------------|
| 📊 **Dashboard** | [https://julienrouillard-getaround-analysis.hf.space/](https://julienrouillard-getaround-analysis.hf.space/) | Interactive Streamlit dashboard with delay analysis |
| 🔬 **MLflow Server** | [https://julienrouillard-getaround-prediction.hf.space/](https://julienrouillard-getaround-prediction.hf.space/) | Model registry and experiment tracking |
| 🚀 **API Documentation** | [https://julienrouillard-getaround-api.hf.space/docs](https://julienrouillard-getaround-api.hf.space/docs) | FastAPI Swagger documentation |

---

## ✨ Features

### Dashboard Features
- **Interactive threshold simulation**: Test different minimum delay values (30min to 12h)
- **Multi-scope analysis**: Compare impacts across all check-ins, mobile, and connect types
- **KPI tracking**: Real-time metrics on affected rentals, solved cases, and efficiency ratios
- **Business recommendations**: Data-driven insights for optimal threshold selection
- **Visual analytics**: Plotly charts for delays distribution, impact analysis, and cumulative trends

### API Features
- **Price prediction endpoint** (`/predict`): Returns optimal rental price based on car features
- **Batch predictions**: Support for multiple cars in a single request
- **Comprehensive documentation**: Auto-generated Swagger UI with detailed input/output specs
- **Model versioning**: Connected to MLflow for reproducible predictions

### MLflow Features
- **Experiment tracking**: Complete history of model training runs
- **Model registry**: Versioned models with performance metrics
- **Artifact storage**: AWS S3 integration for model artifacts
- **Metadata database**: PostgreSQL backend for run information

---

## 🛠️ Tech Stack

### Data Analysis & Visualization
- **Python 3.x**: Core programming language
- **Pandas**: Data manipulation and analysis
- **Plotly**: Interactive visualizations
- **Streamlit**: Dashboard framework

### Machine Learning
- **Scikit-learn**: ML pipeline and algorithms
  - RandomForestRegressor (production model)
  - Ridge Regression (experimental)
  - Linear Regression (baseline)
- **MLflow**: Experiment tracking and model registry

### API & Deployment
- **FastAPI**: RESTful API framework
- **Uvicorn**: ASGI server
- **Docker**: Containerization
- **Pydantic**: Data validation

### Cloud & Storage
- **HuggingFace Spaces**: Application hosting
- **AWS S3**: Model artifact storage
- **Neon PostgreSQL**: MLflow backend database

---

## 📁 Project Structure

```
.
├── analysis/                          # Dashboard & Data Analysis
│   ├── analysis.ipynb                 # Exploratory data analysis notebook
│   ├── get_around_delay_analysis.xlsx # Raw delay data
│   ├── requirements.txt               # Python dependencies
│   ├── data_extracted/                # Processed datasets
│   │   ├── solved_and_affected.csv    # Threshold simulation results
│   │   └── stats.csv                  # Summary statistics
│   └── get_around_space/              # Streamlit deployment
│       ├── app.py                     # Dashboard application
│       ├── requirements.txt           # Streamlit dependencies
│       ├── get_around_delay_analysis.xlsx
│       └── data_extracted/
│           ├── solved_and_affected.csv
│           └── stats.csv
│
└── prediction/                        # ML Pipeline
    ├── training/                      # Model training
    │   ├── ml_prediction.ipynb        # ML experimentation notebook
    │   ├── train.py                   # Training script with MLflow
    │   ├── get_around_pricing_project.csv  # Training dataset
    │   └── requirements.txt           # Training dependencies
    │
    ├── mlflow_server/                 # MLflow deployment
    │   ├── Dockerfile                 # MLflow container
    │   ├── requirements.txt           # MLflow dependencies
    │   └── README.md                  # MLflow setup guide
    │
    └── api_getaround/                 # API deployment
        ├── app.py                     # FastAPI application
        ├── Dockerfile                 # API container
        ├── requirements-api.txt       # API dependencies
        └── README.md                  # API setup guide
```

---

## 📊 Model Performance

### Selected Model: Random Forest Regressor

The production model is a **Random Forest Regressor** with optimized hyperparameters:

```python
RandomForestRegressor(
    n_estimators=200,
    max_depth=12,
    min_samples_split=9,
    min_samples_leaf=1
)
```

### Performance Metrics

| Metric | Train Set | Test Set |
|--------|-----------|----------|
| **R² Score** | 0.889 | 0.733 |
| **MSE** | 127.60 | 281.29 |

**Interpretation:**
- The model explains **73.3%** of the variance in rental prices on unseen data
- Moderate overfitting gap (train R² - test R²) of ~0.16, indicating good generalization
- MSE on test set represents acceptable prediction error for pricing optimization

### Model Features (13 inputs)

| Feature | Type | Description |
|---------|------|-------------|
| `model_key` | categorical | Car brand (Citroën, Peugeot, BMW, etc.) |
| `mileage` | numerical | Odometer reading (km) |
| `engine_power` | numerical | Horsepower |
| `fuel` | categorical | Fuel type (diesel, petrol, hybrid, electric) |
| `paint_color` | categorical | Car color |
| `car_type` | categorical | Vehicle category (sedan, SUV, hatchback, etc.) |
| `private_parking_available` | boolean | Private parking spot available |
| `has_gps` | boolean | GPS navigation system |
| `has_air_conditioning` | boolean | Air conditioning |
| `automatic_car` | boolean | Automatic transmission |
| `has_getaround_connect` | boolean | GetAround Connect service |
| `has_speed_regulator` | boolean | Cruise control |
| `winter_tires` | boolean | Winter tires equipped |

---

## Clone the Repository

```bash
# Clone the repository
git clone https://github.com/JulienRouillard/getaround-analysis.git

# Navigate to the project directory
cd getaround-analysis
```

## Installation

The project has different dependencies for each component. Install them according to what you want to run:

### 1. For Data Analysis

```bash
cd analysis/get_around_space/
pip install -r requirements.txt
```

### 2. For Model Training

```bash
cd prediction/training/
pip install -r requirements.txt
```

## 🚀 Deployment

All components are deployed on **HuggingFace Spaces**. Below are the deployment instructions for each component.

### Prerequisites

- HuggingFace account
- AWS account (for MLflow S3 storage)
- Neon PostgreSQL database (for MLflow backend)

---

### 1️⃣ Deploy the Streamlit Dashboard

**Deployment Type:** Direct file push (no Docker)

**Steps:**

1. **Create a new Space on HuggingFace:**
   - Go to [huggingface.co/spaces](https://huggingface.co/spaces)
   - Click "Create new Space"
   - Select **Streamlit** as the SDK
   - Choose a Space name (e.g., `getaround-analysis`)

2. **Push your code:**
   ```bash
   cd analysis/get_around_space/
   
   # Initialize git if not already done
   git init
   
   # Add HuggingFace remote
   git remote add hf https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME
   
   # Add all files
   git add .
   git commit -m "Initial deployment"
   
   # Push to HuggingFace
   git push hf main
   ```

3. **Files to include:**
   - `app.py`
   - `requirements.txt`
   - `get_around_delay_analysis.xlsx`
   - `data_extracted/` folder with CSV files

The dashboard will automatically deploy and be accessible at:
`https://YOUR_USERNAME-YOUR_SPACE_NAME.hf.space/`

---

### 2️⃣ Deploy the MLflow Server

**Deployment Type:** Docker container

**Steps:**

1. **Set up AWS S3 bucket:**
   ```bash
   # Create an S3 bucket for storing model artifacts
   # Example bucket structure: mlflow/getaround_prediction
   ```

2. **Set up Neon PostgreSQL database:**
   - Create a free PostgreSQL database on [Neon](https://neon.tech/)
   - Copy the connection string (format: `postgresql://user:password@host/database`)

3. **Create a new Space on HuggingFace:**
   - Go to [huggingface.co/spaces](https://huggingface.co/spaces)
   - Click "Create new Space"
   - Select **Docker** as the SDK
   - Choose a Space name (e.g., `getaround-prediction`)

4. **Configure environment variables in Space Settings:**
   
   Navigate to: `Settings > Variables and secrets`
   
   Add the following **Secret variables**:
   
   | Variable Name | Description | Example Value |
   |---------------|-------------|---------------|
   | `AWS_ACCESS_KEY_ID` | AWS access key | `AK...` |
   | `AWS_SECRET_ACCESS_KEY` | AWS secret key | `wJalrX...` |
   | `ARTIFACT_STORE_URI` | S3 bucket URI | `s3://mlflow/...` |
   | `BACKEND_STORE_URI` | PostgreSQL connection string | `postgresql://user:pass@host/db` |

5. **Push your Docker configuration:**
   ```bash
   cd prediction/mlflow_server/
   
   # Initialize git
   git init
   
   # Add HuggingFace remote
   git remote add hf https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME
   
   # Add files
   git add Dockerfile requirements.txt
   git commit -m "Deploy MLflow server"
   
   # Push to HuggingFace
   git push hf main
   ```

6. **Files to include:**
   - `Dockerfile`
   - `requirements.txt`

The MLflow server will deploy and be accessible at:
`https://YOUR_USERNAME-YOUR_SPACE_NAME.hf.space/`

**Important Notes:**
- The server runs on port `7860` (HuggingFace default)
- Backend database stores run metadata
- S3 stores model artifacts and files
- The `--allowed-hosts '*'` flag enables access from the API

---

### 3️⃣ Train and Register a Model

Before deploying the API, you need to train a model and register it on MLflow.

**Steps:**

1. **Update `train.py`:**
   
   Open `prediction/training/train.py` and update this line (38):
   ```python
   os.environ["MLFLOW_S3_ENDPOINT_URL"] = "https://s3.AWS_REGION.amazonaws.com"
   ```
   And this line (41):
   ```python
   MLFLOW_TRACKING_URI = "https://YOUR8USERNAME-YOUR_SPACE_NAME.hf.space"
   ```

2. **Set up environment variables locally:**
   
   Create a `.env` file in `prediction/training/`:
   ```bash
   AWS_ACCESS_KEY_ID=your_access_key
   AWS_SECRET_ACCESS_KEY=your_secret_key
   ARTIFACT_STORE_URI=s3://mlflow-first-db-hf/getaround_prediction
   BACKEND_STORE_URI=postgresql://user:password@host/database
   ```

3. **Install dependencies:**
   ```bash
   cd prediction/training/
   pip install -r requirements.txt
   ```

4. **Run the training script:**
   ```bash
   # Load environment variables
   source .env  # or use: export $(cat .env | xargs)
   
   # Run training
   python train.py
   ```

5. **What happens during training:**
   - Connects to your MLflow server on HuggingFace
   - Loads the dataset `get_around_pricing_project.csv`
   - Preprocesses features (encoding, scaling)
   - Trains a Random Forest Regressor
   - Logs parameters, metrics, and the model to MLflow
   - Stores artifacts on S3

6. **Get the Run ID:**
   - Go to your MLflow server: `https://YOUR_USERNAME-YOUR_SPACE_NAME.hf.space/`
   - Navigate to the experiment `getaround`
   - Find your run and copy the **Run ID** (e.g., `85534ec7...`)
   - You'll need this Run ID for the API deployment

---

### 4️⃣ Deploy the Prediction API

**Deployment Type:** Docker container

**Steps:**

1. **Update the Run ID in `app.py`:**
   
   Open `prediction/api_getaround/app.py` and update these lines:
   ```python
   MLFLOW_TRACKING_URI = "https://YOUR_USERNAME-YOUR_MLFLOW_SPACE.hf.space"
   RUN_ID = "YOUR_RUN_ID_FROM_MLFLOW"  # Replace with your actual Run ID
   ```

2. **Create a new Space on HuggingFace:**
   - Go to [huggingface.co/spaces](https://huggingface.co/spaces)
   - Click "Create new Space"
   - Select **Docker** as the SDK
   - Choose a Space name (e.g., `getaround-api`)

3. **Push your Docker configuration:**
   ```bash
   cd prediction/api_getaround/
   
   # Initialize git
   git init
   
   # Add HuggingFace remote
   git remote add hf https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME
   
   # Add files
   git add Dockerfile app.py requirements-api.txt
   git commit -m "Deploy prediction API"
   
   # Push to HuggingFace
   git push hf main
   ```

4. **Files to include:**
   - `Dockerfile`
   - `app.py` (with updated Run ID)
   - `requirements-api.txt`

5. **No environment variables needed** ✅
   
   The API connects to MLflow using the hardcoded tracking URI and Run ID.

The API will deploy and be accessible at:
`https://YOUR_USERNAME-YOUR_SPACE_NAME.hf.space/docs`

---

## 🧪 Testing the API

### Using cURL

```bash
curl -X POST "https://julienrouillard-getaround-api.hf.space/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "input": [
      ["Citroën", 50000, 150, "diesel", "black", "sedan", true, true, true, false, true, false, true]
    ]
  }'
```

### Using Python

```python
import requests

url = "https://julienrouillard-getaround-api.hf.space/predict"

payload = {
    "input": [
        ["Citroën", 50000, 150, "diesel", "black", "sedan", True, True, True, False, True, False, True],
        ["Peugeot", 30000, 120, "petrol", "white", "hatchback", False, True, False, True, False, True, False]
    ]
}

response = requests.post(url, json=payload)
print(response.json())
# Output: {"predictions": [145.23, 89.45]}
```

### Interactive Testing

Visit the Swagger UI at: [https://julienrouillard-getaround-api.hf.space/docs](https://julienrouillard-getaround-api.hf.space/docs)

- Click on `POST /predict`
- Click "Try it out"
- (Modify the example JSON)
- Click "Execute"
- View the response

---

## 📊 Data Sources

### 1. Delay Analysis Data
- **File:** `get_around_delay_analysis.xlsx`
- **Records:** 21,310 rentals
- **Features:**
  - Rental ID
  - Car ID
  - State
  - Check-in type (mobile, connect, paper)
  - Delay at checkout (minutes)
  - Time delta with previous rental
  - Previous ended rental ID

### 2. Pricing Data
- **File:** `get_around_pricing_project.csv`
- **Records:** 4,843 cars
- **Target:** `rental_price_per_day`
- **Features:** 13 car characteristics (see Model Features section)

---

## 📈 Key Insights from Analysis

### Delay Impact
- **44.1%** of rentals have checkout delays
- **1%** of rentals are negatively impacted by previous delays
- **25%** of rentals following a delayed rental are actually affected

### Optimal Threshold Recommendations

| Check-in Type | Recommended Threshold | Efficiency Ratio | Interpretation |
|---------------|----------------------|------------------|----------------|
| 📱 **Mobile** | 30-60 minutes | 0.304 | For every 10 affected rentals, 3 problematic cases are solved |
| 🔗 **Connect** | ⚠️ Not recommended | 0.20 | Too low efficiency - only 2 cases solved per 10 affected |

### Business Decision Framework

The optimal threshold depends on the economic trade-off:

```
Break-even point = Cost of customer dissatisfaction / Cost of lost rental

For Mobile (ratio 0.304):
- If dissatisfaction cost > 3.3x rental cost → ✅ Implement the feature
- If dissatisfaction cost < 3.3x rental cost → ❌ Don't implement
```

## 📞 Contact & Links

**Author:** Julien Rouillard

**Email:** julien.rouillard@yahoo.fr

- 📊 **Dashboard:** [https://julienrouillard-getaround-analysis.hf.space/](https://julienrouillard-getaround-analysis.hf.space/)
- 🔬 **MLflow:** [https://julienrouillard-getaround-prediction.hf.space/](https://julienrouillard-getaround-prediction.hf.space/)
- 🚀 **API:** [https://julienrouillard-getaround-api.hf.space/docs](https://julienrouillard-getaround-api.hf.space/docs)