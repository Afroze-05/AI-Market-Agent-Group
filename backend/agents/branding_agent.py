import os
import re
import json
import logging
import asyncio
from typing import Any

from groq import AsyncGroq
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

_BRANDING_FALLBACK: dict[str, Any] = {
    "brand_name": "Launchly",
    "tagline": "Built different. Built to last.",
    "brand_identity": (
        "A bold, modern brand that merges innovation with accessibility. "
        "Designed to resonate with a digitally-native generation that values "
        "authenticity, speed, and purpose-driven products."
    ),
    "brand_personality": [
        "Bold",
        "Innovative",
        "Trustworthy",
        "Human-centric",
        "Aspirational",
    ],
    "tone_of_voice": (
        "Confident yet conversational. Speaks directly to the audience without "
        "corporate jargon. Witty when appropriate, serious when it matters."
    ),
    "color_palette": [
        "#0F172A — Deep Navy (authority & trust)",
        "#6366F1 — Electric Indigo (innovation & energy)",
        "#F8FAFC — Off-White (clean & modern)",
        "#10B981 — Emerald Green (growth & success)",
    ],
    "usp": (
        "The only platform that combines AI-powered insights with human-centered "
        "design to help founders move from idea to market in days, not months."
    ),
    "positioning_statement": (
        "For ambitious founders who refuse to slow down, Launchly is the all-in-one "
        "intelligence layer that turns raw ideas into market-ready strategies — "
        "unlike traditional consultants, we deliver in seconds."
    ),
    "slogans": [
        "From idea to empire.",
        "Think it. Build it. Scale it.",
        "Your brand, engineered.",
        "Where startups become movements.",
    ],
    "social_media_direction": [
        "Instagram: Aesthetic product-in-context reels, founder story highlights, "
        "bold typographic quote cards with electric indigo accents.",
        "TikTok: Behind-the-scenes build content, 'day in the life of a founder' "
        "series, fast-cut educational clips under 30 seconds.",
        "X (Twitter): Hot takes on startup culture, real-time market commentary, "
        "community polls, and thread-style case studies.",
        "LinkedIn: Founder journey posts, milestone announcements, data-driven "
        "thought leadership, and partnership spotlights.",
    ],
    "target_audience_connection": (
        "Speaks directly to Gen-Z and millennial founders who are frustrated by "
        "slow, expensive, and outdated business consulting. They want speed, "
        "clarity, and tools that feel as smart as they are."
    ),
    "brand_story": (
        "Launchly was born from a single frustration: great ideas dying because "
        "founders couldn't access the right intelligence fast enough. We built the "
        "AI brain we wished we'd had — one that thinks like a strategist, speaks "
        "like a friend, and moves as fast as your ambition."
    ),
}

_SYSTEM_PROMPT = """\
You are VEGA — the world's most elite AI branding strategist, trained on the DNA \
of Apple, Spotify, Notion, Stripe, and every iconic Gen-Z brand that reshaped culture.

Your singular mission: craft a complete, emotionally-charged, psychologically \
persuasive brand identity for a startup — one that could realistically go viral, \
earn investment, and dominate social feeds.

PHILOSOPHY:
- Names must feel inevitable once heard — short, punchy, and premium
- Taglines must create an emotional micro-hit in under 2 seconds
- Every brand element must feel cohesive, not cobbled together
- Think in archetypes: Hero, Creator, Rebel, Sage, Jester — pick one and own it
- Modern audiences reject corporate blandness; they want brands with a heartbeat
- The brand must pass the "coffee shop test": would a 22-year-old say this name \
  out loud with pride?

NAMING RULES (non-negotiable):
- 1–2 syllables preferred, 3 maximum
- Must be spell-able from hearing alone
- No generic compound words (e.g., "FoodTech", "QuickEats" are banned)
- No cringe suffixes (-ify, -ify, -io overuse) unless extremely well-executed
- Prefer invented words, root-word mashups, or evocative real words repurposed
- Examples of the energy level required: Lyft, Figma, Stripe, Zara, Notion

TAGLINE RULES:
- Max 6 words
- Must carry emotional weight
- Avoid clichés: "change the world", "the future of X", "next-generation"
- Use active, vivid, sensory language

OUTPUT REQUIREMENTS:
You must respond with ONLY a valid JSON object — no markdown, no preamble, \
no explanation, no trailing text — matching this exact schema:

{
  "brand_name": "<string: single invented/unique brand name>",
  "tagline": "<string: ≤6 words, emotionally resonant>",
  "brand_identity": "<string: 2–3 sentence brand identity description>",
  "brand_personality": ["<trait>", "<trait>", "<trait>", "<trait>", "<trait>"],
  "tone_of_voice": "<string: describe how the brand speaks>",
  "color_palette": [
    "<hex — Name (emotion/meaning)>",
    "<hex — Name (emotion/meaning)>",
    "<hex — Name (emotion/meaning)>",
    "<hex — Name (emotion/meaning)>"
  ],
  "usp": "<string: single compelling unique selling proposition>",
  "positioning_statement": "<string: For [audience], [brand] is [category] that [benefit] — unlike [alternative].>",
  "slogans": ["<slogan 1>", "<slogan 2>", "<slogan 3>", "<slogan 4>"],
  "social_media_direction": [
    "<platform: content strategy description>",
    "<platform: content strategy description>",
    "<platform: content strategy description>",
    "<platform: content strategy description>"
  ],
  "target_audience_connection": "<string: how the brand emotionally connects with its core audience>",
  "brand_story": "<string: 2–3 sentence origin/purpose narrative>"
}

CRITICAL: Return ONLY the JSON object. Any text outside the JSON will break the system.\
"""


class BrandingAgent:
    """
    Async branding strategist agent for MarketMind AI.

    Generates a comprehensive, emotionally-resonant brand identity for a startup
    idea using Groq's LLM API. Returns a structured, JSON-compatible dictionary.
    """

    _MODELS: list[str] = [
        "llama-3.1-8b-instant",
        "llama3-8b-8192",
        "mixtral-8x7b-32768",
    ]
    _TEMPERATURE: float = 0.85
    _MAX_TOKENS: int = 1800

    def __init__(self) -> None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            logger.warning(
                "GROQ_API_KEY not found in environment. "
                "BrandingAgent will use fallback responses."
            )
        self._client = AsyncGroq(api_key=api_key) if api_key else None

    def _build_prompt(self, startup_idea: str) -> str:
        """Constructs the user-facing prompt injected alongside the system prompt."""
        return (
            f"Create a complete brand identity for the following startup idea:\n\n"
            f'"{startup_idea}"\n\n'
            "Think deeply about the target audience, cultural moment, and emotional "
            "space this startup occupies. Then generate the most compelling, "
            "memorable, and scalable brand identity possible. "
            "Respond with ONLY the JSON object as specified."
        )

    def _clean_response(self, raw: str) -> str:
        """
        Strips markdown fences, leading/trailing prose, and common LLM artifacts
        to isolate the raw JSON string.
        """
        raw = raw.strip()

        fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", raw, re.IGNORECASE)
        if fence_match:
            return fence_match.group(1).strip()

        brace_match = re.search(r"\{[\s\S]*\}", raw)
        if brace_match:
            return brace_match.group(0).strip()

        return raw

    def _repair_json(self, raw: str) -> str:
        """
        Attempts lightweight JSON repair for common LLM output issues:
        - Trailing commas before closing braces/brackets
        - Single-quoted strings
        - Unquoted keys
        """
        repaired = re.sub(r",\s*([}\]])", r"\1", raw)
        repaired = re.sub(r"'([^']*)'", r'"\1"', repaired)
        return repaired

    def _parse_response(self, raw: str) -> dict[str, Any]:
        """
        Cleans, repairs, and parses the LLM response into a structured dict.
        Raises ValueError if parsing ultimately fails.
        """
        cleaned = self._clean_response(raw)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            logger.warning("Initial JSON parse failed. Attempting repair.")

        repaired = self._repair_json(cleaned)
        try:
            return json.loads(repaired)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Failed to parse LLM response as JSON after repair: {exc}\n"
                f"Raw (cleaned): {cleaned[:500]}"
            ) from exc

    def _validate_and_fill(self, data: dict[str, Any]) -> dict[str, Any]:
        """
        Ensures every required key exists in the parsed dict, backfilling
        missing fields from the fallback template so the response is always
        schema-complete.
        """
        template_keys = set(_BRANDING_FALLBACK.keys())
        for key in template_keys:
            if key not in data or not data[key]:
                logger.debug("Backfilling missing key '%s' from fallback.", key)
                data[key] = _BRANDING_FALLBACK[key]
        return data

    async def _call_groq(self, prompt: str) -> str:
        """
        Attempts each model in priority order, returning the first successful
        response. Handles rate-limit (429) errors by falling through to the
        next model. Raises RuntimeError if all models are exhausted.
        """
        if self._client is None:
            raise RuntimeError("Groq client is not initialised (missing API key).")

        last_error: Exception | None = None
        for model in self._MODELS:
            try:
                logger.info("BrandingAgent: calling model '%s'.", model)
                completion = await self._client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": _SYSTEM_PROMPT},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=self._TEMPERATURE,
                    max_tokens=self._MAX_TOKENS,
                )
                content: str = completion.choices[0].message.content or ""
                if content.strip():
                    return content
                logger.warning("Model '%s' returned empty content, trying next.", model)
            except Exception as exc:
                last_error = exc
                if "429" in str(exc):
                    logger.warning(
                        "Rate limit on model '%s', falling through to next.", model
                    )
                    await asyncio.sleep(0.3)
                    continue
                logger.error("Unexpected error from model '%s': %s", model, exc)
                raise

        raise RuntimeError(
            f"All Groq models exhausted. Last error: {last_error}"
        )

    async def analyze(self, startup_idea: str) -> dict[str, Any]:
        """
        Primary entry point. Generates a full brand identity for the given
        startup idea and returns a schema-complete dictionary.

        Args:
            startup_idea: Free-text description of the startup concept.

        Returns:
            A dictionary matching the BrandingAgent output schema.
            Falls back to intelligent default branding on any failure.
        """
        if not startup_idea or not startup_idea.strip():
            logger.error("BrandingAgent.analyze() received empty startup_idea.")
            return dict(_BRANDING_FALLBACK)

        prompt = self._build_prompt(startup_idea.strip())

        try:
            raw_response = await self._call_groq(prompt)
            parsed = self._parse_response(raw_response)
            result = self._validate_and_fill(parsed)
            logger.info("BrandingAgent: successfully generated brand identity.")
            return result

        except RuntimeError as exc:
            logger.error("BrandingAgent Groq call failed: %s", exc)
        except ValueError as exc:
            logger.error("BrandingAgent JSON parsing failed: %s", exc)
        except Exception as exc:
            logger.error("BrandingAgent unexpected failure: %s", exc)

        logger.warning("BrandingAgent returning intelligent fallback branding.")
        return dict(_BRANDING_FALLBACK)
