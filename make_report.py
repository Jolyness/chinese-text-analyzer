# -*- coding: utf-8 -*-
"""生成作业提交用 Word 文档：张三_中文文本分析助手.docx"""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt


def set_run_font(run, name="宋体", size=12, bold=False):
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = name
    r = run._element.rPr.rFonts
    r.set(qn("w:eastAsia"), name)


def add_heading_cn(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        set_run_font(run, "黑体", 16 if level == 1 else 14, bold=True)
    return p


def add_para(doc, text, size=12):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run_font(run, "宋体", size)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.first_line_indent = Pt(24)
    return p


def main():
    out = Path(__file__).resolve().parent.parent / "张三_中文文本分析助手.docx"
    doc = Document()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("张三_中文文本分析助手")
    set_run_font(r, "黑体", 18, bold=True)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = sub.add_run("个人小项目作业提交文档")
    set_run_font(r, "宋体", 12)

    add_heading_cn(doc, "一、项目简介", 1)
    add_para(
        doc,
        "本项目为「中文文本分析助手」，以网页形式发布，面向语言类/文本分析相关专业中"
        "常见的中文语料快速分析需求。用户粘贴一段中文文本后，可一键获得分词结果、"
        "TF-IDF 关键词、规则情感倾向、词频统计与词云图；在配置 DeepSeek API 后，"
        "还可生成 AI 摘要与补充判断。项目代码托管于 GitHub，网页端使用 Streamlit 部署，"
        "便于课堂演示与分享。",
    )
    add_para(
        doc,
        "选题动机：课程作业与课程语料分析中，经常需要对手头文本做「快速摸底」——"
        "这篇讲什么、哪些词突出、整体语气偏正还是偏负。传统做法要写多段脚本，"
        "本工具把常用流程收成一个可点的网页，降低上手成本。",
    )

    add_heading_cn(doc, "二、功能介绍", 1)
    features = [
        "基础统计：字符数、分词数、不重复词数、句子数。",
        "中文分词：基于 jieba，支持去停用词后的分词展示。",
        "关键词提取：jieba TF-IDF，可调节返回数量。",
        "情感分析：词典规则法，含简单否定词翻转；适合教学演示。",
        "可视化：高频词柱状图、中文词云。",
        "可选 AI 摘要：接入 DeepSeek，输出摘要、关键词与情感补充说明。",
    ]
    for i, f in enumerate(features, 1):
        p = doc.add_paragraph()
        run = p.add_run(f"{i}. {f}")
        set_run_font(run, "宋体", 12)
        p.paragraph_format.line_spacing = 1.5

    add_heading_cn(doc, "三、运行说明", 1)
    add_heading_cn(doc, "3.1 本地运行", 2)
    steps = [
        "安装 Python 3.9+。",
        "进入项目目录「中文文本分析助手」。",
        "执行：pip install -r requirements.txt",
        "可选：复制 .env.example 为 .env，填写 DEEPSEEK_API_KEY。",
        "执行：streamlit run app.py",
        "浏览器打开提示的本地地址（默认 http://localhost:8501）。",
    ]
    for s in steps:
        p = doc.add_paragraph(style="List Number")
        run = p.add_run(s)
        set_run_font(run, "宋体", 12)

    add_heading_cn(doc, "3.2 在线访问", 2)
    add_para(
        doc,
        "将代码推送到 GitHub 后，使用 Streamlit Community Cloud 部署。"
        "部署成功后的网站网址请填写在下方「网站网址」处。"
        "若启用 AI 摘要，需在云端 Secrets 中配置 DEEPSEEK_API_KEY。",
    )

    add_heading_cn(doc, "四、代码文件", 1)
    add_para(
        doc,
        "主要代码已放在本作业附件文件夹「中文文本分析助手」中，同时建议上传至 GitHub。"
        "核心文件如下：",
    )
    files = [
        ("app.py", "Streamlit 网页界面与交互逻辑"),
        ("analyzer.py", "分词、关键词、情感、词云、AI 摘要等分析逻辑"),
        ("requirements.txt", "Python 依赖列表"),
        ("README.md", "项目说明与部署步骤"),
        (".env.example", "环境变量示例（不含真实密钥）"),
    ]
    for name, desc in files:
        p = doc.add_paragraph()
        run = p.add_run(f"· {name}：{desc}")
        set_run_font(run, "宋体", 12)
        p.paragraph_format.line_spacing = 1.5

    add_para(
        doc,
        "GitHub 仓库地址（请替换为你的真实地址）：https://github.com/你的用户名/chinese-text-analyzer",
    )

    add_heading_cn(doc, "五、网站网址", 1)
    add_para(
        doc,
        "在线演示网址（部署后填写）：https://xxxxx.streamlit.app/",
    )
    add_para(
        doc,
        "本地演示地址：http://localhost:8501",
    )

    add_heading_cn(doc, "六、创意与实际效果说明（自评）", 1)
    add_para(
        doc,
        "创意方面：将课程中的中文 NLP 流程产品化为可交互网页，并可选接入大模型，"
        "形成「规则分析 + AI 补充」双路径，贴合专业场景。",
    )
    add_para(
        doc,
        "实际效果方面：无需编写代码即可完成一次完整文本摸底；词云与关键词结果直观，"
        "适合课堂展示。规则情感对反讽等复杂表达有限，已在界面与文档中说明局限。",
    )

    doc.save(out)
    print(f"已生成：{out}")


if __name__ == "__main__":
    main()
