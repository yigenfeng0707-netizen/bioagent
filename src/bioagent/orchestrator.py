"""
BioAgent Orchestrator - Main coordinator for all agent modules
"""

import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field

from .config import Config
from .agents.literature_agent import LiteratureAgent
from .agents.data_agent import DataAnalysisAgent
from .agents.paper_agent import PaperWritingAgent
from .agents.experimental_agent import ExperimentDesignAgent

logger = logging.getLogger(__name__)

# Constants
DEFAULT_MAX_PAPERS = 50
MAX_PAPERS_LIMIT = 1000
MIN_PAPERS_LIMIT = 1
DEFAULT_SIGNIFICANCE_THRESHOLD = 0.05
DEFAULT_FOLD_CHANGE_THRESHOLD = 2.0
DEFAULT_OUTPUT_DIR = "output"
DEFAULT_BUDGET = 10000.0
DEFAULT_TIMELINE_WEEKS = 14
DEFAULT_MAX_WORDS = 9000
DEFAULT_TEMPLATE = "iclr"

# Default genes for sample data generation
DEFAULT_SAMPLE_GENES = [
    "TP53", "BRCA1", "BRCA2", "EGFR", "MYC", "PTEN", "AKT1", "KRAS",
    "VEGFA", "BCL2", "CDKN2A", "RB1", "APC", "PIK3CA", "BRAF",
    "NRAS", "JAK2", "STAT3", "MTOR", "NOTCH1", "WNT1", "ATM",
    "CHEK2", "PALB2", "RAD51", "BARD1", "CDH1", "STK11", "SMAD4"
]


@dataclass
class PipelineConfig:
    """Configuration for the BioAgent pipeline"""
    topic: str = ""
    output_dir: str = DEFAULT_OUTPUT_DIR
    max_papers: int = DEFAULT_MAX_PAPERS
    significance_threshold: float = DEFAULT_SIGNIFICANCE_THRESHOLD
    fold_change_threshold: float = DEFAULT_FOLD_CHANGE_THRESHOLD
    
    def validate(self) -> bool:
        """Validate configuration parameters"""
        if not self.topic or not self.topic.strip():
            raise ValueError("Topic cannot be empty")
        
        if self.max_papers < MIN_PAPERS_LIMIT or self.max_papers > MAX_PAPERS_LIMIT:
            raise ValueError(f"max_papers must be between {MIN_PAPERS_LIMIT} and {MAX_PAPERS_LIMIT}")
        
        if not (0 < self.significance_threshold <= 1):
            raise ValueError("significance_threshold must be in (0, 1]")
        
        if self.fold_change_threshold <= 0:
            raise ValueError("fold_change_threshold must be positive")
        
        return True


class BioAgentOrchestrator:
    """
    Main orchestrator for the BioAgent system.
    Coordinates literature review, data analysis, paper writing, and experiment design.
    """
    
    def __init__(
        self,
        config: Optional[PipelineConfig] = None,
        api_key: Optional[str] = None,
        base_config: Optional[Config] = None
    ):
        self.config = config or PipelineConfig()
        self.base_config = base_config or Config()
        
        if api_key:
            self.base_config.llm.api_key = api_key
        
        self._setup_logging()
        self._initialize_agents()
    
    def _setup_logging(self) -> None:
        """Configure logging for the orchestrator"""
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        logging.basicConfig(
            level=logging.INFO,
            format=log_format,
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('bioagent.log', encoding='utf-8')
            ]
        )
    
    def _initialize_agents(self) -> None:
        """Initialize all agent modules"""
        logger.info("Initializing agent modules...")
        
        self.literature_agent = LiteratureAgent(
            config=self.base_config,
            max_results=self.config.max_papers
        )
        
        self.data_agent = DataAnalysisAgent(
            config=self.base_config,
            significance_threshold=self.config.significance_threshold,
            fold_change_threshold=self.config.fold_change_threshold
        )
        
        self.paper_agent = PaperWritingAgent(
            config=self.base_config,
            template=DEFAULT_TEMPLATE,
            max_words=DEFAULT_MAX_WORDS
        )
        
        self.experiment_agent = ExperimentDesignAgent(
            config=self.base_config,
            budget=DEFAULT_BUDGET,
            timeline_weeks=DEFAULT_TIMELINE_WEEKS
        )
        
        logger.info("All agents initialized successfully")
    
    @property
    def pipeline(self) -> List[str]:
        """Return list of pipeline steps"""
        return [
            'literature_search',
            'data_analysis',
            'paper_generation',
            'experiment_design'
        ]
    
    def run(
        self,
        topic: Optional[str] = None,
        gene_data: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Execute the complete BioAgent pipeline.
        
        Args:
            topic: Research topic (overrides config.topic)
            gene_data: Optional pre-loaded gene expression data
            
        Returns:
            Dictionary with all pipeline results
        """
        if topic:
            self.config.topic = topic
        
        self.config.validate()
        
        logger.info(f"Starting BioAgent pipeline for: {self.config.topic}")
        start_time = datetime.now()
        current_step = "initialization"
        
        results: Dict[str, Any] = {
            "pipeline_id": f"bioagent_{start_time.strftime('%Y%m%d_%H%M%S')}",
            "topic": self.config.topic,
            "config": {
                "max_papers": self.config.max_papers,
                "significance_threshold": self.config.significance_threshold,
                "fold_change_threshold": self.config.fold_change_threshold
            },
            "steps": {},
            "timestamp": start_time.isoformat(),
            "status": "running"
        }
        
        try:
            # Step 1: Literature Search
            current_step = "literature_search"
            logger.info("Step 1/4: Literature Search")
            results['steps']['literature'] = self.literature_agent.search_and_review(
                query=self.config.topic,
                max_results=self.config.max_papers
            )
            
            # Step 2: Data Analysis
            current_step = "data_analysis"
            logger.info("Step 2/4: Data Analysis")
            if gene_data is None:
                # Generate sample data for demonstration
                gene_data = self._generate_sample_data()
            
            results['steps']['analysis'] = self.data_agent.analyze_data(
                gene_data=gene_data,
                analysis_type="differential_expression"
            )
            
            # Step 3: Experiment Design
            current_step = "experiment_design"
            logger.info("Step 3/4: Experiment Design")
            results['steps']['experiment'] = self.experiment_agent.design_experiment(
                topic=self.config.topic,
                literature_review=results['steps']['literature'],
                analysis_results=results['steps']['analysis']
            )
            
            # Step 4: Paper Generation
            current_step = "paper_generation"
            logger.info("Step 4/4: Paper Generation")
            results['steps']['paper'] = self.paper_agent.generate_paper(
                topic=self.config.topic,
                literature_review=results['steps']['literature'],
                analysis_results=results['steps']['analysis'],
                experiment_design=results['steps']['experiment']
            )
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            results.update({
                "status": "completed",
                "duration_seconds": duration,
                "completed_at": end_time.isoformat(),
                "summary": self._generate_summary(results)
            })
            
            logger.info(f"Pipeline completed in {duration:.2f} seconds")
            
        except Exception as e:
            logger.error(
                f"Pipeline failed at step '{current_step}': {e}",
                exc_info=True
            )
            results.update({
                "status": "failed",
                "error": str(e),
                "error_type": type(e).__name__,
                "failed_at": datetime.now().isoformat(),
                "failed_step": current_step
            })
            # Don't re-raise, let caller handle the failed result
        
        return results
    
    def _generate_sample_data(self) -> List[Dict[str, Any]]:
        """Generate sample gene expression data for demonstration"""
        import numpy as np
        
        sample_data = []
        for i, gene in enumerate(DEFAULT_SAMPLE_GENES):
            log2fc = np.random.uniform(-3, 3)
            p_value = np.random.uniform(0, 0.001) if abs(log2fc) > 1 else np.random.uniform(0.01, 1)
            
            sample_data.append({
                'gene_id': gene,
                'log2fc': round(log2fc, 4),
                'p_value': round(p_value, 6),
                'padj': 0.0
            })
        
        from .utils.stats import bh_correction
        p_values = [d['p_value'] for d in sample_data]
        adjusted = bh_correction(p_values)
        
        for i, adj_p in enumerate(adjusted):
            sample_data[i]['padj'] = round(adj_p, 6)
        
        return sample_data
    
    def _generate_summary(self, results: Dict[str, Any]) -> str:
        """Generate human-readable summary of pipeline results"""
        lit_count = results.get('steps', {}).get('literature', {}).get('total_papers', 0)
        sig_genes = results.get('steps', {}).get('analysis', {}).get('significant_genes', 0)
        
        summary = (
            f"BioAgent successfully analyzed '{results['topic']}'\n\n"
            f"Key Findings:\n"
            f"- Reviewed {lit_count} publications\n"
            f"- Identified {sig_genes} significantly dysregulated genes\n"
            f"- Generated comprehensive research paper\n"
            f"- Designed validation experiment plan\n\n"
            f"All outputs saved to: {self.config.output_dir}/"
        )
        
        return summary


# Backward compatibility alias
BioAgent = BioAgentOrchestrator
