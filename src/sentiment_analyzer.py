"""Sentiment analysis utilities for multilingual news articles."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import json
import os
import string
from typing import Any, Dict, Iterable, List, Optional

import pandas as pd

from src.article import Article

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - optional runtime dependency
    OpenAI = None


@dataclass(frozen=True)
class SentimentResult:
    """Container for a simple sentiment score and label."""

    score: float
    label: str
    language: Optional[str] = None


@dataclass(frozen=True)
class ClassifiedArticle:
    """Represents an article paired with inferred sentiment metadata."""

    article: Article
    sentiment: SentimentResult


class SentimentAnalyzer:
    """A hybrid sentiment analyzer for multilingual news content.

    The analyzer prefers OpenAI sentiment classification when configured with
    ``OPENAI_API_KEY`` and falls back to a lightweight lexicon-based scorer.
    """

    _POSITIVE_WORDS = {
        "good", "great", "excellent", "positive", "growth", "improve",
        "improved", "success", "win", "benefit", "strong", "up"
    }
    _NEGATIVE_WORDS = {
        "bad", "poor", "terrible", "negative", "decline", "drop",
        "loss", "fail", "failure", "weak", "risk", "down"
    }

    _LABEL_TO_SCORE = {
        "positive": 1.0,
        "neutral": 0.0,
        "negative": -1.0,
    }

    def __init__(self, model: str = "gpt-4.1-mini") -> None:
        self._model = model
        self._client = self._build_client()

    def _load_api_key(self) -> Optional[str]:
        """Load OpenAI API key from env var or local key file."""
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            return api_key

        key_file = "openai_key.txt"
        if os.path.exists(key_file):
            with open(key_file, "r", encoding="utf-8") as file:
                file_key = file.read().strip()
                if file_key:
                    return file_key

        return None

    def _build_client(self) -> Optional[Any]:
        """Initialize an OpenAI client if dependency and key are available."""
        api_key = self._load_api_key()
        if OpenAI is None or not api_key:
            return None
        return OpenAI(api_key=api_key)

    def analyze(self, text: str, language_hint: Optional[str] = None) -> SentimentResult:
        """Return a sentiment result for a text snippet.

        When OpenAI is available, this method performs multilingual sentiment
        classification through the Responses API and returns normalized labels.
        """
        if self._client is not None:
            result = self._analyze_with_openai(text, language_hint=language_hint)
            if result is not None:
                return result

        return self._analyze_with_lexicon(text)

    def _analyze_with_openai(
        self,
        text: str,
        language_hint: Optional[str] = None,
    ) -> Optional[SentimentResult]:
        """Analyze sentiment using OpenAI and parse strict JSON output."""
        if self._client is None:
            return None

        hint = f"Language hint: {language_hint}." if language_hint else ""
        prompt = (
            "Classify the sentiment of this news text in any language. "
            "Respond using valid JSON only with keys: label, score, language. "
            "label must be one of positive, neutral, negative. "
            "score must be a float in [-1, 1]. "
            f"{hint}\nText: {text}"
        )
        try:
            response = self._client.responses.create(
                model=self._model,
                temperature=0,
                input=prompt,
            )
            raw = response.output_text.strip()
            payload = json.loads(raw)
            label = str(payload.get("label", "neutral")).lower()
            if label not in self._LABEL_TO_SCORE:
                label = "neutral"
            score = payload.get("score")
            if not isinstance(score, (int, float)):
                score = self._LABEL_TO_SCORE[label]
            score = max(-1.0, min(1.0, float(score)))
            language = payload.get("language")
            if language is not None:
                language = str(language)
            return SentimentResult(score=score, label=label, language=language)
        except Exception:
            return None

    def _analyze_with_lexicon(self, text: str) -> SentimentResult:
        """Fallback lexicon sentiment scoring used when OpenAI is unavailable."""
        tokens = [token.strip(string.punctuation) for token in text.lower().split()]
        positive_hits = sum(1 for token in tokens if token in self._POSITIVE_WORDS)
        negative_hits = sum(1 for token in tokens if token in self._NEGATIVE_WORDS)

        total_hits = positive_hits + negative_hits
        if total_hits == 0:
            return SentimentResult(score=0.0, label="neutral", language=None)

        score = (positive_hits - negative_hits) / total_hits
        if score > 0:
            label = "positive"
        elif score < 0:
            label = "negative"
        else:
            label = "neutral"

        return SentimentResult(score=score, label=label, language=None)

    def classify_articles(self, articles: Iterable[Article]) -> List[ClassifiedArticle]:
        """Classify a sequence of articles and return structured results."""
        classified: List[ClassifiedArticle] = []
        for article in articles:
            body = " ".join(
                part for part in [article.title, article.description, article.content] if part
            )
            sentiment = self.analyze(body)
            classified.append(ClassifiedArticle(article=article, sentiment=sentiment))
        return classified

    def trends_by_day(self, classified_articles: Iterable[ClassifiedArticle]) -> pd.DataFrame:
        """Aggregate sentiment trend metrics per publication day."""
        rows: List[Dict[str, object]] = []
        for item in classified_articles:
            published_at = item.article.published_at
            if not published_at:
                continue
            day = self._safe_to_day(published_at)
            if day is None:
                continue
            rows.append(
                {
                    "day": day,
                    "score": item.sentiment.score,
                    "label": item.sentiment.label,
                }
            )

        if not rows:
            return pd.DataFrame(columns=["day", "avg_score", "article_count", "tone"])

        df = pd.DataFrame(rows)
        grouped = (
            df.groupby("day", as_index=False)
            .agg(avg_score=("score", "mean"), article_count=("score", "count"))
            .sort_values("day")
        )

        grouped["tone"] = grouped["avg_score"].apply(self._tone_from_score)
        return grouped

    def _safe_to_day(self, published_at: str) -> Optional[str]:
        """Parse publication timestamp and return YYYY-MM-DD."""
        try:
            if "T" in published_at:
                return datetime.fromisoformat(published_at.replace("Z", "+00:00")).date().isoformat()
            return datetime.strptime(published_at[:10], "%Y-%m-%d").date().isoformat()
        except ValueError:
            return None

    def _tone_from_score(self, score: float) -> str:
        """Convert a sentiment score into a coarse tone bucket."""
        if score > 0.1:
            return "positive"
        if score < -0.1:
            return "negative"
        return "neutral"
