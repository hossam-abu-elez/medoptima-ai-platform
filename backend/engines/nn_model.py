"""
backend/engines/nn_model.py

Neural Network using TensorFlow + Keras

117 symptoms → 256 → 128 → 64 → 41 diseases

"""

import numpy as np
import json
from pathlib import Path
import tensorflow as tf

_model = None
_meta = None


#  Load metadata (symptoms & diseases)

def _load_meta():
    global _meta
    if _meta is None:
        p = Path(__file__).parent.parent / "models" / "nn_weights.json"
        with open(p) as f:
            _meta = json.load(f)
    return _meta


#  Build Neural Network Model
def _build_model(input_size, output_size):

    model = tf.keras.Sequential()

    #   INPUT LAYER
    #  features =  (117)
    # symptom = neuron input
    model.add(tf.keras.layers.Input(shape=(input_size,)))

    #   HIDDEN LAYERS

    # Hidden Layer 1: 256 neurons
    model.add(tf.keras.layers.Dense(256, activation="relu"))

    # Hidden Layer 2: 128 neurons
    model.add(tf.keras.layers.Dense(128, activation="relu"))

    # Hidden Layer 3: 64 neurons
    model.add(tf.keras.layers.Dense(64, activation="relu"))

    #  OUTPUT LAYER
    #  41 class

    # Softmax:
    # (Probabilities)
    # Flu = 0.6, Cold = 0.3, COVID = 0.1
    model.add(tf.keras.layers.Dense(output_size, activation="softmax"))

    #  LOSS FUNCTION
    
    #  Catgorical Cross Entropy
    model.compile(
        optimizer="adam",
        loss="categorical_crossentropy",
        metrics=["accuracy"]
    )

    return model


#  Load Model
def _load_model():
    global _model
    meta = _load_meta()

    if _model is None:
        _model = _build_model(
            input_size=len(meta["symptoms"]),
            output_size=len(meta["diseases"])
        )

        weights_path = Path(__file__).parent.parent / "models" / "keras_weights.h5"
        if weights_path.exists():
            _model.load_weights(weights_path)

    return _model


#  Inference (Prediction)
def run_nn(present_symptoms: list) -> dict:

    meta = _load_meta()
    model = _load_model()

    SYMPTOMS = meta["symptoms"]
    DISEASES = meta["diseases"]

    #  Input Vector
    #   symptoms to vector (0 / 1)
    x = np.array([
        1.0 if s in set(present_symptoms) else 0.0
        for s in SYMPTOMS
    ], dtype=np.float32).reshape(1, -1)

    #  Prediction
    probs = model.predict(x, verbose=0)[0]

    #  Format Output
    results = {
        d: round(float(p), 8)
        for d, p in zip(DISEASES, probs)
    }

    #  Confidence (Entropy)
    entropy = -np.sum(probs * np.log(probs + 1e-15))
    max_entropy = np.log(len(DISEASES))
    confidence = 1.0 - (entropy / max_entropy)

    return {
        "probabilities": results,
        "confidence": round(float(confidence), 5),
        "entropy": round(float(entropy), 5)
    }


# Model Info
def get_model_info():
    meta = _load_meta()

    return {
        "framework": "TensorFlow + Keras",
        "architecture": "117 → 256 → 128 → 64 → 41",
        "input_layer": "117 features (symptoms)",
        "hidden_layers": "256 → 128 → 64 (feature learning)",
        "output_layer": "41 diseases + Softmax",
        "loss_function": "Categorical Crossentropy",
        "dataset": meta.get("dataset_source", "Kaggle")
    }