"""Unit tests for LM Studio Earnings Call Sentiment & Risk-Tone Radar."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import urllib.error

from earnings_sentiment import (
    EarningsTranscript,
    build_sample_transcripts,
    render_sentiment_report_html,
    scan_transcripts,
    score_transcript,
)


class TestEarningsSentimentRadar(unittest.TestCase):
    def test_bullish_transcript_scores_constructive(self) -> None:
        t = EarningsTranscript("NVDA", "Q4", "Record growth, exceeded expectations, expanding profitability and raised guidance.")
        r = score_transcript(t)
        self.assertEqual(r.tone_label, "CONSTRUCTIVE")
        self.assertGreater(r.lexicon_score, 50.0)

    def test_bearish_transcript_scores_cautious_negative(self) -> None:
        t = EarningsTranscript("RETL", "Q4", "Revenue miss, impairment, litigation, loss, contraction and downgrade.")
        r = score_transcript(t)
        self.assertEqual(r.tone_label, "CAUTIOUS_NEGATIVE")
        self.assertLess(r.lexicon_score, -50.0)

    def test_empty_transcript_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            score_transcript(EarningsTranscript("EMPTY", "Q4", "   "))

    def test_scan_transcripts_ranks_highest_polarity_first(self) -> None:
        res = scan_transcripts(build_sample_transcripts())
        self.assertGreater(res[0].lexicon_score, res[-1].lexicon_score)
        self.assertEqual(res[0].ticker, "NVDA")

    def test_lm_studio_live_mock_and_offline_fallback(self) -> None:
        t = build_sample_transcripts()[1]
        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
            off = score_transcript(t, use_lm_studio=True)
        self.assertFalse(off.used_lm_studio)
        self.assertIn("CONSTRUCTIVE", off.lm_studio_summary)

        class _Resp(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return None

        payload = json.dumps({"choices": [{"message": {"content": "Asia NBV strong; monitor rate volatility."}}]}).encode()
        with patch("urllib.request.urlopen", return_value=_Resp(payload)):
            live = score_transcript(t, use_lm_studio=True, model="qwen2.5-7b")
        self.assertTrue(live.used_lm_studio)
        self.assertIn("Asia NBV", live.lm_studio_summary)

    def test_warm_svg_sentiment_report_generation(self) -> None:
        res = scan_transcripts(build_sample_transcripts())
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "sent.html"
            html = render_sentiment_report_html(res, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", html)
            self.assertIn("NVDA", html)


if __name__ == "__main__":
    unittest.main()
