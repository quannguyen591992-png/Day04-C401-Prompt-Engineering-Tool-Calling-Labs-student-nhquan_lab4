from __future__ import annotations

from typing import Any
from urllib.parse import urlparse


HIGH_TRUST_SUFFIXES = (".gov", ".edu")
MEDIUM_TRUST_SUFFIXES = (".org",)
KNOWN_RESEARCH_DOMAINS = {
    "arxiv.org",
    "openai.com",
    "anthropic.com",
    "deepmind.google",
    "research.google",
    "microsoft.com",
    "nature.com",
    "science.org",
    "aclanthology.org",
    "proceedings.neurips.cc",
}
SOCIAL_OR_FORUM_DOMAINS = {
    "x.com",
    "twitter.com",
    "facebook.com",
    "instagram.com",
    "tiktok.com",
    "reddit.com",
    "threads.net",
    "medium.com",
    "substack.com",
}


def _domain(url: str) -> str:
    parsed = urlparse(url if "://" in url else f"https://{url}")
    return parsed.netloc.lower().removeprefix("www.")


def _score_domain(domain: str, purpose: str) -> tuple[str, str, bool]:
    if not domain:
        return "high", "URL is missing a valid domain.", False

    if domain in SOCIAL_OR_FORUM_DOMAINS or any(domain.endswith(f".{item}") for item in SOCIAL_OR_FORUM_DOMAINS):
        return "high", "Social/forum sources are useful leads but weak standalone evidence.", False

    if domain.endswith(HIGH_TRUST_SUFFIXES):
        return "low", "Government or university domain is generally citation-ready for factual research.", True

    if domain in KNOWN_RESEARCH_DOMAINS or any(domain.endswith(f".{item}") for item in KNOWN_RESEARCH_DOMAINS):
        return "low", "Known research or primary organization domain.", True

    if domain.endswith(MEDIUM_TRUST_SUFFIXES):
        return "medium", "Organization domain may be useful, but confirm authorship and evidence.", purpose != "policy"

    return "medium", "General web domain; verify authorship, date, and corroborating sources before citing.", False


def assess_source_quality(
    urls: list[str] | None = None,
    claim: str = "",
    purpose: str = "research",
) -> dict[str, Any]:
    urls = urls or []
    purpose = (purpose or "research").strip().lower()
    results: list[dict[str, Any]] = []

    for url in urls:
        domain = _domain(url)
        risk_level, reason, citation_ready = _score_domain(domain, purpose)
        results.append({
            "url": url,
            "domain": domain,
            "risk_level": risk_level,
            "reason": reason,
            "citation_ready": citation_ready,
        })

    risk_rank = {"low": 0, "medium": 1, "high": 2}
    overall_risk = "high" if not results else max((item["risk_level"] for item in results), key=lambda value: risk_rank[value])
    citation_ready = bool(results) and all(item["citation_ready"] for item in results)

    return {
        "tool": "source_quality",
        "claim": claim,
        "purpose": purpose,
        "results": results,
        "overall_risk": overall_risk,
        "citation_ready": citation_ready,
        "notes": "Heuristic URL/domain assessment only; fetch and corroborate important claims before final use.",
    }
