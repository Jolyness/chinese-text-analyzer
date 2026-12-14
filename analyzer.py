# -*- coding: utf-8 -*-
"""English text analysis: tokenize, keywords, sentiment, word cloud, optional AI summary."""

from __future__ import annotations

import math
import os
import re
from collections import Counter
from io import BytesIO
from typing import Any

import matplotlib.pyplot as plt
from wordcloud import WordCloud

WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
SENT_RE = re.compile(r"[.!?]+")

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "if", "then", "so", "because", "as",
    "of", "to", "in", "on", "at", "for", "from", "by", "with", "about", "into",
    "over", "after", "before", "between", "through", "during", "without", "within",
    "is", "am", "are", "was", "were", "be", "been", "being", "do", "does", "did",
    "have", "has", "had", "having", "will", "would", "shall", "should", "can",
    "could", "may", "might", "must", "need", "ought",
    "i", "me", "my", "mine", "we", "us", "our", "ours", "you", "your", "yours",
    "he", "him", "his", "she", "her", "hers", "it", "its", "they", "them",
    "their", "theirs", "this", "that", "these", "those", "there", "here",
    "what", "which", "who", "whom", "whose", "where", "when", "why", "how",
    "not", "no", "nor", "too", "very", "just", "also", "than", "such", "only",
    "own", "same", "other", "another", "each", "every", "both", "few", "more",
    "most", "some", "any", "all", "much", "many", "several",
    "up", "down", "out", "off", "again", "further", "once",
}

# Rough occurrences per million. Unknown words are treated as rare.
BACKGROUND = {
    "language": 180, "text": 160, "word": 200, "words": 150, "study": 140,
    "research": 120, "student": 90, "students": 80, "teacher": 40, "school": 90,
    "analysis": 70, "data": 130, "result": 80, "results": 90, "time": 400,
    "people": 350, "way": 250, "work": 200, "use": 180, "used": 140,
    "make": 200, "made": 160, "new": 300, "one": 500, "two": 200,
    "year": 180, "years": 160, "world": 200, "life": 180, "good": 220,
    "great": 150, "small": 120, "large": 110, "high": 130, "long": 140,
    "part": 120, "number": 100, "system": 90, "group": 110, "case": 100,
    "point": 110, "fact": 90, "example": 70, "information": 80, "problem": 90,
    "question": 80, "change": 70, "experience": 60, "tool": 40, "course": 50,
    "help": 80, "human": 60, "reader": 20, "classroom": 25, "news": 70,
    "topic": 30, "stance": 8, "corpus": 6, "rhetoric": 5, "irony": 8,
    "keyword": 4, "tokenization": 1, "sentiment": 12, "efficient": 15,
    "clear": 40, "complex": 35, "overall": 30, "quickly": 25, "still": 80,
    "english": 40, "linguist": 3, "linguists": 3, "assignment": 8,
}

POS_WORDS = {
    "good", "great", "excellent", "successful", "clear", "efficient", "helpful",
    "useful", "accurate", "positive", "strong", "improved", "impressive",
    "effective", "reliable", "valuable", "insightful", "coherent", "elegant",
    "precise", "rich", "vivid", "engaging", "convincing", "careful", "sound",
    "promising", "significant", "robust", "fluent", "fair",
}
NEG_WORDS = {
    "bad", "poor", "weak", "unclear", "confusing", "difficult", "limited",
    "problem", "trouble", "error", "wrong", "fail", "failed", "failure",
    "negative", "slow", "vague", "biased", "awkward", "inaccurate", "unfair",
    "insufficient", "inconsistent", "misleading", "shallow", "trivial",
    "problematic", "struggle", "struggles", "hard", "worse", "worst",
}
NEGATORS = {"not", "no", "never", "n't", "without", "hardly", "barely"}


def clean_text(text: str) -> str:
    text = text.strip()
    return re.sub(r"\s+", " ", text)


def tokenize(text: str, remove_stopwords: bool = True) -> list[str]:
    words = []
    for raw in WORD_RE.findall(clean_text(text)):
        token = raw.lower().replace("'", "")
        if token.endswith("n't"):
            token = token[:-3]
        if len(token) < 2:
            continue
        if remove_stopwords and token in STOPWORDS:
            continue
        words.append(token)
    return words


def basic_stats(text: str, words: list[str]) -> dict[str, Any]:
    chars = len(re.sub(r"\s", "", text))
    sentences = SENT_RE.findall(text)
    return {
        "Characters": chars,
        "Tokens": len(words),
        "Types": len(set(words)),
        "Sentences": max(1, len(sentences) or (1 if text else 0)),
    }


def top_keywords(text: str, top_k: int = 15) -> list[tuple[str, float]]:
    """Single-document TF-IDF against a small general-English background list."""
    words = tokenize(text)
    if not words:
        return []
    counts = Counter(words)
    total = sum(counts.values())
    scored = []
    for word, count in counts.items():
        tf = count / total
        bg = BACKGROUND.get(word, 2)
        idf = math.log((1_000_000 + 1) / (bg + 1))
        scored.append((word, tf * idf))
    scored.sort(key=lambda item: item[1], reverse=True)
    return [(word, round(score, 4)) for word, score in scored[:top_k]]


def word_freq(words: list[str], top_n: int = 20) -> list[tuple[str, int]]:
    return Counter(words).most_common(top_n)


def _negated(tokens: list[str], index: int) -> bool:
    if index <= 0:
        return False
    prev = tokens[index - 1].lower().replace("'", "")
    if prev in NEGATORS or prev.endswith("n't"):
        return True
    return False


def sentiment_rule(text: str) -> dict[str, Any]:
    """Lexicon sentiment with a one-word negation flip."""
    tokens = WORD_RE.findall(clean_text(text))
    pos = neg = 0
    details_pos: list[str] = []
    details_neg: list[str] = []

    for i, raw in enumerate(tokens):
        word = raw.lower().replace("'", "")
        if word.endswith("n't"):
            word = word[:-3]
        flipped = _negated(tokens, i)
        if word in POS_WORDS:
            if flipped:
                neg += 1
                details_neg.append(f"not {word}")
            else:
                pos += 1
                details_pos.append(word)
        elif word in NEG_WORDS:
            if flipped:
                pos += 1
                details_pos.append(f"not {word}")
            else:
                neg += 1
                details_neg.append(word)

    total = pos + neg
    if total == 0:
        label = "Neutral"
        score = 0.0
    else:
        score = (pos - neg) / total
        if score > 0.15:
            label = "Positive"
        elif score < -0.15:
            label = "Negative"
        else:
            label = "Neutral"

    return {
        "label": label,
        "score": round(score, 3),
        "positive_hits": pos,
        "negative_hits": neg,
        "positive_words": details_pos[:12],
        "negative_words": details_neg[:12],
    }


def make_wordcloud(words: list[str], width: int = 900, height: int = 450) -> BytesIO | None:
    if not words:
        return None
    freq = dict(Counter(words))
    wc = WordCloud(
        width=width,
        height=height,
        background_color="white",
        max_words=120,
        colormap="viridis",
        prefer_horizontal=0.9,
    ).generate_from_frequencies(freq)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    buf = BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=140)
    plt.close(fig)
    buf.seek(0)
    return buf


def ai_summary(text: str, api_key: str | None = None) -> str:
    """Ask DeepSeek for a short English summary. Skip when no key is set."""
    key = (api_key or os.getenv("DEEPSEEK_API_KEY", "")).strip()
    if not key:
        return "未配置 DEEPSEEK_API_KEY，已跳过 AI 摘要。可在左侧填入密钥后再试。"

    try:
        from openai import OpenAI

        client = OpenAI(api_key=key, base_url="https://api.deepseek.com")
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an assistant for English text analysis. "
                        "Reply in concise English with: 1) a summary of three to five sentences; "
                        "2) three keywords; 3) one sentence on the stance or tone."
                    ),
                },
                {"role": "user", "content": text[:6000]},
            ],
            stream=False,
            temperature=0.3,
        )
        return resp.choices[0].message.content or ""
    except Exception as e:  # noqa: BLE001
        return f"AI 摘要失败：{e}"


def analyze(
    text: str,
    top_k: int = 15,
    use_ai: bool = False,
    api_key: str | None = None,
) -> dict[str, Any]:
    text = clean_text(text)
    words = tokenize(text)
    result: dict[str, Any] = {
        "stats": basic_stats(text, words),
        "words": words,
        "keywords": top_keywords(text, top_k=top_k),
        "freq": word_freq(words, top_n=20),
        "sentiment": sentiment_rule(text),
        "wordcloud": make_wordcloud(words),
        "ai_summary": "",
    }
    if use_ai:
        result["ai_summary"] = ai_summary(text, api_key=api_key)
    return result
