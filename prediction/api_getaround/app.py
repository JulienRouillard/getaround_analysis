import os
import uvicorn
import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import List

# ══════════════════════════════════════════════════════════════════════════════════════
#                           🚗 GETAROUND RENTAL PRICE PREDICTION API
# ══════════════════════════════════════════════════════════════════════════════════════

# ==============================
# MÉTADONNÉES ET DOCUMENTATION
# ==============================
description = """

Cette API utilise un modèle de Machine Learning pour **estimer le prix optimal** 
d'une location de véhicule sur la plateforme GetAround.

### 🎨 Utilisation recommandée :
1. Utilisez l'endpoint `/predict` pour obtenir vos prédictions de prix
2. Consultez la documentation détaillée ci-dessous pour le format des données
3. Testez directement depuis cette interface avec "Try it out"
"""

tags_metadata = [
    {
        "name": "🏠 Accueil", 
        "description": "Page d'accueil et informations générales sur l'API"
    },
    {
        "name": "🎯 Prédictions",
        "description": "Endpoint principal pour obtenir les prédictions de prix de location"
    }
]

app = FastAPI(
    title="🚗 API de Prédictions des Prix GetAround",
    description=description,
    version="1.0.0",
    openapi_tags=tags_metadata,
    docs_url="/docs",
    redoc_url="/redoc"
)

# ==============================
# CHARGEMENT DU MODÈLE MLflow
# ==============================
MLFLOW_TRACKING_URI = "https://julienrouillard-getaround-prediction.hf.space"
RUN_ID = "85534ec7bb1c45ca94ed025ddcbac220"
MODEL_URI = f"runs:/{RUN_ID}/model"

mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
model = mlflow.sklearn.load_model(MODEL_URI)

# ==============================
# SCHÉMAS ET MODÈLES DE DONNÉES
# ==============================

class PredictionInput(BaseModel):
    """Schéma pour les données d'entrée de prédiction"""
    input: List[List] = Field(
        ...,
        description="Liste de listes contenant les caractéristiques des véhicules",
        example=[
            ["Citroën", 50000, 150, "diesel", "black", "sedan", True, True, True, False, True, False, True],
            ["Peugeot", 30000, 120, "petrol", "white", "hatchback", False, True, False, True, False, True, False]
        ]
    )

class PredictionResponse(BaseModel):
    """Schéma pour la réponse de prédiction"""
    predictions: List[float] = Field(..., description="Liste des prix prédits")

# ==============================
# CONSTANTES ET CONFIGURATIONS
# ==============================

FEATURE_COLUMNS = [
    "model_key", "mileage", "engine_power", "fuel", "paint_color", "car_type",
    "private_parking_available", "has_gps", "has_air_conditioning", "automatic_car", 
    "has_getaround_connect", "has_speed_regulator", "winter_tires"
]

# ══════════════════════════════════════════════════════════════════════════════════════
#                                    🌐 ENDPOINTS
# ══════════════════════════════════════════════════════════════════════════════════════

@app.get("/", tags=["🏠 Accueil"])
async def welcome():
    """
    🏠 **Page d'accueil de l'API**
    
    Bienvenue sur l'API de prédiction des prix de location GetAround !
    Cette API vous permet d'obtenir des estimations de prix fiables pour vos véhicules.
    """
    return {
        "message": "🚗 Bienvenue sur l'API de prédiction des prix GetAround !",
        "description": "Cette API fournit des prédictions de prix de location basées sur un modèle de Machine Learning.",
        "documentation": {
            "swagger_ui": "/docs",
            "redoc": "/redoc"
        },
        "version": "1.0.0",
        "status": "✅ Service opérationnel"
    }

@app.post("/predict", tags=["🎯 Prédictions"], response_model=PredictionResponse)
async def predict_rental_prices(data: PredictionInput):
    """
    ## 🎯 Prédiction des prix de location
    
    Prédit le prix de location journalier pour un ou plusieurs véhicules 
    basé sur leurs caractéristiques techniques et équipements.
    
    ## 📝 Format des données d'entrée
    
    Chaque véhicule doit être représenté par une liste de **13 valeurs** dans cet ordre précis :
    
    | Position | Nom | Type | Description | Exemples |
    |----------|-----|------|-------------|----------|
    | 1 | **model_key** | `string` | Marque du véhicule | "Citroën", "Peugeot", "BMW" |
    | 2 | **mileage** | `integer` | Kilométrage du véhicule | 50000, 80000 |
    | 3 | **engine_power** | `integer` | Puissance moteur (chevaux) | 120, 150, 200 |
    | 4 | **fuel** | `string` | Type de carburant | "diesel", "petrol", "hybrid_petrol", "electro" |
    | 5 | **paint_color** | `string` | Couleur de la carrosserie | "black", "white", "silver", "blue" |
    | 6 | **car_type** | `string` | Catégorie du véhicule | "sedan", "hatchback", "suv", "convertible" |
    | 7 | **private_parking_available** | `boolean` | Parking privé disponible | `true`, `false` |
    | 8 | **has_gps** | `boolean` | Équipé d'un GPS | `true`, `false` |
    | 9 | **has_air_conditioning** | `boolean` | Climatisation disponible | `true`, `false` |
    | 10 | **automatic_car** | `boolean` | Transmission automatique | `true`, `false` |
    | 11 | **has_getaround_connect** | `boolean` | Service GetAround Connect | `true`, `false` |
    | 12 | **has_speed_regulator** | `boolean` | Régulateur de vitesse | `true`, `false` |
    | 13 | **winter_tires** | `boolean` | Pneus hiver montés | `true`, `false` |
    
    ## 📊 Réponse
    
    La réponse contient une liste de prix prédits, dans le même ordre que les véhicules fournis.
    
    ## 💡 Exemples d'utilisation
    
    **Un seul véhicule :**
    ```json
    {
        "input": [
            ["Citroën", 50000, 150, "diesel", "black", "sedan", true, true, true, false, true, false, true]
        ]
    }
    ```
    
    **Plusieurs véhicules :**
    ```json
    {
        "input": [
            ["Citroën", 50000, 150, "diesel", "black", "sedan", true, true, true, false, true, false, true],
            ["Peugeot", 30000, 120, "petrol", "white", "hatchback", false, true, false, true, false, true, false]
        ]
    }
    ```
    """
    
    # Conversion des données en DataFrame
    input_dataframe = pd.DataFrame(data.input, columns=FEATURE_COLUMNS)
    
    # Génération des prédictions
    predictions = model.predict(input_dataframe)
    predictions_list = [float(pred) for pred in predictions]
    
    return PredictionResponse(predictions=predictions_list)