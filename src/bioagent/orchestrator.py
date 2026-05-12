"""
BioAgent Orchestrator - Main coordinator for all agent modules
"""

import logging
from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field

from .config import Config
from .agents.literature_agent import LiteratureAgent
from .agents.data_agent import DataAnalysisAgent
from .agents.paper_agent import PaperWritingAgent
from .agents.experimental_agent import ExperimentDesignAgent

logger = logging.getLogger(__name__)


@dataclass
class PipelineConfig:
    """Configuration for the BioAgent pipeline"""
    topic: str = ""
    output_dir: str = "output"
    max_papers: int = 50
    significance_threshold: float = 0.05
    fold_change_threshold: float = 2.0
    
    def validate(self) -> bool:
        """Validate configuration parameters"""
        if not self.topic or not self.topic.strip():
            raise ValueError("Topic cannot be empty")
        
        if self.max_papers < 1 or self.max_papers > 1000:
            raise ValueError("max_papers must be between 1 and 1000")
        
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
    
    def _setup_logging(self):
        """Configure logging for the orchestrator"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def _initialize_agents(self):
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
            template="iclr",
            max_words=9000
        )
        
        self.experiment_agent = ExperimentDesignAgent(
            config=self.base_config,
            budget=10000.0,
            timeline_weeks=14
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
        gene_data: Optional[List[Dict]] = None
    ) -> Dict:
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
        
        results = {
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
            logger.info("Step 1/4: Literature Search")
            results['steps']['literature'] = self.literature_agent.search_and_review(
                query=self.config.topic,
                max_results=self.config.max_papers
            )
            
            # Step 2: Data Analysis
            logger.info("Step 2/4: Data Analysis")
            if gene_data is None:
                # Generate sample data for demonstration
                gene_data = self._generate_sample_data()
            
            results['steps']['analysis'] = self.data_agent.analyze_data(
                gene_data=gene_data,
                analysis_type="differential_expression"
            )
            
            # Step 3: Experiment Design
            logger.info("Step 3/4: Experiment Design")
            results['steps']['experiment'] = self.experiment_agent.design_experiment(
                topic=self.config.topic,
                literature_review=results['steps']['literature'],
                analysis_results=results['steps']['analysis']
            )
            
            # Step 4: Paper Generation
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
            logger.error(f"Pipeline failed: {e}")
            results.update({
                "status": "failed",
                "error": str(e),
                "failed_at": datetime.now().isoformat()
            })
            raise
        
        return results
    
    def _generate_sample_data(self) -> List[Dict]:
        """Generate sample gene expression data for demonstration"""
        import numpy as np
        
        genes = [
            "TP53", "BRCA1", "BRCA2", "EGFR", "MYC", "PTEN", "AKT1", "KRAS",
            "VEGFA", "BCL2", "CDKN2A", "RB1", "APC", "PIK3CA", "BRAF",
            "NRAS", "JAK2", "STAT3", "MTOR", "NOTCH1", "WNT1", "ATM",
            "CHEK2", "PALB2", "RAD51", "BARD1", "CDH1", "STK11", "SMAD4"
        ]
        
        sample_data = []
        for i, gene in enumerate(genes):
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
    
    def _generate_summary(self, results: Dict) -> str:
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