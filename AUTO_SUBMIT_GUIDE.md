# BioAgent 自动提交包准备指南

本文件说明如何自动生成并提交所有比赛材料。

## 自动完成步骤

### 1. 登录GitHub
```bash
gh auth login
```

### 2. 创建GitHub仓库
```bash
cd d:\openfang\bioagent
gh repo create bioagent --public --source=. --remote=upstream --push
```

### 3. 生成技术报告PDF
访问 https://www.overleaf.com
- 创建新项目
- 复制 docs/technical_report.tex 内容
- 编译并下载 PDF
- 保存为 docs/technical_report.pdf

### 4. 生成海报PDF
浏览器打开 assets/poster.html
- Ctrl+P 打印
- 选择"另存为PDF"
- 保存为 assets/poster.pdf

### 5. 录制Demo视频
使用OBS Studio (https://obsproject.com/)
- 打开 assets/demo_presentation.html
- 点击"Auto Play"按钮
- 录制3分钟
- 保存为 assets/demo.mp4

### 6. 提交到官方系统
访问 https://baai.org/l/JHNfn
- 填写团队信息
- 上传所有材料
- 提交

## 提交材料清单

- [x] 技术报告 (technical_report.tex → PDF)
- [x] Poster海报 (poster.html → PDF)
- [x] 代码仓库 (GitHub)
- [x] Demo视频 (demo.mp4)
- [x] README文档

## 团队信息

团队名称: Team BioAgent
成员:
- 冯亦根 (Yigen Feng) - yigen.feng0707@gmail.com
- 徐浙君 (Zhejun Xu)
- 冯思涵 (Sihan Feng)

## 提交文本模板

作品名称: BioAgent: An Autonomous AI Research Agent for Automated Bioinformatics Discovery

作品简介:
BioAgent is an autonomous AI research agent that automates the entire bioinformatics research workflow from literature review to paper generation. It integrates large language models with domain-specific bioinformatics tools to perform literature mining, data analysis, and academic paper generation.

核心科研应用与价值:
- 自动化生物信息学研究流程
- 整合多数据库文献检索（PubMed、bioRxiv、arXiv）
- 自动数据分析和论文撰写
- 显著提升科研效率，促进可重复研究

GitHub仓库: https://github.com/yigenfeng/bioagent
