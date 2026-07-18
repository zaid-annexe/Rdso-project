import os
import joblib
import xgboost as xgb
import numpy as np
from django.conf import settings

# Global variables for caching
_booster = None
_encoders = None

def get_ml_assets():
    global _booster, _encoders
    if _booster is None or _encoders is None:
        # Resolve paths relative to settings.BASE_DIR
        base_dir = settings.BASE_DIR
        model_path = os.path.join(base_dir, 'railway_delay_xgb_model.json')
        encoders_path = os.path.join(base_dir, 'railway_label_encoders.joblib')
        
        # Load encoders
        if os.path.exists(encoders_path):
            _encoders = joblib.load(encoders_path)
        else:
            raise FileNotFoundError(f"Label encoders file not found at {encoders_path}")
            
        # Load XGBoost model
        if os.path.exists(model_path):
            _booster = xgb.Booster()
            _booster.load_model(model_path)
        else:
            raise FileNotFoundError(f"XGBoost model file not found at {model_path}")
            
    return _booster, _encoders

def encode_value(le, val):
    val_str = str(val).strip()
    classes = list(le.classes_)
    
    # Try exact match
    if val_str in classes:
        return classes.index(val_str)
        
    # Try case-insensitive match
    classes_lower = [c.lower() for c in classes]
    if val_str.lower() in classes_lower:
        return classes_lower.index(val_str.lower())
        
    # Special case for nan or None values
    if val_str in [None, 'None', 'nan', '', 'NaN', 'null']:
        if 'nan' in classes:
            return classes.index('nan')
            
    # Fallback to the first class if not found
    return 0

def predict_train_delay(input_data):
    """
    input_data keys:
        - zone (str)
        - weather (str)
        - day_of_week (str)
        - festival (str)
        - station_congestion (str)
        - temperature (float)
        - humidity (float)
        - previous_station_delay (int)
        - average_route_delay (float)
    """
    booster, encoders = get_ml_assets()
    
    # Encode categorical features
    zone_enc = encode_value(encoders['zone'], input_data.get('zone', 'NR'))
    weather_enc = encode_value(encoders['weather'], input_data.get('weather', 'Clear'))
    day_enc = encode_value(encoders['day_of_week'], input_data.get('day_of_week', 'Monday'))
    fest_enc = encode_value(encoders['festival'], input_data.get('festival', 'nan'))
    cong_enc = encode_value(encoders['station_congestion'], input_data.get('station_congestion', 'Low'))
    
    # Numerical features
    try:
        temp = float(input_data.get('temperature', 25.0))
    except (ValueError, TypeError):
        temp = 25.0
        
    try:
        hum = float(input_data.get('humidity', 50.0))
    except (ValueError, TypeError):
        hum = 50.0
        
    try:
        prev_delay = int(input_data.get('previous_station_delay', 0))
    except (ValueError, TypeError):
        prev_delay = 0
        
    try:
        avg_delay = float(input_data.get('average_route_delay', 0.0))
    except (ValueError, TypeError):
        avg_delay = 0.0
    
    # Vector: ['zone', 'weather', 'day_of_week', 'festival', 'station_congestion', 'temperature', 'humidity', 'previous_station_delay', 'average_route_delay']
    features_vector = np.array([
        zone_enc,
        weather_enc,
        day_enc,
        fest_enc,
        cong_enc,
        temp,
        hum,
        prev_delay,
        avg_delay
    ], dtype=float).reshape(1, -1)
    
    # Create DMatrix with feature names as required by the Booster
    feature_names = [
        'zone', 'weather', 'day_of_week', 'festival', 
        'station_congestion', 'temperature', 'humidity', 
        'previous_station_delay', 'average_route_delay'
    ]
    dmatrix = xgb.DMatrix(features_vector, feature_names=feature_names)
    
    # Run prediction
    preds = booster.predict(dmatrix)
    predicted_minutes = float(preds[0])
    
    # Calculate feature contributions (factors)
    contribs = booster.predict(dmatrix, pred_contribs=True)
    factors_val = contribs[0][:-1] # Exclude the bias term which is the last element
    
    raw_factors = []
    for i, fname in enumerate(feature_names):
        val = float(factors_val[i])
        if val > 0: # We only care about factors causing/adding to the delay
            display_name = fname.replace('_', ' ').title()
            raw_factors.append({
                "factor": display_name, 
                "raw_contribution": val
            })
            
    factors_list = []
    total_positive_contrib = sum(f['raw_contribution'] for f in raw_factors)
    
    if total_positive_contrib > 0 and predicted_minutes > 0:
        # Sort by highest contribution
        raw_factors = sorted(raw_factors, key=lambda x: x['raw_contribution'], reverse=True)
        
        top_factors = raw_factors[:4]
        other_factors = raw_factors[4:]
        
        for f in top_factors:
            scaled_minutes = (f['raw_contribution'] / total_positive_contrib) * predicted_minutes
            percentage = (scaled_minutes / predicted_minutes) * 100
            factors_list.append({
                "factor": f['factor'],
                "contribution": scaled_minutes,
                "percentage": percentage
            })
            
        if other_factors:
            other_contrib = sum(f['raw_contribution'] for f in other_factors)
            scaled_minutes = (other_contrib / total_positive_contrib) * predicted_minutes
            percentage = (scaled_minutes / predicted_minutes) * 100
            factors_list.append({
                "factor": "Other Factors",
                "contribution": scaled_minutes,
                "percentage": percentage
            })
    
    # Map to category
    # Categories: On-time (<= 5 min), 5 min delay (5-15 min), 15 min delay (15-30 min), 30+ min delay (> 30 min)
    if predicted_minutes <= 5.0:
        category = "On-time"
    elif predicted_minutes <= 15.0:
        category = "5 min delay"
    elif predicted_minutes <= 30.0:
        category = "15 min delay"
    else:
        category = "30+ min delay"
        
    return {
        "predicted_delay_minutes": max(0.0, predicted_minutes),  # prevent negative delays
        "predicted_category": category,
        "factors": factors_list
    }
