"""FastMCP server for TrendScout — exposes trend intelligence to LLM agents."""
from __future__ import annotations

from typing import Optional

from mcp.server.fastmcp import FastMCP

from . import TrendScout, __version__
from .schemas import SentimentSchema, TrendResultSchema, TrendItemSchema, VelocitySchema

mcp = FastMCP(
    "TrendScout",
    instructions=(
        f"TrendScout v{__version__} — real-time trend intelligence. "
        "Tools: analyze sentiment, discover HackerNews trends, measure trend velocity, "
        "get GitHub trending repos, analyze topic clusters."
    ),
)

_ts = TrendScout()


@mcp.tool()
def analyze_sentiment(text: str, domain: str = "general") -> dict:
    """
    Analyze sentiment of text with market signal detection.

    Args:
        text: Text to analyze
        domain: 'general' | 'finance' | 'tech' | 'crypto'

    Returns:
        SentimentSchema with polarity, label, market_signal, confidence
    """
    try:
        result = _ts.analyze_sentiment(text, domain=domain)
        return SentimentSchema.from_result(result).model_dump()
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def get_hackernews_trends(topic: str = "AI", limit: int = 10) -> dict:
    """
    Get trending HackerNews stories for a topic.

    Args:
        topic: Topic to search for (e.g. "AI", "Python", "LLM")
        limit: Max stories to return (default 10)

    Returns:
        TrendResultSchema with trending stories
    """
    try:
        df = _ts.get_hackernews_trends(topic, limit=limit)
        items = []
        for _, row in df.iterrows():
            items.append(TrendItemSchema(
                title=str(row.get("title", "")),
                source="hackernews",
                score=float(row["score"]) if "score" in df.columns and row.get("score") == row.get("score") else None,
                url=str(row.get("url", "")) if row.get("url") else None,
            ).model_dump())
        return TrendResultSchema(
            keyword=topic,
            items=items,
            total=len(items),
            summary=f"Found {len(items)} HN stories about '{topic}'",
        ).model_dump()
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def get_trend_velocity(keyword: str, source: str = "hackernews") -> dict:
    """
    Measure trend momentum for a keyword — is it emerging, peaking, or declining?

    Args:
        keyword: Trend keyword to measure
        source: 'hackernews' | 'rss'

    Returns:
        VelocitySchema with score, status (emerging/peak/stable/declining), recommendation
    """
    try:
        result = _ts.get_trend_velocity(keyword, source=source)
        return VelocitySchema.from_result(result).model_dump()
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def get_github_trending(language: str = "", since: str = "daily", limit: int = 10) -> dict:
    """
    Get trending GitHub repositories.

    Args:
        language: Programming language filter (empty = all languages)
        since: 'daily' | 'weekly' | 'monthly'
        limit: Max repos to return

    Returns:
        Dict with trending repos list
    """
    try:
        df = _ts.get_github_trending(language=language, since=since, limit=limit)
        repos = []
        for _, row in df.iterrows():
            repos.append({
                "name": str(row.get("name", "")),
                "description": str(row.get("description", "")),
                "language": str(row.get("language", "")),
                "stars": int(row["stars"]) if "stars" in df.columns else 0,
                "url": str(row.get("url", "")),
            })
        return {"repos": repos, "total": len(repos), "since": since}
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def get_emerging_trends(domain: str = "general", limit: int = 5) -> dict:
    """
    Discover emerging cross-source trends in a domain.

    Args:
        domain: 'general' | 'finance' | 'tech' | 'health' | 'science'
        limit: Max trends to return

    Returns:
        Dict with emerging trend keywords and signals
    """
    try:
        df = _ts.get_emerging_trends(domain=domain, limit=limit)
        trends = df.to_dict("records") if not df.empty else []
        return {"domain": domain, "trends": trends, "total": len(trends)}
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def analyze_topics(texts: list[str], source: str = "mixed") -> dict:
    """
    Cluster a list of texts into dominant topics.

    Args:
        texts: List of text strings to analyze
        source: Label for the source (e.g. 'twitter', 'news')

    Returns:
        Topic clusters with dominant topic
    """
    try:
        import pandas as pd
        df = pd.DataFrame({"text": texts})
        result = _ts.analyze_topics(df, text_col="text", source=source)
        topics = result.to_dict("records") if not result.empty else []
        dominant = topics[0].get("topic") if topics else None
        return {
            "source": source,
            "topics": topics[:10],
            "dominant_topic": dominant,
            "summary": f"Top topic: {dominant}" if dominant else "No dominant topic found",
        }
    except Exception as exc:
        return {"error": str(exc)}


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
