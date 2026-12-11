# -*- coding: utf-8 -*-
"""中文文本分析核心逻辑：分词、关键词、情感、词云、可选 AI 摘要。"""

from __future__ import annotations

import os
import re
from collections import Counter
from io import BytesIO
from pathlib import Path
from typing import Any

import jieba
import jieba.analyse
import matplotlib.pyplot as plt
import numpy as np
from wordcloud import WordCloud

# 常见中文停用词（精简版，足够作业演示）
STOPWORDS = {
    "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一", "一个",
    "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "好",
    "自己", "这", "那", "他", "她", "它", "们", "什么", "这个", "那个", "与", "及",
    "或", "等", "被", "让", "把", "从", "对", "为", "以", "而", "但", "如果", "因为",
    "所以", "可以", "已经", "还是", "或者", "以及", "其中", "进行", "通过", "方面",
    "问题", "工作", "使用", "我们", "他们", "它们", "以及", "但是", "然后", "之后",
    "之中", "之一", "一些", "这些", "那些", "这样", "那样", "如何", "怎么", "为什么",
    "由于", "因此", "此外", "同时", "另外", "比如", "例如", "首先", "其次", "最后",
    "目前", "如今", "今天", "明天", "昨天", "现在", "以前", "以后", "时候", "时间",
}

# 简易情感词典（规则法，无需联网）
POS_WORDS = {
    "好", "优秀", "出色", "成功", "满意", "喜欢", "热爱", "开心", "快乐", "幸福",
    "顺利", "提升", "进步", "高效", "清晰", "准确", "有用", "方便", "创新", "精彩",
    "漂亮", "美丽", "棒", "赞", "完美", "积极", "正面", "支持", "推荐", "值得",
    "改善", "增长", "突破", "优势", "亮点", "惊喜", "放心", "可靠", "稳定", "优质",
}
NEG_WORDS = {
    "差", "糟糕", "失败", "不满", "讨厌", "痛苦", "难过", "失望", "困难", "问题",
    "错误", "缺陷", "不足", "低下", "缓慢", "复杂", "麻烦", "危险", "负面", "反对",
    "抱怨", "抱怨", "浪费", "落后", "薄弱", "风险", "损失", "下降", "恶化", "焦虑",
    "担心", "害怕", "愤怒", "生气", "无用", "无聊", "虚假", "欺骗", "恶劣", "糟糕透顶",
}

# 情感分析时保留否定词
NEGATORS = {"不", "没", "无", "非", "未", "别", "勿"}


def clean_text(text: str) -> str:
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text


def tokenize(text: str, remove_stopwords: bool = True) -> list[str]:
    words = jieba.lcut(clean_text(text))
    result = []
    for w in words:
        w = w.strip()
        if len(w) < 2:
            continue
        if re.fullmatch(r"[\W\d_]+", w):
            continue
        if remove_stopwords and w in STOPWORDS:
            continue
        result.append(w)
    return result


def basic_stats(text: str, words: list[str]) -> dict[str, Any]:
    chars = len(re.sub(r"\s", "", text))
    return {
        "字符数": chars,
        "分词数": len(words),
        "不重复词数": len(set(words)),
        "句子数": max(1, len(re.findall(r"[。！？；.!?;]", text)) or (1 if text else 0)),
    }


def top_keywords(text: str, top_k: int = 15) -> list[tuple[str, float]]:
    """jieba TF-IDF 关键词。"""
    tags = jieba.analyse.extract_tags(clean_text(text), topK=top_k, withWeight=True)
    return [(w, float(score)) for w, score in tags]


def word_freq(words: list[str], top_n: int = 20) -> list[tuple[str, int]]:
    return Counter(words).most_common(top_n)


def sentiment_rule(text: str) -> dict[str, Any]:
    """基于词典的简易情感分析（带简单否定翻转）。"""
    tokens = jieba.lcut(clean_text(text))
    pos = neg = 0
    details_pos: list[str] = []
    details_neg: list[str] = []

    for i, w in enumerate(tokens):
        flipped = i > 0 and tokens[i - 1] in NEGATORS
        if w in POS_WORDS:
            if flipped:
                neg += 1
                details_neg.append(f"不/{w}")
            else:
                pos += 1
                details_pos.append(w)
        elif w in NEG_WORDS:
            if flipped:
                pos += 1
                details_pos.append(f"不/{w}")
            else:
                neg += 1
                details_neg.append(w)

    total = pos + neg
    if total == 0:
        label = "中性"
        score = 0.0
    else:
        score = (pos - neg) / total
        if score > 0.15:
            label = "正面"
        elif score < -0.15:
            label = "负面"
        else:
            label = "中性"

    return {
        "倾向": label,
        "得分": round(score, 3),
        "正面命中": pos,
        "负面命中": neg,
        "正面词": details_pos[:12],
        "负面词": details_neg[:12],
    }


def find_chinese_font() -> str | None:
    candidates = [
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\simsun.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ]
    for p in candidates:
        if Path(p).exists():
            return p
    return None


def make_wordcloud(words: list[str], width: int = 900, height: int = 450) -> BytesIO | None:
    if not words:
        return None
    font = find_chinese_font()
    freq = dict(Counter(words))
    wc = WordCloud(
        font_path=font,
        width=width,
        height=height,
        background_color="white",
        max_words=120,
        colormap="viridis",
        prefer_horizontal=0.85,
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
    """调用 DeepSeek 生成摘要；无密钥时返回提示。"""
    key = api_key or os.getenv("DEEPSEEK_API_KEY", "").strip()
    if not key:
        return "未配置 DEEPSEEK_API_KEY，已跳过 AI 摘要。可在侧边栏填写密钥后重试。"

    try:
        from openai import OpenAI

        client = OpenAI(api_key=key, base_url="https://api.deepseek.com")
        content = text[:6000]
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {
                    "role": "system",
                    "content": "你是中文文本分析助手。请用简洁中文输出：1) 三到五句摘要；2) 三个关键词；3) 一句话情感判断。",
                },
                {"role": "user", "content": content},
            ],
            stream=False,
            temperature=0.3,
        )
        return resp.choices[0].message.content or ""
    except Exception as e:  # noqa: BLE001
        return f"AI 摘要调用失败：{e}"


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
