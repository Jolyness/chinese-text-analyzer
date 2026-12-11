# -*- coding: utf-8 -*-
"""中文文本分析助手 — Streamlit 网页端。"""

from __future__ import annotations

import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from analyzer import analyze

load_dotenv()

st.set_page_config(
    page_title="中文文本分析助手",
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
    "自然语言处理正在改变语言学研究与语言教学的工作方式。"
    "通过分词、关键词提取和情感分析，研究者可以快速把握语料主题与立场。"
    "本工具面向中文文本，帮助完成课程作业、新闻评论分析与小规模语料探索。"
    "整体体验清晰高效，也存在对复杂修辞与反讽识别不足的问题，仍需人工复核。"
)

with st.sidebar:
    st.header("设置")
    top_k = st.slider("关键词数量", 5, 30, 12)
    use_ai = st.toggle("启用 DeepSeek AI 摘要", value=False)
    default_key = os.getenv("DEEPSEEK_API_KEY", "")
    api_key = st.text_input(
        "DeepSeek API Key（可选）",
        value=default_key,
        type="password",
        help="仅本地使用，不会写入代码仓库。也可在 .env 中配置 DEEPSEEK_API_KEY。",
    )
    st.caption("规则情感与分词不依赖网络；AI 摘要需有效密钥。")
    st.divider()
    st.markdown("**项目说明**")
    st.markdown(
        "面向语言/文本分析相关专业需求：粘贴中文文本即可得到分词、关键词、"
        "情感倾向、词频与词云；可选 AI 摘要。"
    )

st.title("中文文本分析助手")
st.caption("解决中文语料快速分析需求 · 分词 / 关键词 / 情感 / 词云 / AI 摘要")

text = st.text_area("粘贴待分析文本", value=DEMO, height=180)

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
            mcols[i].metric(k, v)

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
            st.metric("倾向", sent["倾向"], delta=f"得分 {sent['得分']}")
            st.write(
                f"正面命中 {sent['正面命中']} · 负面命中 {sent['负面命中']}"
            )
            c1, c2 = st.columns(2)
            c1.write("正面词示例：" + ("、".join(sent["正面词"]) or "无"))
            c2.write("负面词示例：" + ("、".join(sent["负面词"]) or "无"))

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
    st.info("输入文本后点击「开始分析」。左侧可调整关键词数量与 AI 摘要开关。")
