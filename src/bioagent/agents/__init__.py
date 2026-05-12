"""Agents package - Lazy imports to avoid circular dependencies"""

def __getattr__(name):
    if name == "LiteratureAgent":
        from .literature_agent import LiteratureAgent
        return LiteratureAgent
    elif name == "DataAnalysisAgent":
        from .data_agent import DataAnalysisAgent
        return DataAnalysisAgent
    elif name == "PaperWritingAgent":
        from .paper_agent import PaperWritingAgent
        return PaperWritingAgent
    elif name == "ExperimentDesignAgent":
        from .experimental_agent import ExperimentDesignAgent
        return ExperimentDesignAgent
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = ["LiteratureAgent", "DataAnalysisAgent", "PaperWritingAgent", "ExperimentDesignAgent"]