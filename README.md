# LM Studio Earnings Call Sentiment & Risk-Tone Radar

[![CI](https://github.com/TurkeyKai/lm-studio-earnings-sentiment-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/lm-studio-earnings-sentiment-radar/actions/workflows/ci.yml)
[![LM Studio Local](https://img.shields.io/badge/LM%20Studio-localhost%3A1234-c2410c.svg)](src/earnings_sentiment/engine.py)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Financial Lexicon Polarity + Local LM Studio Guidance & Risk-Factor Extractor (English + 中文详解)**  
> Combines a zero-dependency **Loughran-McDonald financial sentiment & uncertainty lexicon** with your local **LM Studio (`http://localhost:1234/v1`)** LLM to score earnings call transcripts, rank management tone from `CONSTRUCTIVE` to `CAUTIOUS_NEGATIVE`, extract guidance/risk takeaways privately on Mac/PC, and render warm diverging-bar SVG dashboards.  
> 结合金融领域经典的 **Loughran-McDonald 情感与不确定性词典** 与本地 **LM Studio 大模型**，零第三方依赖批量扫描财报电话会纪要、量化管理层语气极性、隐私提取业绩指引与核心风险因子，并生成暖色调双向条形图 SVG 仪表盘。

---

## Quick Start & LM Studio | 快速开始与本地 LM Studio
```bash
PYTHONPATH=src python3 -m earnings_sentiment --report docs/sample_sentiment_report.html
PYTHONPATH=src python3 -m earnings_sentiment --lm-studio --report docs/sample_sentiment_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
