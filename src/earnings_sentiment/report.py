"""Warm editorial HTML & inline SVG dashboard for LM Studio Earnings Sentiment Radar."""

from __future__ import annotations

from html import escape
from pathlib import Path
from typing import Sequence

from .engine import SentimentAssessment


def render_sentiment_report_html(results: Sequence[SentimentAssessment], output_path: str | Path | None = None) -> str:
    """Render warm editorial HTML with diverging polarity bar SVG & transcript summary table."""
    svg_h = 44 + len(results) * 34 + 12
    mid_x = 430.0
    bars = []
    for idx, r in enumerate(results):
        y = 36 + idx * 34
        bw = (abs(r.lexicon_score) / 100.0) * 280.0
        x = mid_x if r.lexicon_score >= 0 else mid_x - bw
        col = "#15803d" if r.lexicon_score >= 25 else ("#b91c1c" if r.lexicon_score <= -25 else "#d97706")
        bars.append(
            f'<text x="16" y="{y + 16}" font-size="12" font-weight="700" fill="#431407">{escape(r.ticker)}</text>'
            f'<rect x="{x:.1f}" y="{y + 3}" width="{max(4.0, bw):.1f}" height="18" rx="5" fill="{col}" opacity="0.88"/>'
            f'<text x="{(x + bw + 8) if r.lexicon_score >= 0 else (x - 8):.1f}" y="{y + 16}" text-anchor="{"start" if r.lexicon_score >= 0 else "end"}" font-size="11" fill="#7c2d12">{r.lexicon_score:+.1f} ({r.tone_label})</text>'
        )
    svg = (
        f'<svg viewBox="0 0 860 {svg_h}" style="width:100%;height:auto;display:block;background:#fffdf9;border:1px solid #f0dfd0;border-radius:12px">'
        f'<text x="16" y="20" font-size="13" font-weight="700" fill="#7c2d12">Earnings Call Financial Sentiment Polarity (-100 to +100)</text>'
        f'<line x1="{mid_x}" y1="30" x2="{mid_x}" y2="{svg_h - 8}" stroke="#a88b76" stroke-dasharray="4 4"/>'
        + "".join(bars)
        + "</svg>"
    )

    rows = "\n".join(
        f"<tr><td><b>{escape(r.ticker)}</b> ({escape(r.quarter)})</td><td>{r.lexicon_score:+.1f}</td>"
        f"<td>+{r.pos_hits} / -{r.neg_hits}</td><td>{r.uncertainty_pct:.1f}%</td>"
        f"<td><b>{r.tone_label}</b></td><td style='font-size:12px'>{escape(r.lm_studio_summary)}</td></tr>"
        for r in results
    )
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>LM Studio Earnings Call Sentiment &amp; Risk-Tone Radar</title>
<style>
body{{margin:0;padding:28px;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
background:linear-gradient(155deg,#fdfaf5 0%,#fff4e6 55%,#fae8d0 100%);color:#3d2b1f}}
.wrap{{max-width:1000px;margin:0 auto}}.card{{background:#fffcf8;border:1px solid #efd8c2;border-radius:16px;
padding:20px 22px;margin-bottom:18px;box-shadow:0 8px 24px rgba(124,45,18,.06)}}
h1{{margin:0 0 6px;color:#7c2d12;font-size:26px}}.sub{{color:#785a46;font-size:14px;margin:0 0 14px}}
table{{width:100%;border-collapse:collapse;font-size:13px}}th,td{{text-align:left;padding:9px 8px;border-bottom:1px solid #f2e1d0;vertical-align:top}}
th{{color:#9a3412;font-size:11px;text-transform:uppercase;letter-spacing:.05em}}
</style></head><body><div class="wrap">
<div class="card">
  <h1>LM Studio Earnings Call Sentiment &amp; Risk-Tone Radar</h1>
  <p class="sub">Loughran-McDonald Financial Lexicon + Local LM Studio (`localhost:1234/v1`) Guidance Extractor · <b>lm-studio-earnings-sentiment-radar</b></p>
  {svg}
</div>
<div class="card">
  <h2 style="margin:0 0 10px;font-size:16px;color:#7c2d12">Ranked Earnings Call Tone &amp; Local AI Guidance Summary</h2>
  <table><thead><tr><th>Ticker</th><th>Score</th><th>Pos/Neg</th><th>Uncertainty</th><th>Tone</th><th>Analyst Summary</th></tr></thead>
  <tbody>{rows}</tbody></table>
</div></div></body></html>"""

    if output_path is not None:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(html, encoding="utf-8")
    return html
