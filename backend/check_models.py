import joblib
import os

try:
    pkl_model = joblib.load('ml_models/distraction_model_temporal.pkl')
    print("PKL Model loaded successfully! Type:", type(pkl_model))
except Exception as e:
    print("Failed to load PKL Model:", e)

import torch
try:
    pt_model = torch.load('ml_models/distraction_model_temporal.pt', map_location='cpu', weights_only=False)
    print("PT Model loaded successfully! Type:", type(pt_model))
except Exception as e:
    print("Failed to load PT Model with torch:", e)
