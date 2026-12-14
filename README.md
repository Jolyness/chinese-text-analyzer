# 英语文本分析助手

一个给英语专业用的网页小工具：粘贴英语文本，得到分词、关键词（TF-IDF）、词典情感、词频和词云。可选接入 DeepSeek 写一段英文摘要。页面标题和按钮是中文，分析对象是英语。

和英语语体工作台互补：这边看一篇文本在说什么、语气偏正还是偏负；那边看它更像口语、书面还是学术英语，并改写。

## 功能

- 基础统计：字符数、实词数、词种数、句子数
- 英语分词，去掉停用词
- 对照通用英语词频的 TF-IDF 关键词
- 词典情感，带否定翻转（not / never / n't）
- 词频柱状图和词云
- 可选 DeepSeek 英文摘要

## 本地运行

```bash
cd 中文文本分析助手
pip install -r requirements.txt
# 可选：复制 .env.example 为 .env 并填写 DEEPSEEK_API_KEY
streamlit run app.py
```

浏览器打开终端提示的地址（默认 `http://localhost:8501`）。

## 部署

仓库：[Jolyness/chinese-text-analyzer](https://github.com/Jolyness/chinese-text-analyzer)

在 [Streamlit Community Cloud](https://share.streamlit.io) 选择该仓库，主文件填 `app.py`。分词和情感不需要密钥。若要 AI 摘要，在 Secrets 中加入：

```toml
DEEPSEEK_API_KEY = "sk-你的密钥"
```

线上地址：<https://chinese-text-analyzer.streamlit.app/>

## 文件

| 文件 | 作用 |
|------|------|
| `app.py` | 网页界面 |
| `analyzer.py` | 分词、关键词、情感、词云、AI 摘要 |
| `requirements.txt` | 依赖 |

## 注意

- 不要把 API 密钥写进代码或提交到公开仓库
- 规则情感适合课堂演示。反讽和复杂修辞仍需要人工复核
