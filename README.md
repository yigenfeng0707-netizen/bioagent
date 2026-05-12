# BioAgent: AI-Powered Research Agent for Bioinformatics

<div align="center">

![BioAgent](./assets/logo.png)

**Autonomous AI Agent for Literature Review, Data Analysis, and Paper Writing in Bioinformatics**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![BAAI Agent for Science Competition](https://img.shields.io/badge/BAAI-Agent4Science-green.svg)](https://baai.org/)

</div>

---

## Overview

BioAgent is an autonomous AI research agent designed specifically for bioinformatics. It integrates large language models with domain-specific tools to automate the entire research workflow:

- **Literature Search & Review**: Automatically search PubMed, arXiv, and bioRxiv
- **Data Analysis**: Perform genomic data analysis, statistical testing, and visualization
- **Paper Writing**: Generate structured academic papers with proper citations
- **Experiment Design**: Suggest experimental protocols and validate hypotheses

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    BioAgent Orchestrator                     │
├──────────┬──────────┬──────────┬──────────┬─────────────────┤
│ Literature│  Data    │  Paper   │Experiment│  Validation     │
│   Agent   │  Agent   │  Agent   │  Agent   │    Agent        │
├──────────┴──────────┴──────────┴──────────┴─────────────────┤
│                   Tool Layer                                 │
│  PubMed API  │  Bioconductor  │  matplotlib  │  LLM APIs    │
├─────────────────────────────────────────────────────────────┤
│                   Knowledge Base                             │
│     Gene Ontology  │  KEGG  │  UniProt  │  ClinVar          │
└─────────────────────────────────────────────────────────────┘
```

## Features

### Core Capabilities
1. **Automated Literature Review**
   - Search across multiple academic databases
   - Summarize key findings
   - Generate citation graphs

2. **Bioinformatics Data Analysis**
   - Differential expression analysis
   - Pathway enrichment (GO, KEGG)
   - Protein-protein interaction networks

3. **Academic Paper Generation**
   - Structured paper writing (IMRAD format)
   - Automatic figure generation
   - Citation management

4. **Reproducible Research**
   - Complete code documentation
   - One-click experiment reproduction
   - Version-controlled analysis pipelines

## Installation

```bash
# Clone the repository
git clone https://github.com/yigenfeng/bioagent.git
cd bioagent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

## Quick Start

```python
from bioagent import BioAgent

# Initialize the agent
agent = BioAgent(api_key="your-openai-api-key")

# Run a complete research workflow
result = agent.run_research_pipeline(
    topic="BRCA1 mutations in breast cancer",
    databases=["pubmed", "biorxiv"],
    analysis_type="differential_expression",
    output_format="paper"
)

# Generate paper
paper = agent.generate_paper(result)
paper.save("output/research_paper.md")
```

## Usage Examples

### 1. Literature Review

```python
from bioagent.agents import LiteratureAgent

lit_agent = LiteratureAgent()
results = lit_agent.search(
    query="CRISPR gene editing cancer therapy",
    databases=["pubmed", "biorxiv"],
    max_results=50
)
summary = lit_agent.summarize(results)
print(summary)
```

### 2. Data Analysis

```python
from bioagent.agents import DataAnalysisAgent

data_agent = DataAnalysisAgent()
analysis = data_agent.run_analysis(
    data_file="data/expression_matrix.csv",
    analysis_type="differential_expression",
    method="DESeq2"
)
analysis.plot_volcano("output/volcano_plot.png")
```

### 3. Paper Generation

```python
from bioagent.agents import PaperWritingAgent

paper_agent = PaperWritingAgent()
paper = paper_agent.write_paper(
    title="Comprehensive Analysis of BRCA1 Mutations",
    literature_review=literature_summary,
    analysis_results=analysis_results,
    format="iclr"
)
paper.save("output/final_paper.pdf")
```

## Project Structure

```
bioagent/
├── src/
│   ├── bioagent/
│   │   ├── __init__.py
│   │   ├── orchestrator.py      # Main agent coordinator
│   │   ├── config.py            # Configuration management
│   │   └── utils.py             # Utility functions
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── literature_agent.py  # Literature search and review
│   │   ├── data_agent.py        # Data analysis agent
│   │   ├── paper_agent.py       # Paper writing agent
│   │   └── experiment_agent.py  # Experiment design agent
│   ├── models/
│   │   ├── __init__.py
│   │   ├── llm_client.py        # LLM API client
│   │   └── prompts.py           # Prompt templates
│   └── services/
│       ├── __init__.py
│       ├── pubmed_service.py    # PubMed API service
│       ├── biorxiv_service.py   # bioRxiv API service
│       └── kegg_service.py      # KEGG pathway service
├── tests/
│   ├── test_literature_agent.py
│   ├── test_data_agent.py
│   └── test_paper_agent.py
├── docs/
│   ├── API.md
│   └── USER_GUIDE.md
├── templates/
│   └── paper_template.tex
├── requirements.txt
├── setup.py
└── README.md
```

## Competition Information

This project was developed for the **BAAI Agent for Science Competition 2026**.

### Team Members
- **Yigen Feng** (冯亦根) - Project Lead & Architecture
- **Zhejun Xu** (徐浙君) - Algorithm Development
- **Sihan Feng** (冯思涵) - Data Analysis & Validation

### Submission Materials
- Technical Report: `docs/technical_report.pdf`
- Poster: `assets/poster.pdf`
- Demo Video: `assets/demo.mp4`
- Code Repository: https://github.com/yigenfeng/bioagent

## Reproducibility

All experiments can be reproduced by running:

```bash
# Run complete pipeline
python -m bioagent run --config configs/default.yaml

# Run specific module
python -m bioagent test --module literature
```

## Technical Stack

- **Language**: Python 3.10+
- **LLM Framework**: LangChain, OpenAI API
- **Bioinformatics**: Biopython, scanpy, DESeq2
- **Visualization**: matplotlib, seaborn, plotly
- **Data Processing**: pandas, numpy, scipy
- **API Integration**: requests, aiohttp

## Citation

```bibtex
@misc{bioagent2026,
  title={BioAgent: An AI-Powered Research Agent for Bioinformatics},
  author={Feng, Yigen and Xu, Zhejun and Feng, Sihan},
  year={2026},
  publisher={GitHub},
  url={https://github.com/yigenfeng/bioagent}
}
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contact

For questions or collaboration inquiries:
- Email: yigen.feng0707@gmail.com
- GitHub: [@yigenfeng](https://github.com/yigenfeng)

---

<div align="center">
  <sub>Built with ❤️ for the BAAI Agent for Science Competition 2026</sub>
</div>
