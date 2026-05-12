# 🎬 BioAgent Demo视频录制完整指南

## 📽️ 录制带语音讲解的Demo视频（<3分钟）

### 准备工作

#### 1. 安装录制软件
推荐使用 **OBS Studio** (免费开源)
- 下载地址: https://obsproject.com/download
- 安装后打开

#### 2. 配置OBS
- 来源: 点击"+" → 选择"显示器捕获"或"窗口捕获"
- 音频: 确保麦克风已启用并测试音量
- 设置输出格式为MP4

### 录制步骤

#### 步骤1: 打开演示文稿
```
在浏览器中打开: d:\openfang\bioagent\assets\demo_final.html
```

#### 步骤2: 开始录制
1. 在OBS中点击"开始录制"
2. 在浏览器中点击"▶ 自动播放"按钮
3. **同时按照以下语音脚本朗读**

#### 步骤3: 语音讲解脚本（总时长约2分40秒）

---

### 📝 语音脚本（请跟着朗读）

**0:00-0:20 | 第1页 - 项目介绍**
> "大家好！我是来自Team BioAgent的冯亦根。今天我向大家展示我们的参赛作品——BioAgent，一个用于生物信息学研究的自主AI智能体系统。"

**0:20-0:50 | 第2页 - 问题背景**
> "在生物信息学研究中，研究人员需要花费大量时间进行文献检索、数据分析和论文撰写。我们的BioAgent系统通过AI技术，将整个研究流程从数周缩短到数小时。"

**0:50-1:20 | 第3页 - 系统架构**
> "BioAgent包含四个核心模块：文献检索Agent自动搜索PubMed、bioRxiv和arXiv数据库；数据分析Agent执行差异表达分析、通路富集和网络分析；论文撰写Agent自动生成学术论文；实验设计Agent创建验证方案。"

**1:20-1:50 | 第4页 - 运行演示**
> "让我们看一个实际案例。输入研究主题BRCA1突变与乳腺癌，BioAgent自动检索57篇相关文献，识别23个显著差异表达基因，发现5条关键信号通路，并生成完整的学术论文。"

**1:50-2:20 | 第5页 - 结果展示**
> "BioAgent的创新在于将AI智能体技术完整应用于科研流程，实现了真正的自动化研究。系统开源、可复现，显著降低了生物信息学研究的门槛。"

**2:20-2:40 | 第6页 - 团队总结**
> "我们的团队由冯亦根、徐浙君和冯思涵组成。感谢智源大会提供这个平台，BioAgent致力于推动AI辅助科学研究的新范式。谢谢！"

---

#### 步骤4: 完成录制
1. 演讲结束后，在OBS中点击"停止录制"
2. 视频将保存为MP4格式
3. 将视频文件重命名为 `demo.mp4` 并放入 `assets` 文件夹

### 替代方案

如果你不方便自己录音，可以使用以下工具生成AI语音：

1. **微软Azure文本转语音** (免费)
   - 访问: https://azure.microsoft.com/zh-cn/products/ai-services/text-to-speech
   - 输入上述语音脚本
   - 选择中文语音
   - 下载音频文件

2. **剪映专业版** (免费)
   - 导入演示文稿截图
   - 使用"文本朗读"功能
   - 导出为MP4

---

## 📄 海报PDF转换指南

### 方法1: 浏览器直接转换
1. 在浏览器中打开: `d:\openfang\bioagent\assets\poster_final.html`
2. 按 `Ctrl + P` 打开打印对话框
3. 目标打印机选择: "另存为PDF"
4. 纸张大小: A1 横向
5. 边距: 无
6. 点击"保存"
7. 保存为: `poster.pdf`

### 方法2: 使用在线转换工具
1. 访问: https://www.htmltopdf.com/
2. 上传 `poster_final.html`
3. 下载转换后的PDF

---

## 📄 技术报告PDF生成指南

### 使用Overleaf (推荐)
1. 访问: https://www.overleaf.com
2. 注册/登录账号
3. 点击 "New Project" → "Blank Project"
4. 打开文件 `d:\openfang\bioagent\docs\technical_report.tex`
5. 复制全部内容
6. 粘贴到Overleaf的 `main.tex` 中
7. 点击 "Recompile"
8. 下载PDF，保存为 `technical_report.pdf`

### 使用本地LaTeX
如果你安装了TeX Live或MiKTeX:
```bash
cd d:\openfang\bioagent\docs
pdflatex technical_report.tex
```

---

## ✅ 最终提交清单

- [ ] technical_report.pdf (技术报告)
- [ ] poster.pdf (海报)
- [ ] demo.mp4 (Demo视频，<3分钟，带语音)
- [ ] GitHub仓库链接
- [ ] 团队信息
- [ ] 作品简介

### 提交地址
https://baai.org/l/JHNfn

### 截止日期
2026年5月31日

---

## 💡 提示

- 录制语音时请保持环境安静
- 语速适中，约150-180字/分钟
- 视频总时长控制在2分30秒至2分50秒之间
- 确保语音清晰、背景无噪音
