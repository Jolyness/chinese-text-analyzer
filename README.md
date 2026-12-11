# 中文文本分析助手

面向语言/文本分析相关专业需求的网页小工具：粘贴中文文本，一键完成分词、关键词（TF-IDF）、规则情感分析、词频图与词云；可选接入 DeepSeek 生成 AI 摘要。

## 功能

- 基础统计：字符数、分词数、不重复词数、句子数
- jieba 中文分词（去停用词）
- TF-IDF 关键词提取
- 词典规则情感倾向（含简单否定翻转）
- 词频柱状图 + 中文词云
- 可选 DeepSeek AI 摘要 / 关键词 / 情感补充判断

## 本地运行

```bash
cd 中文文本分析助手
pip install -r requirements.txt
# 可选：复制 .env.example 为 .env 并填写 DEEPSEEK_API_KEY
streamlit run app.py
```

浏览器打开终端提示的本地地址（默认 `http://localhost:8501`）。

## 部署到公网（Streamlit Community Cloud）

1. 将本项目推送到 GitHub 仓库
2. 打开 [https://share.streamlit.io](https://share.streamlit.io) 用 GitHub 登录
3. 选择仓库，主文件填 `app.py`，点击 Deploy
4. 如需 AI 摘要：在 Cloud 的 App settings → Secrets 中添加  
   `DEEPSEEK_API_KEY = "sk-xxx"`

部署成功后把网站网址写入作业 Word 文档即可。

## 目录说明

| 文件 | 作用 |
|------|------|
| `app.py` | Streamlit 网页界面 |
| `analyzer.py` | 分词 / 关键词 / 情感 / 词云 / AI 摘要逻辑 |
| `requirements.txt` | Python 依赖 |
| `.env.example` | 环境变量示例 |

## 技术说明

- 前端与交互：Streamlit
- 中文处理：jieba
- 可视化：matplotlib + wordcloud + Streamlit charts
- 大模型（可选）：DeepSeek API（OpenAI 兼容接口）

## 注意

- 请勿将 API 密钥写入代码或提交到公开仓库
- 规则情感适合课堂演示；复杂反讽、隐喻需人工复核
