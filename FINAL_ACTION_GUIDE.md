# 🎯 BioAgent 最终提交材料操作指南

## 📋 任务清单（请按顺序完成）

---

## ✅ 任务1: 生成海报PDF（5分钟）

### 方法A: 使用浏览器打印（推荐）

1. **打开海报文件**
   - 文件位置: `d:\openfang\bioagent\assets\poster_pdf.html`
   - 已在浏览器中打开

2. **打印为PDF**
   - 按 `Ctrl + P`
   - 设置选项：
     - **目标打印机**: 另存为PDF / Save as PDF
     - **纸张大小**: A1 横向（或最大可用尺寸）
     - **边距**: 无 / None
     - **背景图形**: ✓ 勾选（重要！）
   - 点击"保存"
   - 保存为: `d:\openfang\bioagent\assets\poster.pdf`

### 方法B: 使用在线转换工具
1. 访问 https://www.html2pdfrocket.com/
2. 粘贴HTML代码或上传文件
3. 下载PDF

---

## ✅ 任务2: 生成技术报告PDF（10分钟）

### 使用Overleaf在线编译（推荐）

1. **打开Overleaf**
   - 访问: https://www.overleaf.com
   - 登录或注册账号

2. **创建项目**
   - 点击 "New Project" → "Blank Project"
   - 命名为 "BioAgent Technical Report"

3. **复制LaTeX代码**
   - 打开文件: `d:\openfang\bioagent\docs\technical_report.tex`
   - 全选并复制内容
   - 粘贴到Overleaf的 `main.tex` 中

4. **下载ICLR模板**
   - 访问: https://www.overleaf.com/read/bvsdjzdttszt#4023ef (比赛官方模板)
   - 将代码适配到官方模板

5. **编译并下载**
   - 点击 "Recompile"
   - 检查无误后下载PDF
   - 保存为: `d:\openfang\bioagent\docs\technical_report.pdf`

---

## ✅ 任务3: 录制带语音讲解的Demo视频（15分钟）

### 方案A: 使用OBS Studio录制（推荐）

#### 1. 安装OBS Studio
- 下载: https://obsproject.com/download
- 安装并打开

#### 2. 配置OBS
- 添加来源: "+" → "窗口捕获" → 选择浏览器窗口
- 音频设置:
  - 设置 → 音频
  - 麦克风/辅助音频: 选择你的麦克风
  - 测试麦克风确保音量正常

#### 3. 准备演示文稿
- 打开文件: `d:\openfang\bioagent\assets\demo_final.html`
- 在浏览器中全屏显示（按F11）

#### 4. 录制视频（跟着语音脚本朗读）

**点击"▶ 自动播放"按钮后，按以下脚本朗读：**

---

**第1页 (0:00-0:20)**
> "大家好！我是来自Team BioAgent的冯亦根。今天我向大家展示我们的参赛作品——BioAgent，一个用于生物信息学研究的自主AI智能体系统。"

**第2页 (0:20-0:50)**
> "在生物信息学研究中，研究人员需要花费大量时间进行文献检索、数据分析和论文撰写。我们的BioAgent系统通过AI技术，将整个研究流程从数周缩短到数小时。"

**第3页 (0:50-1:20)**
> "BioAgent包含四个核心模块：文献检索Agent自动搜索PubMed、bioRxiv和arXiv数据库；数据分析Agent执行差异表达分析、通路富集和网络分析；论文撰写Agent自动生成学术论文；实验设计Agent创建验证方案。"

**第4页 (1:20-1:50)**
> "让我们看一个实际案例。输入研究主题BRCA1突变与乳腺癌，BioAgent自动检索57篇相关文献，识别23个显著差异表达基因，发现5条关键信号通路，并生成完整的学术论文。"

**第5页 (1:50-2:20)**
> "BioAgent的创新在于将AI智能体技术完整应用于科研流程，实现了真正的自动化研究。系统开源、可复现，显著降低了生物信息学研究的门槛。"

**第6页 (2:20-2:40)**
> "我们的团队由冯亦根、徐浙君和冯思涵组成。感谢智源大会提供这个平台，BioAgent致力于推动AI辅助科学研究的新范式。谢谢！"

---

#### 5. 保存视频
- 停止录制
- 视频文件保存为: `d:\openfang\bioagent\assets\demo.mp4`
- 确认时长在2:30-2:50之间

### 方案B: 使用剪映（适合不熟悉OBS的用户）

1. 下载剪映专业版: https://www.jianying.com/
2. 使用"图文成片"功能
3. 导入每页截图
4. 添加AI配音（使用上述脚本）
5. 导出为MP4格式

---

## ✅ 任务4: 推送代码到GitHub（5分钟）

### 步骤：

```powershell
# 1. 进入项目目录
cd d:\openfang\bioagent

# 2. 登录GitHub CLI（如果还未登录）
gh auth login
# 选择 GitHub.com → HTTPS → Login with browser

# 3. 创建远程仓库并推送
gh repo create bioagent --public --source=. --push

# 或使用传统方式：
# 在GitHub网站创建仓库后：
git remote add origin https://github.com/yigenfeng/bioagent.git
git branch -M main
git push -u origin main
```

---

## ✅ 任务5: 提交到官方系统（10分钟）

### 提交地址
👉 https://baai.org/l/JHNfn

### 准备提交材料

#### 1. 基础信息
- **作品名称**: BioAgent: An Autonomous AI Research Agent for Automated Bioinformatics Discovery
- **团队名称**: Team BioAgent
- **团队成员**: 冯亦根、徐浙君、冯思涵
- **联系邮箱**: yigen.feng0707@gmail.com

#### 2. 作品简介（复制以下内容）
```
BioAgent is an autonomous AI research agent that automates the entire bioinformatics research workflow from literature review to paper generation. Integrating large language models with domain-specific bioinformatics tools, it performs multi-database literature mining, automated data analysis, and structured academic paper generation, significantly accelerating scientific discovery while ensuring reproducibility.
```

#### 3. Agent核心科研应用与价值
```
BioAgent addresses the bottleneck in bioinformatics research by automating time-consuming tasks:

1. Literature Mining: Searches PubMed, bioRxiv, arXiv automatically
2. Data Analysis: Performs DE analysis, pathway enrichment, network analysis
3. Paper Writing: Generates IMRAD-format papers with citations
4. Experiment Design: Creates validation protocols

Value: Reduces research cycle from weeks to hours, enables reproducible research, democratizes bioinformatics analysis.
```

#### 4. 上传文件
- ✅ 技术报告PDF: `docs/technical_report.pdf`
- ✅ Poster海报PDF: `assets/poster.pdf`
- ✅ Demo视频MP4: `assets/demo.mp4`

#### 5. 代码仓库链接
```
https://github.com/yigenfeng/bioagent
```

---

## 📊 最终检查清单

提交前请确认：

- [ ] 技术报告PDF已生成（英文，≤9页，ICLR格式）
- [ ] Poster海报PDF已生成（单页，包含所有要求内容）
- [ ] Demo视频MP4已录制（<3分钟，带中文语音讲解）
- [ ] 代码已推送到GitHub仓库
- [ ] 所有文件已检查无误
- [ ] 提交信息已准备完整

---

## 🎯 提交后操作

1. **确认邮件**: 发送确认邮件到 yzbai@baai.ac.cn
2. **加入群组**: 加入活动答疑群
3. **小红书打卡**: 发布作品参与 #AI4S智源大会论坛 话题
4. **准备展示**: 准备6月12-13日的现场展示

---

## 📞 需要帮助？

- 官方邮箱: yzbai@baai.ac.cn
- 项目文件: `d:\openfang\bioagent\`
- GitHub: https://github.com/yigenfeng/bioagent

---

<div align="center">

# 🏆 祝你成功！

**目标：冠军！**

</div>
