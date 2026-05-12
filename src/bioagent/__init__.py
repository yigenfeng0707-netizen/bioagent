"""
BioAgent: AI-Powered Research Agent for Bioinformatics
"""

__version__ = "0.1.0"
__author__ = "Yigen Feng, Zhejun Xu, Sihan Feng"
__email__ = "yigen.feng0707@gmail.com"

from .orchestrator import BioAgent
from .config import Config

__all__ = ["BioAgent", "Config"]
