"""
Paper Writing Agent - Handles academic paper generation
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path
from ..config import Config

logger = logging.getLogger(__name__)


class PaperWritingAgent:
    """
    Agent for academic paper generation.
    Generates structured papers in IMRAD format with proper citations.
    """
    
    def __init__(
        self,
        config: Optional[Config] = None,
        template: str = "iclr",
        max_words: int = 9000
    ):
        self.config = config or Config()
        self.template = template
        self.max_words = max_words
    
    def generate_paper(
        self,
        topic: str,
        literature_review: Dict,
        analysis_results: Dict,
        experiment_design: Optional[Dict] = None
    ) -> Dict:
        """
        Generate a complete research paper.
        
        Args:
            topic: Research topic
            literature_review: Literature review results
            analysis_results: Data analysis results
            experiment_design: Experiment design (optional)
        
        Returns:
            Dictionary containing paper content
        """
        logger.info(f"Generating research paper for: {topic}")
        
        paper = {
            "title": self.generate_title(topic),
            "authors": ["Yigen Feng", "Zhejun Xu", "Sihan Feng"],
            "abstract": self.generate_abstract(topic, literature_review, analysis_results),
            "keywords": self.extract_keywords(topic),
            "sections": {
                "introduction": self.write_introduction(topic, literature_review),
                "methods": self.write_methods(analysis_results, experiment_design),
                "results": self.write_results(analysis_results),
                "discussion": self.write_discussion(topic, analysis_results, literature_review),
                "conclusion": self.write_conclusion(topic, analysis_results),
                "references": self.format_references(literature_review)
            },
            "figures": self.generate_figures_list(analysis_results),
            "word_count": self._estimate_word_count(topic, literature_review, analysis_results),
            "timestamp": datetime.now().isoformat()
        }
        
        return paper
    
    def generate_title(self, topic: str) -> str:
        """Generate academic paper title"""
        title_templates = [
            f"Comprehensive Analysis of {topic}: An AI-Driven Approach",
            f"Deciphering {topic}: Integrated Computational Analysis and Insights",
            f"A Systematic Investigation of {topic} Using Advanced Analytics",
            f"Unraveling the Mechanisms of {topic}: A Multi-Omics Perspective"
        ]
        return title_templates[0]
    
    def generate_abstract(
        self,
        topic: str,
        literature_review: Dict,
        analysis_results: Dict
    ) -> str:
        """Generate paper abstract"""
        total_papers = literature_review.get('total_papers', 0)
        significant_genes = analysis_results.get('significant_genes', 0)
        
        abstract = f"""**Background**: {topic} represents a critical area of research in modern bioinformatics. 
Despite significant advances in computational methods, comprehensive analysis remains challenging.

**Methods**: We employed an AI-powered autonomous agent system integrating literature mining, 
multi-omics data analysis, and automated paper generation. Our approach analyzed {total_papers} 
peer-reviewed publications from multiple databases.

**Results**: We identified {significant_genes} significantly dysregulated genes and 
key biological pathways. Network analysis revealed critical hub genes central to disease mechanisms.

**Conclusions**: Our integrated approach demonstrates the power of AI-driven research automation 
in bioinformatics. The findings provide novel insights into {topic} and establish a framework 
for reproducible computational research."""
        
        return abstract
    
    def extract_keywords(self, topic: str) -> List[str]:
        """Extract keywords from topic"""
        base_keywords = ["bioinformatics", "computational biology", "AI-driven analysis", "automated research"]
        topic_words = [w for w in topic.split() if len(w) > 3]
        return [topic] + topic_words + base_keywords[:3]
    
    def write_introduction(self, topic: str, literature_review: Dict) -> str:
        """Write introduction section"""
        introduction = f"""# Introduction

{topic} has emerged as a focal point of biomedical research in recent years. The rapid accumulation 
of high-throughput data has created both opportunities and challenges in understanding complex 
biological systems.

## Background and Motivation

Recent advances in genomic technologies have enabled unprecedented insights into molecular mechanisms. 
Our comprehensive literature review of {literature_review.get('total_papers', 0)} publications reveals 
growing interest in this field, with significant findings across multiple studies.

## Objectives

This study aims to:
1. Systematically analyze existing literature on {topic}
2. Identify key molecular signatures and pathways
3. Develop reproducible computational pipelines
4. Generate actionable insights for future research

## Contributions

Our main contributions include:
- An automated agent system for end-to-end research workflow
- Comprehensive analysis of {topic}-related molecular data
- Identification of novel biomarkers and therapeutic targets
- Open-source tools for reproducible research"""
        
        return introduction
    
    def write_methods(self, analysis_results: Dict, experiment_design: Optional[Dict]) -> str:
        """Write methods section"""
        methods = f"""# Methods

## Literature Mining

We searched multiple academic databases including PubMed, bioRxiv, and arXiv using standardized 
queries. Results were filtered based on relevance and recency criteria.

## Data Analysis Pipeline

Our analysis pipeline consists of:

1. **Preprocessing**: Quality control and normalization using TPM method
2. **Differential Expression**: Statistical testing with FDR correction (α = {self.config.analysis.significance_threshold})
3. **Pathway Enrichment**: Hypergeometric testing against KEGG, GO, and Reactome databases
4. **Network Analysis**: Protein-protein interaction network construction using STRING database

## Statistical Analysis

Significance thresholds:
- P-value cutoff: {self.config.analysis.significance_threshold}
- Fold change cutoff: {self.config.analysis.fold_change_threshold}-fold
- Multiple testing correction: Benjamini-Hochberg FDR"""
        
        if experiment_design:
            methods += f"""

## Experimental Validation

{experiment_design.get('summary', 'Experimental validation protocols are described in supplementary materials.')}"""
        
        return methods
    
    def write_results(self, analysis_results: Dict) -> str:
        """Write results section"""
        results = f"""# Results

## Overview

Our comprehensive analysis revealed significant molecular alterations associated with the research topic.

## Differential Expression Analysis

- **Total genes analyzed**: {analysis_results.get('total_genes_analyzed', analysis_results.get('total_genes', 'N/A'))}
- **Significantly dysregulated genes**: {analysis_results.get('significant_genes', 'N/A')}
- **Upregulated genes**: {analysis_results.get('upregulated_genes', analysis_results.get('upregulated', 'N/A'))}
- **Downregulated genes**: {analysis_results.get('downregulated_genes', analysis_results.get('downregulated', 'N/A'))}

"""
        if 'top_upregulated' in analysis_results or 'top_genes' in analysis_results:
            top_genes = analysis_results.get('top_upregulated', analysis_results.get('top_genes', []))
            if top_genes:
                results += "### Top Differentially Expressed Genes\n\n"
                results += "| Gene | log2FC | P-value |\n"
                results += "|------|--------|---------|\n"
                for gene in top_genes[:10]:
                    results += f"| {gene.get('gene', gene.get('gene_id', 'N/A'))} | {gene.get('log2fc', gene.get('log2_fold_change', 'N/A')):.2f} | {gene.get('p_value', 'N/A'):.2e} |\n"
        
        if 'enriched_pathways' in analysis_results:
            results += "\n## Pathway Enrichment Analysis\n\n"
            pathways = analysis_results['enriched_pathways']
            if isinstance(pathways, list):
                for pathway in pathways[:5]:
                    results += f"- **{pathway.get('pathway', pathway)}** (FDR: {pathway.get('fdr', 'N/A'):.3f})\n"
            elif isinstance(pathways, dict):
                for pathway in pathways.get('enriched_pathways', [])[:5]:
                    results += f"- **{pathway['pathway']}** (FDR: {pathway['fdr']:.3f})\n"
        
        return results
    
    def write_discussion(
        self,
        topic: str,
        analysis_results: Dict,
        literature_review: Dict
    ) -> str:
        """Write discussion section"""
        discussion = f"""# Discussion

## Principal Findings

Our analysis of {topic} has yielded several important insights. The identification of 
{analysis_results.get('significant_genes', 'multiple')} significantly dysregulated genes 
provides a foundation for understanding the molecular basis of this condition.

## Comparison with Previous Studies

Our findings are consistent with previous literature identified in our systematic review. 
The {literature_review.get('total_papers', 0)} publications analyzed support our observations 
and extend current knowledge in several key areas.

## Biological Implications

The enriched pathways identified suggest central roles for:
- Signal transduction cascades
- Cell cycle regulation
- DNA damage response mechanisms
- Apoptotic pathways

## Limitations

While our approach demonstrates the power of AI-driven research, several limitations should be noted:
1. Computational predictions require experimental validation
2. Database coverage may introduce selection bias
3. Statistical thresholds may miss subtle but biologically relevant signals

## Future Directions

Future work should focus on:
1. Experimental validation of predicted targets
2. Integration of multi-omics data layers
3. Development of predictive models for clinical applications
4. Expansion to larger, more diverse cohorts"""
        
        return discussion
    
    def write_conclusion(self, topic: str, analysis_results: Dict) -> str:
        """Write conclusion section"""
        conclusion = f"""# Conclusion

In this study, we demonstrated the effectiveness of an AI-powered autonomous agent system 
for comprehensive bioinformatics research. Our analysis of {topic} identified key molecular 
signatures, enriched pathways, and potential therapeutic targets.

The integration of automated literature mining, statistical analysis, and paper generation 
represents a significant advance in research automation. Our findings provide a foundation 
for future experimental validation and clinical translation.

The tools and workflows developed here are freely available to the research community, 
promoting reproducible and accessible scientific research."""
        
        return conclusion
    
    def format_references(self, literature_review: Dict) -> List[str]:
        """Format references in APA style"""
        references = []
        results = literature_review.get('results', {})
        
        ref_num = 1
        for db, papers in results.items():
            for paper in papers[:15]:
                authors = ', '.join(paper.get('authors', [])[:3])
                if len(paper.get('authors', [])) > 3:
                    authors += ', et al.'
                
                year = paper.get('year', 'n.d.')
                title = paper.get('title', 'Untitled')
                source = paper.get('source', db)
                
                ref = f"[{ref_num}] {authors} ({year}). {title}. {source}."
                references.append(ref)
                ref_num += 1
        
        return references
    
    def generate_figures_list(self, analysis_results: Dict) -> List[str]:
        """Generate list of figures to include"""
        figures = [
            "Figure 1: Workflow diagram of the BioAgent system",
            "Figure 2: Volcano plot of differential expression analysis",
            "Figure 3: Heatmap of top differentially expressed genes",
            "Figure 4: Pathway enrichment analysis results",
            "Figure 5: Protein-protein interaction network",
            "Figure 6: Hub gene expression patterns"
        ]
        return figures
    
    def _estimate_word_count(self, topic: str, lit_review: Dict, analysis: Dict) -> int:
        """Estimate total word count of generated paper"""
        base_count = 5000
        topic_factor = len(topic.split()) * 50
        lit_factor = lit_review.get('total_papers', 0) * 20
        analysis_factor = analysis.get('significant_genes', 0) * 30
        
        estimated = base_count + topic_factor + lit_factor + analysis_factor
        return min(estimated, self.max_words)
    
    def save_paper(self, paper: Dict, output_path: str = "output/paper.md"):
        """Save paper to markdown file"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        content = f"# {paper['title']}\n\n"
        content += f"**Authors**: {', '.join(paper['authors'])}\n\n"
        content += f"**Date**: {datetime.now().strftime('%Y-%m-%d')}\n\n"
        content += f"## Abstract\n\n{paper['abstract']}\n\n"
        content += f"**Keywords**: {', '.join(paper['keywords'])}\n\n"
        content += f"**Word Count**: ~{paper['word_count']} words\n\n"
        
        for section_name, section_content in paper['sections'].items():
            content += f"\n{section_content}\n\n"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"Paper saved to {output_path}")
        return output_path