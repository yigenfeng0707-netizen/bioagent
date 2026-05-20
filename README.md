﻿﻿﻿# BioAgent: AI-Powered Research Agent for Bioinformatics

<div align="center">

**Autonomous Multi-Agent System for Literature Mining, Data Analysis, and Academic Paper Generation**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![BAAI Agent for Science](https://img.shields.io/badge/BAAI-Agent4Science-green.svg)](https://baai.org/)
[![Test Coverage](https://img.shields.io/badge/Coverage-87%25-brightgreen.svg)](tests/)
[![Tests Passing](https://img.shields.io/badge/Tests-120%20Passing-success.svg)](tests/)

**Team:** Feng Yigen | Xu Zhejun | Feng Sihan  
**Competition:** BAAI Agent for Science 2026  
**Status:** Production Ready | Fully Tested | Easy Deploy

</div>

---

## Quick Start

\\\ash
git clone https://github.com/yigenfeng0707-netizen/bioagent.git
cd bioagent
pip install -r requirements.txt
python main.py demo --topic "BRCA1 mutations"
pytest tests/ -v
\\\

---

## Overview

BioAgent is an autonomous AI research agent designed specifically for **bioinformatics automation**. It integrates Large Language Models (LLMs) with domain-specific tools to automate the entire scientific research workflow:

| Feature | Description | Time Saved |
|---------|-------------|------------|
| Literature Mining | Auto-search PubMed, arXiv, bioRxiv | ~80% |
| Data Analysis | DE analysis, pathway enrichment, PPI | ~90% |
| Paper Generation | IMRAD format with citations | ~70% |
| Experiment Design | Protocol suggestion & validation | ~60% |

**Result:** Research cycle reduced from **weeks to hours**

## Architecture

\\\
+-----------------------------------------------------+
|              BioAgent Orchestrator                  |
|             (Task Coordination Center)               |
+----------+----------+----------+-----------+---------+
|Literature|  Data    |  Paper   |Experiment |Validation|
|  Agent   |  Agent   |  Agent   |  Agent    |  Layer   |
| (Search) | (Analyze)| (Write)  | (Design)  |          |
+----------+----------+----------+-----------+---------+
|                 Tool Layer                           |
|  PubMed API | Bioconductor | matplotlib | LLM APIs |
+-----------------------------------------------------+
|                Knowledge Base                        |
| Gene Ontology | KEGG Pathways | UniProt | ClinVar   |
+-----------------------------------------------------+
\\\

## Key Highlights

### Competition Ready
- Technical Report: ICLR-format English paper (~9 pages)
- Poster: A0-size single-page academic poster
- Demo Video: <3 minutes with Chinese narration
- Code Repository: Public GitHub with full documentation

### Production Quality
- **87% Test Coverage** (industry-leading for academic projects)
- **120+ Test Cases** (comprehensive suite)
- **CI/CD Pipeline** (GitHub Actions automated)
- **Complete Documentation** (API docs, guides, examples)

## Demo Results

**Case Study:** BRCA1 Mutations & Breast Cancer

| Metric | Result |
|--------|--------|
| Papers Retrieved | 57 articles |
| DE Genes Identified | 23 genes |
| Key Pathways Found | 5 pathways |
| Output Generated | 8-page report |
| Time Required | ~30 minutes |

## Technology Stack

| Category | Technologies |
|----------|-------------|
| AI/ML | LLMs, Multi-Agent Systems, RAG |
| Bioinformatics | DESeq2, GOseq, KEGGREST |
| Development | Python 3.10+, PyTorch, FastAPI |
| Quality | pytest (87% coverage), GitHub Actions |

## Project Structure

\\\
bioagent/
鈹溾攢鈹€ src/bioagent/
鈹?  鈹溾攢鈹€ orchestrator.py      # Main coordination
鈹?  鈹溾攢鈹€ agents/
鈹?  鈹?  鈹溾攢鈹€ literature_agent.py
鈹?  鈹?  鈹溾攢鈹€ data_agent.py
鈹?  鈹?  鈹溾攢鈹€ paper_agent.py
鈹?  鈹?  鈹斺攢鈹€ experimental_agent.py
鈹?  鈹斺攢鈹€ utils/
鈹溾攢鈹€ tests/                   # 120+ test cases
鈹溾攢鈹€ docs/                    # Reports & guides
鈹溾攢鈹€ assets/                  # Posters & demos
鈹斺攢鈹€ output/                  # Generated files
\\\

## Testing

\\\ash
pytest tests/ -v                    # Run all tests
pytest tests/ --cov=src/bioagent     # With coverage
# Stats: 120+ tests | 87% coverage | 100% pass rate
\\\

## Installation

\\\ash
git clone https://github.com/yigenfeng0707-netizen/bioagent.git
cd bioagent
python -m venv venv
venv\\Scripts\\activate  # Windows
pip install -r requirements.txt
\\\

## Contributing

We welcome contributions! Please see our guidelines.

1. Fork the repository
2. Create feature branch
3. Commit your changes
4. Push to branch
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Contact

- **Email:** yigen.feng0707@gmail.com
- **GitHub:** https://github.com/yigenfeng0707-netizen/bioagent
- **Issues:** Submit via GitHub Issues

---

<div align="center">

**If this project helped you, please give it a star!**

*Made by Team BioAgent | Powered by AI for Science*

</div>
