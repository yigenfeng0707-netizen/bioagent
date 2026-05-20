"""
BioAgent Main Entry Point
Run: python -m bioagent
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from bioagent.orchestrator import BioAgentOrchestrator, PipelineConfig
from bioagent.config import Config


def main():
    parser = argparse.ArgumentParser(description="BioAgent - AI Research Agent for Bioinformatics")
    parser.add_argument("command", choices=["run", "demo", "test", "status"], help="Command to execute")
    parser.add_argument("--topic", default="BRCA1 mutations in breast cancer", help="Research topic")
    parser.add_argument("--output", default="output", help="Output directory")
    parser.add_argument("--api-key", help="OpenAI API key")
    parser.add_argument("--max-papers", type=int, default=50, help="Maximum papers to retrieve")
    
    args = parser.parse_args()
    
    if args.command == "status":
        show_status()
    elif args.command == "demo":
        run_demo(args)
    elif args.command == "run":
        run_full_pipeline(args)
    elif args.command == "test":
        run_tests()


def show_status():
    """Display BioAgent system status"""
    print("=" * 60)
    print("BioAgent System Status")
    print("=" * 60)
    print("\n✅ BioAgent is ready to use")
    print("\nAvailable modules:")
    print("  - Literature Agent (PubMed, bioRxiv, arXiv)")
    print("  - Data Analysis Agent (DE, Pathway, Network)")
    print("  - Paper Writing Agent (IMRAD format)")
    print("  - Experiment Design Agent")
    print("\n" + "=" * 60)


def run_demo(args):
    """Run demonstration pipeline"""
    print("=" * 60)
    print("BioAgent - AI Research Agent for Bioinformatics")
    print("=" * 60)
    print(f"\nTopic: {args.topic}")
    print("\nInitializing BioAgent...")
    
    config = PipelineConfig(
        topic=args.topic,
        output_dir=args.output,
        max_papers=args.max_papers
    )
    agent = BioAgentOrchestrator(config=config, api_key=args.api_key)
    
    print("\n✓ BioAgent initialized successfully")
    print("\nAvailable modules:")
    print("  - Literature Agent (PubMed, bioRxiv, arXiv)")
    print("  - Data Analysis Agent (DE, Pathway, Network)")
    print("  - Paper Writing Agent (IMRAD format)")
    print("  - Experiment Design Agent")
    
    print("\nRunning demonstration pipeline...")
    
    try:
        results = agent.run(topic=args.topic)
        
        print(f"\n✓ Pipeline completed with status: {results['status']}")
        
        if results['status'] == 'completed':
            print(f"✓ Literature Review: {results['steps'].get('literature', {}).get('total_papers', 0)} papers analyzed")
            print(f"✓ Data Analysis: {results['steps'].get('analysis', {}).get('significant_genes', 0)} significant genes found")
            print(f"✓ Paper Generated: {results['steps'].get('paper', {}).get('title', 'N/A')}")
            print(f"✓ Experiment Design: {results['steps'].get('experiment', {}).get('title', 'N/A')}")
            print(f"\nDuration: {results.get('duration_seconds', 0):.2f} seconds")
        
        # Save results
        output_dir = Path(args.output)
        output_dir.mkdir(exist_ok=True)
        
        print(f"\nResults saved to: {output_dir}")
        print("\n" + "=" * 60)
        print("Demonstration completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Pipeline failed: {e}")
        sys.exit(1)


def run_full_pipeline(args):
    """Run full research pipeline"""
    print("Running full research pipeline...")
    
    config = PipelineConfig(
        topic=args.topic,
        output_dir=args.output,
        max_papers=args.max_papers
    )
    agent = BioAgentOrchestrator(config=config, api_key=args.api_key)
    
    try:
        results = agent.run(topic=args.topic)
        
        output_dir = Path(args.output)
        output_dir.mkdir(exist_ok=True)
        
        print(f"Pipeline completed with status: {results['status']}")
        print(f"Results saved to {output_dir}")
        
    except Exception as e:
        print(f"Pipeline failed: {e}")
        sys.exit(1)


def run_tests():
    """Run test suite"""
    print("Running tests...")
    import subprocess
    result = subprocess.run([sys.executable, "-m", "pytest", "tests/", "-v"])
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
