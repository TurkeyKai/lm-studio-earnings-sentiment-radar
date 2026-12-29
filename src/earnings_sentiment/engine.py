"""Loughran-McDonald Financial Lexicon & Local LM Studio Earnings Call Sentiment Radar."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Sequence

DEFAULT_LM_STUDIO_URL = "http://localhost:1234/v1"
_WORD_RE = re.compile(r"[a-zA-Z]+")

POSITIVE_LEXICON = {
    "beat", "exceeded", "record", "accelerating", "strong", "raised", "expanding",
    "resilient", "outperformed", "growth", "robust", "surplus", "momentum", "upgrade", "profitability",
}
NEGATIVE_LEXICON = {
    "miss", "headwind", "decline", "impairment", "litigation", "loss", "weakness",
    "contraction", "downgrade", "shortfall", "default", "restructuring", "pressure", "adverse", "uncertainty",
}
UNCERTAINTY_LEXICON = {
    "uncertain", "volatile", "volatility", "cautious", "unpredictable", "contingent", "depends", "risk", "risks",
}


@dataclass(frozen=True)
class EarningsTranscript:
    """Earnings call / management guidance excerpt for a single ticker."""

    ticker: str
    quarter: str
    transcript: str


@dataclass(frozen=True)
class SentimentAssessment:
    """Lexicon polarity, uncertainty index & local LM Studio structured risk-tone summary."""

    ticker: str
    quarter: str
    pos_hits: int
    neg_hits: int
    uncert_hits: int
    lexicon_score: float       # [-100, +100]
    uncertainty_pct: float
    tone_label: str            # CONSTRUCTIVE / MIXED / CAUTIOUS_NEGATIVE
    lm_studio_summary: str
    used_lm_studio: bool


def score_transcript(
    item: EarningsTranscript,
    use_lm_studio: bool = False,
    lm_studio_url: str = DEFAULT_LM_STUDIO_URL,
    model: str = "local-model",
    timeout: float = 20.0,
) -> SentimentAssessment:
    """Score financial polarity via Loughran-McDonald lexicon and optional LM Studio synthesis."""
    words = [w.lower() for w in _WORD_RE.findall(item.transcript)]
    if not words:
        raise ValueError("transcript must contain at least one word.")

    pos = sum(1 for w in words if w in POSITIVE_LEXICON)
    neg = sum(1 for w in words if w in NEGATIVE_LEXICON)
    unc = sum(1 for w in words if w in UNCERTAINTY_LEXICON)

    denom = max(1, pos + neg)
    score = round(((pos - neg) / denom) * 100.0, 1) if (pos + neg) > 0 else 0.0
    unc_pct = round((unc / len(words)) * 100.0, 2)
    tone = "CONSTRUCTIVE" if score >= 25.0 else ("CAUTIOUS_NEGATIVE" if score <= -25.0 else "MIXED")

    summary = f"[{tone}] Polarity={score:+.1f} (+{pos}/-{neg} financial lexicon hits, uncertainty={unc_pct:.1f}%)."
    used_live = False

    if use_lm_studio:
        body = json.dumps({
            "model": model,
            "temperature": 0.15,
            "max_tokens": 200,
            "messages": [
                {"role": "system", "content": "You are a Buy-Side Earnings Call Analyst. Extract guidance direction and top risk factor in 2 concise sentences (EN + brief CN)."},
                {"role": "user", "content": f"Ticker: {item.ticker} ({item.quarter})\nExcerpt: {item.transcript}"},
            ],
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{lm_studio_url.rstrip('/')}/chat/completions",
            data=body,
            headers={"Content-Type": "application/json", "Authorization": "Bearer lm-studio"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            txt = data["choices"][0]["message"]["content"].strip()
            if txt:
                summary = txt
                used_live = True
        except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
            pass

    return SentimentAssessment(
        ticker=item.ticker.upper(),
        quarter=item.quarter,
        pos_hits=pos,
        neg_hits=neg,
        uncert_hits=unc,
        lexicon_score=score,
        uncertainty_pct=unc_pct,
        tone_label=tone,
        lm_studio_summary=summary,
        used_lm_studio=used_live,
    )


def build_sample_transcripts() -> list[EarningsTranscript]:
    """Realistic 5-company earnings call excerpt batch."""
    return [
        EarningsTranscript("NVDA", "Q4", "Data center demand exceeded expectations with record revenue growth, expanding margins, robust profitability, and raised full-year guidance."),
        EarningsTranscript("MFC", "Q4", "Asia new business value achieved strong growth and resilient LICAT capital surplus, though management remains cautious regarding macro rate volatility."),
        EarningsTranscript("RY.TO", "Q4", "Wealth management outperformed with solid profitability, partially offset by modest credit loss pressure and uncertain housing conditions."),
        EarningsTranscript("AAL", "Q4", "Higher fuel headwind and capacity weakness caused a revenue miss, with management warning of margin pressure and volatile demand risks."),
        EarningsTranscript("RETL", "Q4", "Store traffic contraction, inventory impairment, litigation restructuring, and adverse liquidity shortfall forced a full-year guidance downgrade."),
    ]


def scan_transcripts(
    items: Sequence[EarningsTranscript],
    use_lm_studio: bool = False,
    lm_studio_url: str = DEFAULT_LM_STUDIO_URL,
    model: str = "local-model",
) -> list[SentimentAssessment]:
    """Score and rank transcripts from most constructive to most cautious."""
    res = [score_transcript(it, use_lm_studio=use_lm_studio, lm_studio_url=lm_studio_url, model=model) for it in items]
    res.sort(key=lambda r: -r.lexicon_score)
    return res
