import sys
import os

# Ensure backend/ is on the path so sibling modules resolve correctly
_backend_dir = os.path.dirname(os.path.dirname(__file__))
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from services import groq_call, tavily_search


def market_agent(startup_idea: str) -> str:
    """Analyzes market demand, trends, and opportunities."""
    search_context = tavily_search(f"market trends and demand for {startup_idea}")
    prompt = f"""
    Analyze the market for: '{startup_idea}'

    Search context from Tavily: {search_context}

    Provide 4-5 concise bullet points covering:
    - Market Demand (Current status and size)
    - Key Trends (What's changing in this space)
    - Growth Opportunities (Where to expand)

    RULES: Use bullet points only. No huge paragraphs. Keep it professional and strategic. Highlight key insights.
    """
    return groq_call(prompt)


def competitor_agent(startup_idea: str) -> str:
    """Analyzes competitors, market gaps, and weaknesses."""
    search_context = tavily_search(f"top competitors for {startup_idea}")
    prompt = f"""
    Analyze the competition for: '{startup_idea}'

    Search context from Tavily: {search_context}

    Provide 4-5 concise bullet points covering:
    - Top direct & indirect competitors
    - Market Gaps (What are they missing?)
    - Competitor Weaknesses (Where we can win)

    RULES: Use bullet points only. Highlight competitor names. No long paragraphs.
    """
    return groq_call(prompt)


def psychology_agent(startup_idea: str) -> str:
    """Analyzes customer thinking, buying behavior, and emotional triggers."""
    prompt = f"""
    Analyze customer psychology for: '{startup_idea}'

    Provide 4-5 concise bullet points covering:
    - Target Persona (Who are they?)
    - Buying Behavior & Emotional Triggers
    - Pain Points solved

    RULES: Use bullet points only. Highlight emotional triggers. No long paragraphs.
    """
    return groq_call(prompt)


def risk_agent(startup_idea: str) -> str:
    """Analyzes startup risks, failure reasons, and market saturation."""
    prompt = f"""
    Analyze the risks for: '{startup_idea}'

    Provide 4-5 concise bullet points covering:
    - Top 3 critical risks
    - Market saturation & failure reasons
    - Mitigation strategies

    RULES: Use bullet points only. Be direct and realistic. Highlight warnings.
    """
    return groq_call(prompt)


def branding_agent(startup_idea: str) -> str:
    """Generates brand name, tagline, and brand identity."""
    prompt = f"""
    Create branding for: '{startup_idea}'

    Provide 4-5 concise bullet points covering:
    - 3 Premium Brand Names with taglines
    - Brand Vibe & Identity (Color, Voice)
    - Visual Concept for logo

    RULES: Use bullet points only. Be creative and modern.
    """
    return groq_call(prompt)


def growth_agent(startup_idea: str) -> str:
    """Analyzes growth strategy and scaling."""
    prompt = f"""
    Provide a growth strategy for: '{startup_idea}'

    Provide 4-5 concise bullet points covering:
    - Early Adopter Strategy
    - Scaling Plan
    - Marketing Channels

    RULES: Use bullet points only. Focus on actionable growth.
    """
    return groq_call(prompt)


def workflow_agent(startup_idea: str) -> str:
    """Generates a step-by-step business workflow."""
    prompt = f"""
    Create a 7-step business workflow for: '{startup_idea}'

    Provide exactly 7 steps.
    Format: Step 1: Description, Step 2: Description, etc.
    RULES: Keep each step one sentence only.
    """
    return groq_call(prompt)


def references_agent(startup_idea: str) -> str:
    """Suggests real reference platforms and search terms."""
    prompt = f"""
    Suggest actual search references for: '{startup_idea}'

    Provide exactly 4-5 items in this format:
    - [Google Trends] Search for "term"
    - [YouTube] Watch "marketing strategy for term"
    - [Instagram] Follow "#hashtag" for branding
    - [Competitor] Check out "competitor name" or similar

    RULES: Be specific to the idea. Use bullet points.
    """
    return groq_call(prompt)


from .branding_agent import BrandingAgent

__all__ = [
    "market_agent",
    "competitor_agent",
    "psychology_agent",
    "risk_agent",
    "branding_agent",
    "growth_agent",
    "workflow_agent",
    "references_agent",
    "BrandingAgent",
]
