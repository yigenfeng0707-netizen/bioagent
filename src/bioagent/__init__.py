"""
BioAgent: AI-Powered Research Agent for Bioinformatics
"""

__version__ = "0.1.0"
__author__ = "Yigen Feng, Zhejun Xu, Sihan Feng"
__email__ = "yigen.feng0707@gmail.com"

def __getattr__(name):
    if name == "BioAgent":
        from .orchestrator import BioAgent
        return BioAgent
    elif name == "Config":
        from .config import Config
        return Config
    elif name == "sync":
        from . import sync
        return sync
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = ["BioAgent", "Config", "sync"]
