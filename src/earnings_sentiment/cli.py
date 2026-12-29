"""CLI entrypoint for LM Studio Earnings Call Sentiment Radar."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import DEFAULT_LM_STUDIO_URL, build_sample_transcripts, scan_transcripts
from .report import render_sentiment_report_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="earnings-radar", description="Zero-dependency LM Studio Earnings Call Sentiment Radar.")
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO_URL)
    parser.add_argument("--model", default="local-model")
    parser.add_argument("--report", default=None)
    args = parser.parse_args(argv)

    res = scan_transcripts(build_sample_transcripts(), use_lm_studio=args.lm_studio, lm_studio_url=args.lm_studio_url, model=args.model)
    print(f"=== Earnings Call Sentiment Radar ({len(res)} transcripts) ===")
    for r in res:
        print(f"  {r.ticker:6s} | Score={r.lexicon_score:+6.1f} | Uncert={r.uncertainty_pct:4.1f}% | {r.tone_label:17s} | {r.lm_studio_summary[:65]}")
    if args.report:
        render_sentiment_report_html(res, args.report)
        print(f"Saved HTML report to {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
