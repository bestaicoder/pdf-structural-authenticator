import os
import json
from typing import Dict, Any
from .features import extract_pdf_features

class StructuralModel:
    def __init__(self, profile_path: str = None):
        if profile_path is None:
            profile_path = os.path.join(os.path.dirname(__file__), 'bank_profiles.json')
            
        self.profiles = {}
        with open(profile_path, 'r') as f:
            raw_profiles = json.load(f)
            for bank, features in raw_profiles.items():
                self.profiles[bank] = {}
                for k, v in features.items():
                    if k == 'font_types_p1':
                        self.profiles[bank][k] = {tuple(x) for x in v}
                    else:
                        self.profiles[bank][k] = set(v)

    def score_pdf_against_bank(self, features: dict, bank_profile: dict) -> float:
        score = 1.0
        
        # Aggressive penalties to ensure fakes get close to 0
        penalties = {
            'creator': 0.01,
            'producer': 0.01,
            'format': 0.1,
            'page_1_width': 0.01,
            'page_1_height': 0.01,
            'fonts_count_p1': 0.05,
            'font_types_p1': 0.01,
            'images_count_p1': 0.05,
            'img_0_width': 0.05,
            'img_0_height': 0.05,
            'img_0_colorspace': 0.1,
            'vector_draws_count_p1': 0.05,
            'has_mod_date_anomaly': 0.001, # Instant kill
            'has_acroform': 0.001,
            'is_encrypted': 0.1
        }

        for feature, val in features.items():
            if feature == 'page_count':
                continue
                
            check_val = tuple(val) if feature == 'font_types_p1' else val
                
            if feature in bank_profile:
                if check_val not in bank_profile[feature]:
                    # For numerical counts, check min/max range
                    if feature in ['vector_draws_count_p1'] and isinstance(check_val, (int, float)):
                        numeric_vals = [v for v in bank_profile[feature] if isinstance(v, (int, float))]
                        if numeric_vals and min(numeric_vals) <= check_val <= max(numeric_vals):
                            continue # Passed as it's within range
                    
                    penalty = penalties.get(feature, 0.5)
                    score *= penalty
            
        return score

    def authenticate(self, file_path: str, threshold: float = 0.85) -> dict:
        features = extract_pdf_features(file_path)
        
        best_bank = None
        best_score = 0.0
        
        for bank, profile in self.profiles.items():
            score = self.score_pdf_against_bank(features, profile)
            if score > best_score:
                best_score = score
                best_bank = bank
                
        is_authentic = best_score >= threshold
        
        return {
            "status": "AUTHENTIC" if is_authentic else "FAKE",
            "detected_bank": best_bank if is_authentic else None,
            "confidence_score": round(best_score, 8),
            "features": features
        }
