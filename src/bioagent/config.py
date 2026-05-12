"""
Configuration management for BioAgent
"""

import os
from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path
import yaml


@dataclass
class LLMConfig:
    """LLM API configuration"""
    api_key: str = ""
    base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-4o"
    temperature: float = 0.7
    max_tokens: int = 4096

@dataclass
class DatabaseConfig:
    """Database API configuration"""
    pubmed_api_key: str = ""
    pubmed_email: str = ""
    biorxiv_api_url: str = "https://api.biorxiv.org/"
    kegg_api_url: str = "https://rest.kegg.jp/"
    uniprot_api_url: str = "https://rest.uniprot.org/"

@dataclass
class AnalysisConfig:
    """Analysis configuration"""
    significance_threshold: float = 0.05
    fold_change_threshold: float = 2.0
    min_expression: float = 1.0
    normalization_method: str = "TPM"
    enrichment_databases: list = field(default_factory=lambda: ["GO", "KEGG", "Reactome"])

@dataclass
class OutputConfig:
    """Output configuration"""
    output_dir: str = "output"
    figure_format: str = "png"
    figure_dpi: int = 300
    paper_format: str = "pdf"
    citation_style: str = "apa"

@dataclass
class Config:
    """Main configuration class"""
    llm: LLMConfig = field(default_factory=LLMConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    analysis: AnalysisConfig = field(default_factory=AnalysisConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    
    def __post_init__(self):
        self._load_from_env()
    
    def _load_from_env(self):
        """Load configuration from environment variables"""
        if api_key := os.getenv("OPENAI_API_KEY"):
            self.llm.api_key = api_key
        if base_url := os.getenv("OPENAI_BASE_URL"):
            self.llm.base_url = base_url
        if model := os.getenv("LLM_MODEL"):
            self.llm.model = model
        if pubmed_email := os.getenv("PUBMED_EMAIL"):
            self.database.pubmed_email = pubmed_email
    
    @classmethod
    def from_yaml(cls, config_path: str) -> "Config":
        """Load configuration from YAML file"""
        with open(config_path, 'r') as f:
            config_dict = yaml.safe_load(f)
        
        config = cls()
        if 'llm' in config_dict:
            config.llm = LLMConfig(**config_dict['llm'])
        if 'database' in config_dict:
            config.database = DatabaseConfig(**config_dict['database'])
        if 'analysis' in config_dict:
            config.analysis = AnalysisConfig(**config_dict['analysis'])
        if 'output' in config_dict:
            config.output = OutputConfig(**config_dict['output'])
        
        return config
    
    def to_yaml(self, config_path: str):
        """Save configuration to YAML file"""
        config_dict = {
            'llm': self.llm.__dict__,
            'database': self.database.__dict__,
            'analysis': self.analysis.__dict__,
            'output': self.output.__dict__
        }
        with open(config_path, 'w') as f:
            yaml.dump(config_dict, f, default_flow_style=False)


def ensure_directory(path: str) -> str:
    """Ensure directory exists, create if necessary"""
    from pathlib import Path
    
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return str(p)


def load_config(config_path: str) -> dict:
    """Load configuration from YAML file"""
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)
