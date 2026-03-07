import os
import joblib
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "ml_models", "distraction_model_temporal.pkl")

class DistractionPredictor:
    def __init__(self):
        self.model = None
        self._load_model()

    def _load_model(self):
        # Let's handle cases where the model evaluates a mock prediction if file doesn't exist
        try:
            if os.path.exists(MODEL_PATH):
                self.model = joblib.load(MODEL_PATH)
            else:
                self.model = None
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = None

    def predict(self, feature_vector: list) -> dict:
        """
        Features order:
        hour_of_day, day_of_week, social_usage_last_5min, social_ratio,
        app_switch_rate, notification_spike, unlock_count, avg_session_last_5min, focus_trend
        """
        if self.model:
            # Expected a trained scikit-learn model
            X = np.array([feature_vector])
            prediction = self.model.predict(X)[0]
            probability = self.model.predict_proba(X)[0][1] if hasattr(self.model, "predict_proba") else (0.9 if prediction == 1 else 0.1)
            return {"prediction": int(prediction), "probability": float(probability)}
        
        # --- Mock Predictor Logic ---
        # Highly distracting behaviors -> output 1
        social_ratio = feature_vector[3]
        app_switch_rate = feature_vector[4]
        unlock_count = feature_vector[6]

        if social_ratio > 0.6 or app_switch_rate > 5 or unlock_count > 3:
            return {"prediction": 1, "probability": min(0.95, 0.5 + (social_ratio * 0.4))}
        
        return {"prediction": 0, "probability": 0.12}

predictor_instance = DistractionPredictor()

def get_predictor():
    return predictor_instance
