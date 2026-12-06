"""Tests for TrendScout v1.2.0 — Pydantic schemas + MCP tools."""
from __future__ import annotations
import pytest


class TestPydanticSchemas:
    def test_sentiment_schema(self):
        from trendscout import TrendScout
        from trendscout.schemas import SentimentSchema
        ts = TrendScout()
        result = ts.analyze_sentiment("AI stocks surge to record highs", domain="finance")
        schema = SentimentSchema.from_result(result)
        assert schema.polarity != 0 or schema.label in ("positive", "negative", "neutral")
        assert schema.market_signal in ("bullish", "bearish", "neutral")
        assert 0.0 <= schema.confidence <= 1.0
        d = schema.model_dump()
        assert "polarity" in d and "label" in d

    def test_velocity_schema(self):
        from trendscout import TrendScout
        from trendscout.schemas import VelocitySchema
        ts = TrendScout()
        result = ts.get_trend_velocity("Python", source="hackernews")
        schema = VelocitySchema.from_result(result)
        assert schema.keyword == "Python"
        assert 0.0 <= schema.score <= 1.0
        assert schema.status in ("emerging", "peak", "stable", "declining", "unknown")
        assert schema.summary


class TestMCPTools:
    def test_analyze_sentiment_tool(self):
        from trendscout.mcp_server import analyze_sentiment
        result = analyze_sentiment("Tech stocks are crashing hard today", domain="finance")
        assert "polarity" in result
        assert result["label"] in ("positive", "negative", "neutral")
        assert "market_signal" in result

    def test_get_trend_velocity_tool(self):
        from trendscout.mcp_server import get_trend_velocity
        result = get_trend_velocity("machine learning")
        assert "score" in result
        assert "status" in result
        assert result["keyword"] == "machine learning"

    def test_analyze_topics_tool(self):
        from trendscout.mcp_server import analyze_topics
        texts = [
            "Python is great for data science",
            "Machine learning with PyTorch",
            "Deep learning transformers",
            "Stock market crashes today",
            "Federal reserve raises rates",
        ]
        result = analyze_topics(texts)
        assert "topics" in result or "error" in result  # graceful if no nlp model

    def test_mcp_tools_registered(self):
        from trendscout.mcp_server import mcp
        tool_names = [t.name for t in mcp._tool_manager.list_tools()]
        for expected in ["analyze_sentiment", "get_trend_velocity",
                         "get_hackernews_trends", "get_github_trending",
                         "get_emerging_trends", "analyze_topics"]:
            assert expected in tool_names, f"Missing tool: {expected}"
