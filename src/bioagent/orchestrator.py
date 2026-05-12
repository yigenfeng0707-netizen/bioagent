"""
BioAgent Orchestrator - Main coordinator for all agent modules
"""

import logging
from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime

from .config import Config
from ..agents.literature_agent import LiteratureAgent
from ..agents.data_agent import DataAnalysisAgent
from ..agents.paper_agent import PaperWritingAgent
from ..agents.experimental_agent import ExperimentDesignAgent

logger = logging.getLogger(__name__)


class BioAgent:
    """
    Main orchestrator for the BioAgent system.
    Coordinates literature review, data analysis, paper writing, and experiment design.
    """
    
    def __init__(self, config: Optional[Config] = None, api_key: Optional[str] = None):
        self.config = config or Config()
        if api_key:
            self.config.llm.api_key = api_key
        
        self._setup_logging()
        self._initialize_agents()
        
        logger.info("BioAgent initialized successfully")
    
    def _setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('bioagent.log')
            ]
        )
    
    def _initialize_agents(self):
        self.literature_agent = LiteratureAgent(self.config)
        self.data_agent = DataAnalysisAgent(self.config)
        self.paper_agent = PaperWritingAgent(self.config)
        self.experiment_agent = ExperimentDesignAgent(self.config)
    
    def run_research_pipeline(
        self,
        topic: str,
        databases: List[str] = ["pubmed", "biorxiv"],
        analysis_type: str = "differential_expression",
        output_format: str = "paper",
        max_results: int = 50
    ) -> Dict:
        """
        Run complete research pipeline from literature review to paper generation.
        
        Args:
            topic: Research topic or question
            databases: List of databases to search
            analysis_type: Type of data analysis to perform
            output_format: Output format (paper, report, presentation)
            max_results: Maximum number of literature results
        
        Returns:
            Dictionary containing all research outputs
        """
        logger.info(f"Starting research pipeline for topic: {topic}")
        results = {}
        
        # Step 1: Literature Review
        logger.info("Step 1: Conducting literature review...")
        literature_results = self.literature_agent.search_and_review(
            query=topic,
            databases=databases,
            max_results=max_results
        )
        results['literature'] = literature_results
        
        # Step 2: Data Analysis (if data provided)
        logger.info("Step 2: Performing data analysis...")
        analysis_results = self.data_agent.analyze_topic(
            topic=topic,
            analysis_type=analysis_type
        )
        results['analysis'] = analysis_results
        
        # Step 3: Experiment Design
        logger.info("Step 3: Designing experiments...")
        experiment_design = self.experiment_agent.design_experiment(
            topic=topic,
            literature_review=literature_results,
            analysis_results=analysis_results
        )
        results['experiment'] = experiment_design
        
        # Step 4: Paper Generation
        if output_format == "paper":
            logger.info("Step 4: Generating research paper...")
            paper = self.paper_agent.generate_paper(
                topic=topic,
                literature_review=literature_results,
                analysis_results=analysis_results,
                experiment_design=experiment_design
            )
            results['paper'] = paper
        
        logger.info("Research pipeline completed successfully")
        return results
    
    def search_literature(
        self,
        query: str,
        databases: List[str] = ["pubmed"],
        max_results: int = 50
    ) -> Dict:
        """Search academic literature"""
        return self.literature_agent.search_and_review(query, databases, max_results)
    
    def analyze_data(self, data_file: str, analysis_type: str = "differential_expression") -> Dict:
        """Analyze bioinformatics data"""
        return self.data_agent.run_analysis(data_file, analysis_type)
    
    def write_paper(self, topic: str, results: Dict, format: str = "iclr") -> str:
        """Generate academic paper"""
        return self.paper_agent.generate_paper(topic, results)
    
    def get_status(self) -> Dict:
        """Get current agent status"""
        return {
            "version": "0.1.0",
            "model": self.config.llm.model,
            "agents_initialized": True,
            "timestamp": datetime.now().isoformat()
        }
