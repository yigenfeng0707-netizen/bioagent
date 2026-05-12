# BioAgent Submission Guide - BAAI Agent for Science 2026

## Team Information
- **Yigen Feng (冯亦根)** - Project Lead & Architecture Design
- **Zhejun Xu (徐浙君)** - Algorithm Development
- **Sihan Feng (冯思涵)** - Data Analysis & Validation
- **Email:** yigen.feng0707@gmail.com
- **GitHub:** https://github.com/yigenfeng/bioagent

---

## Submission Checklist

### 1. Technical Report (40 points)
- [x] English language
- [x] ≤9 pages
- [x] ICLR template format
- [x] Contains: Abstract, Introduction, Related Work, Methodology, Results, Discussion, Conclusion
- [x] Contains: Equations, algorithms, tables, figures
- [x] 30+ references in APA format

**Conversion to PDF:**
1. Open `docs/technical_report_final.html` in Chrome/Edge browser
2. Press `Ctrl+P` to open print dialog
3. Select "Save as PDF" as destination
4. Paper size: A4
5. Margins: Default
6. Check "Background graphics"
7. Click "Save" → Save as `technical_report.pdf`

### 2. Poster (20 points)
- [x] Contains project name
- [x] Contains core functions
- [x] Contains technical highlights
- [x] Contains application value
- [x] Contains team information
- [x] Beautiful design, tech-style

**Conversion to PDF:**
1. Open `assets/poster_pdf.html` in Chrome/Edge browser
2. Press `Ctrl+P` to open print dialog
3. Select "Save as PDF" as destination
4. Paper size: A1
5. Orientation: Landscape
6. Margins: None
7. Check "Background graphics"
8. Click "Save" → Save as `poster.pdf`

### 3. Demo Video (20 points)
- [x] Duration ≤3 minutes (approx. 2min 40sec)
- [x] With voice narration (Chinese)
- [x] Subtitles do not cover main content

**Recording to MP4:**
1. Open `assets/demo_with_voice.html` in Chrome/Edge browser
2. Start screen recording:
   - Windows: Press `Win+Alt+R` (Xbox Game Bar)
   - Or use OBS Studio / browser extension
3. Click "自动播放(带语音)" button
4. Wait for auto-play to complete (~2min 40sec)
5. Stop recording: Press `Win+Alt+R`
6. Video saved to: `Videos\Captures\` folder
7. Rename to `demo.mp4` and place in submission folder

### 4. Code Repository (20 points)
- [x] Public GitHub repository
- [x] Complete source code
- [x] Runnable with instructions
- [x] Documentation included

**GitHub Submission:**
1. Create repository at: https://github.com/new
2. Repository name: `bioagent`
3. Set as Public
4. Push code:
```bash
git init
git add .
git commit -m "Initial commit - BioAgent for BAAI 2026"
git branch -M main
git remote add origin https://github.com/yigenfeng/bioagent.git
git push -u origin main
```

---

## Final Submission

Upload to: https://baai.org/l/JHNfn

**Required files:**
- `technical_report.pdf`
- `poster.pdf`
- `demo.mp4`
- GitHub repository URL

---

## Quick Start Guide

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run Demo
```bash
python main.py demo --topic "BRCA1 mutations"
```

### Run Full Pipeline
```bash
python main.py run --config configs/default.yaml
```

### Run Tests
```bash
python -m pytest tests/
```

---

## Scoring Requirements Alignment

| Category | Points | Status |
|----------|--------|--------|
| Technical Report | 40 | ✅ Ready |
| Poster | 20 | ✅ Ready |
| Demo Video | 20 | ✅ Ready |
| Code Repository | 20 | ✅ Ready |
| **Total** | **100** | **✅ Complete** |
