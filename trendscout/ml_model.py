"""
TrendScout ML Model — Trend Lifecycle Classifier
Lazy-loads ONNX model from HuggingFace Hub.
Classifies trends as rising / peak / declining.
"""
from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

HF_REPO   = "teyfikoz/trendscout-trend-model"
CACHE_DIR = Path.home() / ".cache" / "trendscout"
PHASES    = ["rising", "peak", "declining"]


def _rule_based_predict(velocity: float, age_hours: float, mentions_count: int) -> dict:
    if velocity > 60 and age_hours < 24:
        phase = "rising"
    elif mentions_count > 10000 and velocity < 60 and age_hours < 72:
        phase = "peak"
    else:
        phase = "declining"
    return {"phase": phase, "source": "rule_based"}


class TrendPhaseModelLoader:
    """
    Lazy-loads the TrendScout trend-phase classifier from HuggingFace Hub.
    Falls back gracefully to rule-based classification.
    """

    def __init__(self):
        self._session = None
        self._loaded = False

    def _try_load(self) -> bool:
        if self._loaded:
            return self._session is not None
        try:
            import onnxruntime as ort
            from huggingface_hub import hf_hub_download
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            path = hf_hub_download(repo_id=HF_REPO, filename="trend_phase_model.onnx",
                                   cache_dir=str(CACHE_DIR))
            self._session = ort.InferenceSession(path)
            self._loaded = True
            return True
        except Exception as e:
            logger.debug(f"TrendScout ML model unavailable: {e}")
            self._loaded = True
            return False

    def predict(self, velocity: float, age_hours: float, mentions_count: int,
                sentiment: float = 0.0, source_diversity: int = 5,
                has_news_anchor: bool = False) -> dict:
        """
        Classify trend lifecycle phase.

        Parameters
        ----------
        velocity         : mentions/hour growth rate
        age_hours        : hours since trend first detected
        mentions_count   : total mention count
        sentiment        : sentiment score (-1 to 1)
        source_diversity : unique domains reporting the trend
        has_news_anchor  : whether a major news site anchors the trend

        Returns
        -------
        dict with phase ('rising'/'peak'/'declining'), confidence, and probabilities
        """
        if not self._try_load():
            return _rule_based_predict(velocity, age_hours, mentions_count)

        import numpy as np
        X = np.array([[velocity, age_hours, float(mentions_count), sentiment,
                       float(source_diversity), float(has_news_anchor)]], dtype=np.float32)
        outputs = self._session.run(None, {"float_input": X})
        pred_label = int(outputs[0][0])
        proba = list(outputs[1][0].values()) if isinstance(outputs[1][0], dict) else list(outputs[1][0])
        phase = PHASES[pred_label]
        confidence = float(max(proba))
        return {
            "phase": phase,
            "confidence": round(confidence, 3),
            "probabilities": {p: round(float(pr), 3) for p, pr in zip(PHASES, proba)},
            "source": "ml_onnx",
        }
