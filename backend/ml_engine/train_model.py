import os
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier

# Define paths
BASE_DIR = os.path.dirname(__file__)
MODEL_DIR = os.path.join(BASE_DIR, "..", "ml_models")
MODEL_PATH = os.path.join(MODEL_DIR, "distraction_model_temporal.pkl")

def generate_synthetic_data(num_samples=1000):
    """
    Generates synthetic data for training the temporal distraction model.
    Feature order:
    [hour_of_day, day_of_week, social_usage_last_5min, social_ratio,
     app_switch_rate, notification_spike, unlock_count, avg_session_last_5min, focus_trend]
    """
    np.random.seed(42)
    
    # Generate productive samples (label 0)
    productive_samples = num_samples // 2
    X_prod = np.zeros((productive_samples, 9))
    X_prod[:, 0] = np.random.randint(8, 20, productive_samples) # work hours
    X_prod[:, 1] = np.random.randint(1, 6, productive_samples) # weekdays
    X_prod[:, 2] = np.random.uniform(0, 30, productive_samples) # low social usage
    X_prod[:, 3] = np.random.uniform(0, 0.2, productive_samples) # low social ratio
    X_prod[:, 4] = np.random.randint(0, 3, productive_samples) # low switch rate
    X_prod[:, 5] = np.random.randint(0, 2, productive_samples) # few notifications
    X_prod[:, 6] = np.random.randint(0, 2, productive_samples) # few unlocks
    X_prod[:, 7] = np.random.uniform(60, 300, productive_samples) # long average sessions
    X_prod[:, 8] = np.random.uniform(0, 1.0, productive_samples) # positive focus trend
    y_prod = np.zeros(productive_samples)

    # Generate distracted samples (label 1)
    distracted_samples = num_samples - productive_samples
    X_dist = np.zeros((distracted_samples, 9))
    X_dist[:, 0] = np.random.randint(0, 24, distracted_samples) # any hour
    X_dist[:, 1] = np.random.randint(1, 8, distracted_samples) # any day
    X_dist[:, 2] = np.random.uniform(100, 300, distracted_samples) # high social usage
    X_dist[:, 3] = np.random.uniform(0.5, 1.0, distracted_samples) # high social ratio
    X_dist[:, 4] = np.random.randint(5, 15, distracted_samples) # high switch rate
    X_dist[:, 5] = np.random.randint(2, 10, distracted_samples) # many notifications
    X_dist[:, 6] = np.random.randint(2, 6, distracted_samples) # many unlocks
    X_dist[:, 7] = np.random.uniform(5, 30, distracted_samples) # short average sessions
    X_dist[:, 8] = np.random.uniform(-1.0, 0, distracted_samples) # negative focus trend
    y_dist = np.ones(distracted_samples)

    X = np.vstack((X_prod, X_dist))
    y = np.concatenate((y_prod, y_dist))
    
    # Shuffle
    indices = np.random.permutation(num_samples)
    return X[indices], y[indices]

def train_and_save():
    print("Generating synthetic data...")
    X, y = generate_synthetic_data(2000)
    
    print("Training Random Forest Classifier...")
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    
    print(f"Model trained. Accuracy on training set: {model.score(X, y):.2f}")
    
    # Ensure directory exists
    if not os.path.exists(MODEL_DIR):
        os.makedirs(MODEL_DIR)
        
    print(f"Saving model to {MODEL_PATH}")
    joblib.dump(model, MODEL_PATH)
    print("Optimization and training complete.")

if __name__ == "__main__":
    train_and_save()
