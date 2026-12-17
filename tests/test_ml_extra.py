"""The ONNX trend-phase classifier imports onnxruntime/huggingface_hub lazily;
they must be installable via the `ml` extra or predict() silently falls back."""
import sys
from pathlib import Path

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    tomllib = None

import pytest


@pytest.mark.skipif(tomllib is None, reason="tomllib needs Python 3.11+")
def test_ml_extra_declares_runtime_deps():
    data = tomllib.loads((Path(__file__).resolve().parent.parent / "pyproject.toml").read_text())
    ml = " ".join(data["project"]["optional-dependencies"]["ml"]).lower()
    for dep in ("onnxruntime", "huggingface_hub", "numpy"):
        assert dep in ml


def test_rule_based_fallback_without_model(monkeypatch):
    from trendscout.ml_model import TrendPhaseModelLoader

    loader = TrendPhaseModelLoader()
    monkeypatch.setattr(loader, "_try_load", lambda: False)
    assert loader.predict(velocity=85.0, age_hours=12.0, mentions_count=5000) == {
        "phase": "rising",
        "source": "rule_based",
    }
