"""
BioAgent Main Entry Point
Run: python -m bioagent
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from bioagent.orchestrator import BioAgent
from bioagent.config import Config


def main():
    parser = argparse.ArgumentParser(description="BioAgent - AI Research Agent for Bioinformatics")
    parser.add_argument("command", choices=["run", "demo", "test", "status"], help="Command to execute")
    parser.add_argument("--topic", default="BRCA1 mutations in breast cancer", help="Research topic")
    parser.add_argument("--output", default="output", help="Output directory")
    parser.add_argument("--api-key", help="OpenAI API key")
    
    args = parser.parse_args()
    
    if args.command == "status":
        agent = BioAgent(api_key=args.api_key)
        print(agent.get_status())
    elif args.command == "demo":
        run_demo(args)
    elif args.command == "run":
        run_full_pipeline(args)
    elif args.command == "test":
        run_tests()


def run_demo(args):
    print("=" * 60)
    print("BioAgent - AI Research Agent for Bioinformatics")
    print("=" * 60)
    print(f"\nTopic: {args.topic}")
    print("\nInitializing BioAgent...")
    
    agent = BioAgent(api_key=args.api_key)
    
    print("\n✓ BioAgent initialized successfully")
    print("\nAvailable modules:")
    print("  - Literature Agent (PubMed, bioRxiv, arXiv)")
    print("  - Data Analysis Agent (DE, Pathway, Network)")
    print("  - Paper Writing Agent (IMRAD format)")
    print("  - Experiment Design Agent")
    
    print("\nRunning demonstration pipeline...")
    
    results = agent.run_research_pipeline(
        topic=args.topic,
        databases=["pubmed"],
        analysis_type="differential_expression",
        output_format="paper"
    )
    
    print(f"\n✓ Literature Review: {results['literature']['total_papers']} papers analyzed")
    print(f"✓ Data Analysis: {results['analysis'].get('significant_genes', 0)} significant genes found")
    print(f"✓ Paper Generated: {results['paper']['title']}")
    print(f"✓ Experiment Design: {results['experiment']['title']}")
    
    # Save paper
    output_dir = Path(args.output)
    output_dir.mkdir(exist_ok=True)
    paper_path = results['paper']
    agent.paper_agent.save_paper(paper_path, str(output_dir / "research_paper.md"))
    
    print(f"\nPaper saved to: {output_dir / 'research_paper.md'}")
    print("\n" + "=" * 60)
    print("Demonstration completed successfully!")
    print("=" * 60)


def run_full_pipeline(args):
    print("Running full research pipeline...")
    agent = BioAgent(api_key=args.api_key)
    results = agent.run_research_pipeline(topic=args.topic)
    
    output_dir = Path(args.output)
    output_dir.mkdir(exist_ok=True)
    
    agent.paper_agent.save_paper(results['paper'], str(output_dir / "paper.md"))
    print(f"Pipeline completed. Results saved to {output_dir}")


def run_tests():
    print("Running tests...")
    from tests.test_literature_agent import test_literature_search
    from tests.test_data_agent import test_data_analysis
    from tests.test_paper_agent import test_paper_generation
    
    test_literature_search()
    test_data_analysis()
    test_paper_generation()
    
    print("All tests passed!")


if __name__ == "__main__":
    main()
