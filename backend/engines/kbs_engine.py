"""
backend/engines/kbs_engine.py

Knowledge-Based System (KBS)

Forward-chaining using Kaggle disease-symptom rules
"""

import json
from pathlib import Path
from typing import List, Dict


# Load Metadata
_meta = None

def _load_meta() -> dict:
    global _meta
    if _meta is None:
        path = Path(__file__).parent.parent.parent / "data/kaggle/metadata.json"
        with open(path) as f:
            _meta = json.load(f)
    return _meta



# RULES (Knowledge Base)

RULES: List[Dict] = [
    # Example:
    {
        "id": "K01",
        "disease": "Diabetes",
        "syms": ["polyuria","excessive_hunger","increased_appetite","blurred_and_distorted_vision"],
        "weight": 0.92,
        "exp": "Polyuria + excessive hunger + blurred vision → Diabetes"
    },
    
]



# Config (important!)
MATCH_THRESHOLD = 0.5
SCORE_SCALE     = 0.65  



# Core Engine

def run_kbs(present_symptoms: List[str]) -> dict:
    """
    Forward-chaining inference

    Args:
        present_symptoms: list of symptom strings

    Returns:
        {
            scores: {disease: probability},
            fired_rules: list
        }
    """

    sym_set = set(present_symptoms)

    scores: Dict[str, float] = {}
    fired_rules = []

    for rule in RULES:
        result = _evaluate_rule(rule, sym_set)

        if result:
            disease, contribution, details = result

            # accumulate score
            scores[disease] = min(
                1.0,
                scores.get(disease, 0) + contribution
            )

            fired_rules.append(details)

    scores = _normalize(scores)

    return {
        "scores": scores,
        "fired_rules": fired_rules
    }


# Rule Evaluation

def _evaluate_rule(rule: dict, sym_set: set):
    """
    Check if rule fires
    """

    matches = [s for s in rule["syms"] if s in sym_set]

    if not rule["syms"]:
        return None

    match_ratio = len(matches) / len(rule["syms"])

    if match_ratio < MATCH_THRESHOLD:
        return None

    contribution = rule["weight"] * match_ratio * SCORE_SCALE

    details = {
        "id": rule["id"],
        "disease": rule["disease"],
        "explanation": rule["exp"],
        "matched_symptoms": matches,
        "match_ratio": round(match_ratio, 2),
        "weight": rule["weight"],
    }

    return rule["disease"], contribution, details


#  Normalize Scores

def _normalize(scores: Dict[str, float]) -> Dict[str, float]:
    total = sum(scores.values())

    if total == 0:
        return {}

    return {
        disease: round(score / total, 6)
        for disease, score in scores.items()
    }