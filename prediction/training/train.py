import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    mean_squared_error,
    mean_absolute_error,
    r2_score
)
import numpy as np
import mlflow
import mlflow.sklearn

def main():
    
    # Vérifier que toutes les variables sont présentes.
    required_vars = [
        "AWS_ACCESS_KEY_ID", 
        "AWS_SECRET_ACCESS_KEY", 
        "ARTIFACT_STORE_URI",
        "BACKEND_STORE_URI"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        raise ValueError(f"Variables d'environnement manquantes: {missing_vars}")
    
    # Configuration AWS et MLflow.
    os.environ["AWS_ACCESS_KEY_ID"] = os.getenv("AWS_ACCESS_KEY_ID")
    os.environ["AWS_SECRET_ACCESS_KEY"] = os.getenv("AWS_SECRET_ACCESS_KEY")
    os.environ["MLFLOW_S3_ENDPOINT_URL"] = "https://s3.eu-west-3.amazonaws.com"
    
    # Pour MLflow, on utilise directement l'URL du space HF.
    MLFLOW_TRACKING_URI = "https://julienrouillard-getaround-prediction.hf.space"
    MLFLOW_ARTIFACT_URI = os.getenv("ARTIFACT_STORE_URI")
    
    print(f"🔗 Connexion à MLflow: {MLFLOW_TRACKING_URI}")
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    
    # -------------------------
    # Créer ou sélectionner l'expérience
    # -------------------------
    experiment_name = "getaround"
    experiment = mlflow.get_experiment_by_name(experiment_name)
    
    if experiment is None:
        print(f"📁 Création de l'expérience: {experiment_name}")
        mlflow.create_experiment(
            name=experiment_name,
            artifact_location=MLFLOW_ARTIFACT_URI
        )
    else:
        print(f"📁 Utilisation de l'expérience existante: {experiment_name}")
    
    mlflow.set_experiment(experiment_name)
    
    # -------------------------
    # Préparation des données
    # -------------------------
    print("📊 Chargement des données...")
    try:
        df = pd.read_csv("get_around_pricing_project.csv").iloc[:, 1:]
        print(f"✅ Données chargées: {df.shape[0]} lignes, {df.shape[1]} colonnes")
    except FileNotFoundError:
        raise FileNotFoundError("Le fichier get_around_pricing_project.csv est introuvable")
    
    target = "rental_price_per_day"
    X = df.drop(columns=target)
    y = df[target]
    
    # Identification automatique des types de colonnes
    binary_features = [col for col in X.columns if X[col].dtype == "bool"]
    cat_features = [col for col in X.columns if X[col].dtype == "object"]
    num_features = [col for col in X.columns if col not in cat_features + binary_features]
    
    print(f"🔢 Features numériques: {len(num_features)}")
    print(f"🏷️  Features catégorielles: {len(cat_features)}")
    print(f"✅ Features binaires: {len(binary_features)}")
    
    # Convertir bool -> int
    for col in binary_features:
        X[col] = X[col].astype(int)
    
    # Split des données
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # -------------------------
    # Préprocesseur
    # -------------------------
    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(drop='first', sparse_output=False, handle_unknown="ignore"), cat_features),
            ("num", StandardScaler(), num_features)
        ],
        remainder="passthrough"
    )
    
    # -------------------------
    # Pipeline
    # -------------------------
    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("regressor", RandomForestRegressor(n_estimators=200, max_depth=12, min_samples_split=9, min_samples_leaf=1))
    ])
    
    # -------------------------
    # Entraînement et logging MLflow
    # -------------------------
    print("🚀 Démarrage de l'entraînement...")
    
    with mlflow.start_run(run_name="Random_Forest_Regressor") as run:
        print(f"📝 Run ID: {run.info.run_id}")
        
        # Log des paramètres.
        mlflow.log_param("model_type", "RandomForestRegressor")
        mlflow.log_param("test_size", 0.2)
        mlflow.log_param("random_state", 42)
        mlflow.log_param("n_features_num", len(num_features))
        mlflow.log_param("n_features_cat", len(cat_features))
        mlflow.log_param("n_features_binary", len(binary_features))
        mlflow.log_param("n_train_samples", len(X_train))
        mlflow.log_param("n_test_samples", len(X_test))
        
        # Entraînement.
        pipeline.fit(X_train, y_train)
        print("✅ Entraînement terminé")
        
        # Prédictions.
        y_pred = pipeline.predict(X_test)
        
        # -------------------------
        # Calcul des métriques
        # -------------------------
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        n = len(y_test)
        p = X_test.shape[1]
        adj_r2 = 1 - (1 - r2) * (n - 1) / (n - p - 1)
        
        # -------------------------
        # Logging des métriques.
        # -------------------------
        y_train_pred = pipeline.predict(X_train)
        train_r2 = r2_score(y_train, y_train_pred)
        mlflow.log_metric("R2_score_train", train_r2)
        mlflow.log_metric("overfitting_gap", abs(train_r2 - r2))

        metrics = {
            "MSE_test": mse,
            "RMSE_test": rmse,
            "MAE_test": mae,
            "R2_score_test": r2,
            "Adjusted_R2_test": adj_r2
        }
        
        for metric_name, metric_value in metrics.items():
            mlflow.log_metric(metric_name, metric_value)
            print(f"📊 {metric_name}: {metric_value:.4f}")
        
        # Sauvegarde du modèle.
        print("💾 Sauvegarde du modèle...")
        mlflow.sklearn.log_model(
            pipeline, 
            artifact_path="model",
            input_example=X_train[:5]
        )
        
        print("🎉 Entraînement et logging terminés avec succès!")
        print(f"🌐 Voir les résultats sur: {MLFLOW_TRACKING_URI}")

if __name__ == "__main__":
    main()