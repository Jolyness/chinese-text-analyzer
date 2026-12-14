# -*- coding: utf-8 -*-
"""英语文本分析助手 — Streamlit 网页。"""

from __future__ import annotations

import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from analyzer import analyze

load_dotenv()

st.set_page_config(
    page_title="英语文本分析助手",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 简洁视觉风格
st.markdown(
    """
<style>
  .stApp { background: linear-gradient(165deg, #f7f4ef 0%, #eef3f7 45%, #f3efe8 100%); }
  h1 { letter-spacing: 0.02em; color: #1f2a33 !important; }
  .block-container { padding-top: 1.6rem; }
  div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.72);
    border: 1px solid rgba(31,42,51,0.08);
    padding: 0.6rem 0.8rem;
    border-radius: 10px;
  }
</style>
""",
    unsafe_allow_html=True,
)

DEMO = (
    "Natural language processing is changing how linguists study language and how teachers work in the classroom. "
    "With tokenization, keyword extraction and sentiment analysis, a researcher can quickly grasp the topic and the stance of a text. "
    "This tool is built for English texts: course assignments, news commentary and small-scale corpus exploration. "
    "The experience is clear and efficient, yet the tool is still weak on irony and has trouble with complex rhetoric, so a human reader should double-check the result."
)

STAT_LABELS = {
    "Characters": "字符数",
    "Tokens": "实词数",
    "Types": "词种数",
    "Sentences": "句子数",
}
SENT_LABELS = {"Positive": "正面", "Negative": "负面", "Neutral": "中性"}

with st.sidebar:
    st.header("设置")
    top_k = st.slider("关键词数量", 5, 30, 12)
    use_ai = st.toggle("启用 DeepSeek AI 摘要", value=False)
    default_key = os.getenv("DEEPSEEK_API_KEY", "")
    api_key = st.text_input(
        "DeepSeek API Key（可选）",
        value=default_key,
        type="password",
        help="只在本次使用，不会写入代码仓库。也可以在 .env 里配置 DEEPSEEK_API_KEY。",
    )
    st.caption("分词和规则情感不需要联网；AI 摘要需要有效密钥。")
    st.divider()
    st.markdown("**项目说明**")
    st.markdown(
        "面向英语专业：粘贴英语文本，即可得到分词、关键词、"
        "情感倾向、词频和词云；可选 AI 摘要。"
    )

st.title("英语文本分析助手")
st.caption("分析英语文本 · 分词 / 关键词 / 情感 / 词云 / AI 摘要")

text = st.text_area("粘贴待分析的英语文本", value=DEMO, height=180)

col_a, col_b = st.columns([1, 4])
with col_a:
    run = st.button("开始分析", type="primary", use_container_width=True)
with col_b:
    st.write("")

if run:
    if not text.strip():
        st.warning("请先输入文本。")
    else:
        with st.spinner("正在分析…"):
            result = analyze(
                text,
                top_k=top_k,
                use_ai=use_ai,
                api_key=api_key or None,
            )

        st.subheader("基础统计")
        mcols = st.columns(4)
        for i, (k, v) in enumerate(result["stats"].items()):
            mcols[i].metric(STAT_LABELS.get(k, k), v)

        left, right = st.columns(2)

        with left:
            st.subheader("关键词（TF-IDF）")
            kw_df = pd.DataFrame(result["keywords"], columns=["词语", "权重"])
            st.dataframe(kw_df, use_container_width=True, hide_index=True)

            st.subheader("高频词")
            freq_df = pd.DataFrame(result["freq"], columns=["词语", "频次"])
            st.bar_chart(freq_df.set_index("词语"))

        with right:
            st.subheader("情感倾向（规则词典）")
            sent = result["sentiment"]
            st.metric("倾向", SENT_LABELS.get(sent["label"], sent["label"]), delta=f"得分 {sent['score']}")
            st.write(
                f"正面命中 {sent['positive_hits']} · 负面命中 {sent['negative_hits']}"
            )
            c1, c2 = st.columns(2)
            c1.write("正面词：" + ("、".join(sent["positive_words"]) or "无"))
            c2.write("负面词：" + ("、".join(sent["negative_words"]) or "无"))

            st.subheader("词云")
            if result["wordcloud"] is not None:
                st.image(result["wordcloud"], use_container_width=True)
            else:
                st.info("有效词过少，无法生成词云。")

        st.subheader("分词结果（去停用词）")
        st.write(" / ".join(result["words"][:200]) + (" …" if len(result["words"]) > 200 else ""))

        if use_ai:
            st.subheader("DeepSeek AI 摘要")
            st.write(result["ai_summary"])
else:
    st.info("输入英语文本后点击「开始分析」。左侧可调整关键词数量，以及是否调用 DeepSeek。")
