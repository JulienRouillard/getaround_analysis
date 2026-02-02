# GetAround: Production ML System

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![MLflow](https://img.shields.io/badge/MLflow-Tracking-red?logo=mlflow)
![FastAPI](https://img.shields.io/badge/FastAPI-API-green?logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-orange?logo=streamlit)
![Docker](https://img.shields.io/badge/Docker-Containerized-blue?logo=docker)
![Live](https://img.shields.io/badge/Status-Live%20Demo-success)

**3 Production Apps. 2 Business Problems. 1 Complete MLOps Pipeline.**

End-to-end machine learning system deployed on cloud infrastructure, featuring pricing prediction API, delay impact analysis dashboard, and MLflow experiment tracking with S3 artifact storage and PostgreSQL backend.

---

## 🎯 Overview

This project shows full-stack ML deployment skills: from data analysis to production APIs. Three connected services run live on HuggingFace Spaces. They demonstrate API development, containerization, cloud infrastructure, and interactive dashboards.

**Technical highlights:** Docker containers, MLflow model registry with AWS S3 storage, PostgreSQL database, FastAPI endpoints, and Streamlit interface. The system separates concerns: analytics dashboard for business insights, MLflow server for model tracking, and FastAPI for real-time predictions.

---

## 🌐 Live Applications

All three services are deployed and accessible online:

| Application | Technology | Purpose | Live URL |
|-------------|------------|---------|----------|
| 📊 **Analytics Dashboard** | Streamlit | Interactive delay analysis with threshold simulation | [View Dashboard](https://julienrouillard-getaround-analysis.hf.space/) |
| 🔬 **MLflow Server** | MLflow + PostgreSQL + S3 | Model registry, experiment tracking, versioning | [View MLflow](https://julienrouillard-getaround-prediction.hf.space/) |
| 🚀 **Prediction API** | FastAPI | RESTful endpoint for real-time price predictions | [API Docs](https://julienrouillard-getaround-api.hf.space/docs) |

---

## 📊 Challenge 1: Delay Impact Analysis

**Business Question:** Should minimum delays be implemented between consecutive rentals to reduce friction from late checkouts?

The Streamlit dashboard analyzes 21,310 rentals to explore delay patterns and their impact. Key findings show that 44% of rentals have checkout delays, but only 1% of all rentals are negatively affected by previous delays. The analysis compares mobile vs connect check-in types and simulates different threshold policies (30-270 minutes) to evaluate trade-offs between customer satisfaction and revenue loss.

**Result:** Data-driven recommendation to implement a 30-60 minute minimum delay for mobile check-ins only (efficiency ratio 0.30), while avoiding the policy for connect check-ins (poor ratio 0.20). See the [live dashboard](https://julienrouillard-getaround-analysis.hf.space/) for interactive threshold simulation and detailed metrics.

---

## 💰 Challenge 2: Pricing Prediction

**Business Question:** Can we predict optimal rental prices based on car characteristics?

A Random Forest model trained on 4,843 cars with 13 features (brand, mileage, engine power, fuel type, equipment) achieves **R²=0.73** on test data. While not state-of-the-art, this model demonstrates a functional MVP with proper preprocessing, train/test methodology, and production-ready deployment.

| Metric | Train | Test |
|--------|-------|------|
| R² Score | 0.889 | 0.733 |
| MSE | 127.60 | 281.29 |

**Design choice:** This project prioritized deployment complexity over model optimization to showcase end-to-end MLOps capabilities. The model is deployed via FastAPI with MLflow versioning for reproducible predictions.

---

## 🏗️ MLOps Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                   Production ML System                       │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│                    ┌─────────────────┐                       │
│                    │  MLflow Server  │                       │
│                    ├─────────────────┤                       │
│                    │ • Model registry│                       │
│                    │ • S3 artifacts  │                       │
│                    │ • PostgreSQL DB │                       │
│                    └────────┬────────┘                       │
│                             │                                │
│                             │ (loads model)                  │
│                             ↓                                │
│   ┌──────────────┐    ┌──────────────┐                       │
│   │  Streamlit   │    │  FastAPI API │                       │
│   │  Dashboard   │    ├──────────────┤                       │
│   ├──────────────┤    │ • /predict   │                       │
│   │ • Delay data │    │ • Pydantic   │                       │
│   │ • Plotly viz │    │ • Swagger UI │                       │
│   │ • Threshold  │    └──────────────┘                       │
│   └──────────────┘                                           │
│                                                              │
│   HF Spaces           HF Spaces (Docker)                     │
│                       + AWS S3 + Neon PostgreSQL             │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

**Architecture Highlights:**
- **Streamlit Dashboard:** Standalone analytics app exploring delay patterns and threshold simulations from processed CSV data
- **FastAPI API:** RESTful service loading trained models from MLflow registry for real-time price predictions
- **MLflow Server:** Centralized experiment tracking with S3 artifact storage (model files) and PostgreSQL backend (run metadata)
- **Deployment:** All services containerized with Docker and hosted on HuggingFace Spaces

---

## 🛠️ Tech Stack

**ML & Data:** Python, Pandas, Scikit-learn, Plotly  
**MLOps:** MLflow, AWS S3, Neon PostgreSQL  
**Deployment:** FastAPI, Streamlit, Docker, Uvicorn  
**Validation:** Pydantic

---

## 📬 Contact

**Julien Rouillard**  
Paris, France  
📧 julien.rouillard@yahoo.fr  
🔗 [GitHub](https://github.com/JulienRouillard) | [LinkedIn](https://www.linkedin.com/in/julien-rouillard-a738a33a9/)

---

## 🔗 Quick Links

📊 **Dashboard:** https://julienrouillard-getaround-analysis.hf.space/  
🔬 **MLflow:** https://julienrouillard-getaround-prediction.hf.space/  
🚀 **API:** https://julienrouillard-getaround-api.hf.space/docs