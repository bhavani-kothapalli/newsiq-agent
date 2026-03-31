"""
NewsIQ MCP Server
Exposes live news fetching tools via Model Context Protocol (MCP).
The ADK agent connects to this server as an MCP client.
"""

import json
import os
import urllib.request
import urllib.parse
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("newsiq-mcp-server")

NEWS_API_KEY = os.environ.get("NEWS_API_KEY", "")
NEWS_BASE_URL = "https://newsapi.org/v2"


def _fetch(url: str) -> dict:
    """Helper to make a GET request and return parsed JSON."""
    req = urllib.request.Request(url, headers={"User-Agent": "NewsIQ-MCP-Agent/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())


@mcp.tool()
def get_top_headlines(topic: str, country: str = "us", max_results: int = 5) -> str:
    """
    Fetches the latest top news headlines for a given topic.

    Args:
        topic: The topic or keyword to search news for (e.g. 'AI', 'climate', 'cricket').
        country: Two-letter country code for news source (default: 'us').
        max_results: Number of headlines to return (default: 5, max: 10).

    Returns:
        A formatted string of headlines with source and description.
    """
    if not NEWS_API_KEY:
        return "Error: NEWS_API_KEY environment variable is not set."

    max_results = min(max_results, 10)
    params = urllib.parse.urlencode({
        "q": topic,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": max_results,
        "apiKey": NEWS_API_KEY,
    })
    url = f"{NEWS_BASE_URL}/everything?{params}"

    try:
        data = _fetch(url)
        articles = data.get("articles", [])
        if not articles:
            return f"No news articles found for topic: '{topic}'"

        result = f"Latest news headlines for '{topic}' ({len(articles)} results):\n\n"
        for i, article in enumerate(articles, 1):
            title       = article.get("title", "No title")
            source      = article.get("source", {}).get("name", "Unknown source")
            description = article.get("description", "No description available.")
            published   = article.get("publishedAt", "")[:10]
            result += f"{i}. [{source}] {title}\n"
            result += f"   Date: {published}\n"
            result += f"   Summary: {description}\n\n"
        return result

    except Exception as e:
        return f"Error fetching news for '{topic}': {str(e)}"


@mcp.tool()
def get_news_by_category(category: str, country: str = "us") -> str:
    """
    Fetches top news headlines by category (e.g. technology, business, health).

    Args:
        category: News category — one of: business, entertainment, health,
                  science, sports, technology, general.
        country: Two-letter country code (default: 'us').

    Returns:
        A formatted string of top headlines in that category.
    """
    if not NEWS_API_KEY:
        return "Error: NEWS_API_KEY environment variable is not set."

    valid_categories = ["business", "entertainment", "health", "science", "sports", "technology", "general"]
    category = category.lower()
    if category not in valid_categories:
        return f"Invalid category '{category}'. Choose from: {', '.join(valid_categories)}"

    params = urllib.parse.urlencode({
        "category": category,
        "country": country,
        "pageSize": 5,
        "apiKey": NEWS_API_KEY,
    })
    url = f"{NEWS_BASE_URL}/top-headlines?{params}"

    try:
        data = _fetch(url)
        articles = data.get("articles", [])
        if not articles:
            return f"No headlines found for category: '{category}'"

        result = f"Top {category.title()} headlines:\n\n"
        for i, article in enumerate(articles, 1):
            title       = article.get("title", "No title")
            source      = article.get("source", {}).get("name", "Unknown source")
            description = article.get("description", "No description available.")
            published   = article.get("publishedAt", "")[:10]
            result += f"{i}. [{source}] {title}\n"
            result += f"   Date: {published}\n"
            result += f"   Summary: {description}\n\n"
        return result

    except Exception as e:
        return f"Error fetching {category} news: {str(e)}"


@mcp.tool()
def get_news_sources(category: str = "technology") -> str:
    """
    Returns a list of top news sources available for a given category.

    Args:
        category: Category to filter sources by (default: 'technology').

    Returns:
        A formatted list of news sources with descriptions.
    """
    if not NEWS_API_KEY:
        return "Error: NEWS_API_KEY environment variable is not set."

    params = urllib.parse.urlencode({
        "category": category,
        "language": "en",
        "apiKey": NEWS_API_KEY,
    })
    url = f"{NEWS_BASE_URL}/top-headlines/sources?{params}"

    try:
        data = _fetch(url)
        sources = data.get("sources", [])
        if not sources:
            return f"No sources found for category: '{category}'"

        result = f"Top news sources for '{category}':\n\n"
        for src in sources[:6]:
            name        = src.get("name", "Unknown")
            description = src.get("description", "")
            country     = src.get("country", "").upper()
            result += f"• {name} ({country})\n  {description}\n\n"
        return result

    except Exception as e:
        return f"Error fetching sources: {str(e)}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
