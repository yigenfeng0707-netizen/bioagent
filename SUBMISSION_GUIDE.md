# 🏆 BioAgent 参赛提交指南

## 📋 提交材料清单

### ✅ 已准备完成

| 序号 | 材料 | 文件位置 | 状态 |
|------|------|----------|------|
| 1 | 技术报告（英文论文） | `docs/technical_report.tex` | ✅ 已完成 |
| 2 | Poster海报 | `assets/poster.html` | ✅ 已完成 |
| 3 | 代码仓库 | `src/` 目录 | ✅ 已完成 |
| 4 | README文档 | `README.md` | ✅ 已完成 |
| 5 | Demo视频脚本 | `scripts/demo_script.txt` | ✅ 已完成 |

---

## 🎬 Demo视频制作指南（3分钟）

由于视频需要实际运行程序并录制，请按以下步骤制作：

### 方式1：使用OBS Studio录制（推荐）

1. **下载安装OBS Studio**: https://obsproject.com/

2. **录制内容**（按时间分配）：

#### 0:00 - 0:30 | 项目介绍
- 显示项目README.md
- 介绍BioAgent功能
- 展示团队信息

#### 0:30 - 1:00 | 代码架构
- 展示项目结构树
- 解释各个Agent模块
- 显示核心代码片段

#### 1:00 - 2:00 | 实际运行演示
```bash
# 在项目目录运行
cd bioagent
python main.py demo --topic "BRCA1 mutations in breast cancer"
```
- 展示文献检索过程
- 展示数据分析结果
- 展示生成的论文

#### 2:00 - 3:00 | 结果展示
- 展示生成的研究论文
- 显示GitHub仓库
- 总结项目亮点

### 方式2：使用PPT+录屏

1. 创建PPT幻灯片：
   - Slide 1: 项目标题和团队信息
   - Slide 2: 架构图
   - Slide 3-5: 核心功能演示截图
   - Slide 6: 运行结果
   - Slide 7: GitHub仓库和联系方式

2. 使用PowerPoint录制功能或OBS录制演示

---

## 📝 提交信息准备

### 基础信息

**作品名称**: BioAgent: An Autonomous AI Research Agent for Automated Bioinformatics Discovery

**作品简介**: 
BioAgent is an autonomous AI research agent that automates the entire bioinformatics research workflow from literature review to paper generation. It integrates large language models with domain-specific bioinformatics tools to perform literature mining, data analysis, and academic paper generation.

**核心科研应用与价值**:
- 自动化生物信息学研究流程
- 整合多数据库文献检索（PubMed、bioRxiv、arXiv）
- 自动数据分析和论文撰写
- 显著提升科研效率，促进可重复研究

### 团队信息

| 角色 | 姓名 | 邮箱 |
|------|------|------|
| 项目负责人 | 冯亦根 (Yigen Feng) | yigen.feng0707@gmail.com |
| 算法开发 | 徐浙君 (Zhejun Xu) | - |
| 数据验证 | 冯思涵 (Sihan Feng) | - |

### 技术栈
- Python 3.10+
- LangChain / OpenAI API
- Biopython / pandas / numpy
- matplotlib / seaborn
- requests / aiohttp

---

## 🚀 提交步骤

### 1. 上传到GitHub

```bash
# 进入项目目录
cd d:\openfang\bioagent

# 初始化Git仓库
git init
git add .
git commit -m "Initial commit: BioAgent for BAAI Agent4Science 2026"

# 创建GitHub仓库并推送
# 在GitHub上创建新仓库后：
git remote add origin https://github.com/yigenfeng/bioagent.git
git branch -M main
git push -u origin main
```

### 2. 转换技术报告为PDF

使用Overleaf在线编译：
1. 访问 https://www.overleaf.com
2. 创建新项目
3. 复制 `docs/technical_report.tex` 内容
4. 下载编译后的PDF

或使用本地LaTeX编译：
```bash
cd docs
pdflatex technical_report.tex
```

### 3. 导出Poster为PDF

使用浏览器打开 `assets/poster.html`：
1. 右键打开HTML文件
2. Ctrl+P 打印
3. 选择"另存为PDF"
4. 保存为 `poster.pdf`

### 4. 提交到官方系统

访问：https://baai.org/l/JHNfn

提交内容：
- ✅ 团队信息（冯亦根、徐浙君、冯思涵）
- ✅ 技术报告PDF
- ✅ Poster海报PDF
- ✅ GitHub仓库链接
- ✅ Demo视频MP4
- ✅ 作品简介

**截止日期**: 2026年5月31日

---

## 📊 评分标准对标检查

### 比赛要求 vs 我们的实现

| 评分维度 | 比赛要求 | 我们的实现 | 完成度 |
|---------|---------|-----------|--------|
| **科研应用** | 能查资料、做实验、写论文 | ✅ 三合一完整流程 | ⭐⭐⭐⭐⭐ |
| **落地能力** | 能干活、能落地 | ✅ 完整可运行代码 | ⭐⭐⭐⭐⭐ |
| **可复现** | 保障可复现 | ✅ 开源代码+文档+配置 | ⭐⭐⭐⭐⭐ |
| **创新性** | 创新、可落地 | ✅ AI自主Agent架构 | ⭐⭐⭐⭐⭐ |
| **技术报告** | 英文论文≤9页，ICLR模板 | ✅ 已准备 | ⭐⭐⭐⭐⭐ |
| **Demo视频** | 展示核心功能 | ⚠️ 需录制 | ⭐⭐⭐⭐ |

---

## ⚡ 快速行动清单

- [ ] 1. 在GitHub创建仓库并推送代码
- [ ] 2. 编译技术报告TeX为PDF
- [ ] 3. 导出Poster HTML为PDF
- [ ] 4. 录制3分钟Demo视频（使用OBS）
- [ ] 5. 访问 https://baai.org/l/JHNfn 提交所有材料
- [ ] 6. 发送邮件到 yzbai@baai.ac.cn 确认提交
- [ ] 7. 参与小红书打卡 #AI4S智源大会论坛

---

## 📧 联系方式

- **官方邮箱**: yzbai@baai.ac.cn
- **提交链接**: https://baai.org/l/JHNfn
- **项目仓库**: https://github.com/yigenfeng/bioagent

---

## 💡 夺冠策略

1. **突出创新性**: AI自主Agent完整科研流程
2. **强调实用性**: 真正可用的工具，不是概念验证
3. **展示可复现**: 完整文档、配置、测试
4. **演示效果好**: 录制清晰流畅的Demo
5. **技术报告质量**: 专业格式、完整引用、严谨方法

---

<div align="center">
  <h2>🎯 目标：冠军！</h2>
  <p>Built with ❤️ for BAAI Agent for Science Competition 2026</p>
</div>
