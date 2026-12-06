"""Pydantic v2 schemas for TrendScout — MCP + FastAPI integration."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class SentimentSchema(BaseModel):
    text: str
    polarity: float
    subjectivity: float
    label: str
    intensity: str
    market_signal: str
    confidence: float
    summary: str

    @classmethod
    def from_result(cls, r) -> "SentimentSchema":
        return cls(
            text=r.text[:200],
            polarity=r.polarity,
            subjectivity=r.subjectivity,
            label=r.label,
            intensity=r.intensity,
            market_signal=r.market_signal,
            confidence=r.confidence,
            summary=f"{r.label.capitalize()} ({r.market_signal}): polarity={r.polarity:.2f}, confidence={r.confidence:.2f}",
        )


class TrendItemSchema(BaseModel):
    title: str
    source: str
    score: Optional[float] = None
    url: Optional[str] = None


class TrendResultSchema(BaseModel):
    keyword: str
    items: list[TrendItemSchema]
    total: int
    summary: str


class VelocitySchema(BaseModel):
    keyword: str
    score: float
    status: str
    article_count: int
    recommendation: str
    summary: str

    @classmethod
    def from_result(cls, r) -> "VelocitySchema":
        return cls(
            keyword=r.keyword,
            score=r.score,
            status=r.status,
            article_count=r.article_count,
            recommendation=r.recommendation,
            summary=f"{r.keyword}: {r.status} (velocity={r.score:.2f}, {r.article_count} articles)",
        )


class TopicAnalysisSchema(BaseModel):
    source: str
    topics: list[dict]
    dominant_topic: Optional[str]
    summary: str


__all__ = [
    "SentimentSchema",
    "TrendResultSchema",
    "TrendItemSchema",
    "VelocitySchema",
    "TopicAnalysisSchema",
]
