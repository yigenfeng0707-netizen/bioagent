"""
Demo Video Generator - Creates demonstration video for BioAgent
"""

import subprocess
from pathlib import Path

def generate_demo_video():
    """
    Generate a 3-minute demo video showcasing BioAgent creation and usage.
    Uses screen recording and automated presentation.
    """
    print("=" * 60)
    print("BioAgent Demo Video Generator")
    print("=" * 60)
    
    # Create a script that will be used to generate the demo
    script_content = """
#!/bin/bash
# BioAgent Demo Video Script
# Duration: 3 minutes

echo "=== BioAgent Demo Script ==="
echo ""
echo "0:00-0:30 - Introduction"
echo "  - Welcome to BioAgent"
echo "  - AI-Powered Research Agent for Bioinformatics"
echo "  - Team: Yigen Feng, Zhejun Xu, Sihan Feng"
echo ""
echo "0:30-1:00 - Architecture Overview"
echo "  - Literature Agent (PubMed, bioRxiv, arXiv)"
echo "  - Data Analysis Agent (DE, Pathway, Network)"
echo "  - Paper Writing Agent (IMRAD format)"
echo "  - Experiment Design Agent"
echo ""
echo "1:00-2:00 - Live Demonstration"
echo "  - Running literature search on BRCA1"
echo "  - Performing differential expression analysis"
echo "  - Generating research paper"
echo ""
echo "2:00-3:00 - Results and Reproducibility"
echo "  - Display generated paper"
echo "  - Show code repository"
echo "  - Reproduction commands"
echo ""
echo "=== Demo Complete ==="
"""
    
    output_dir = Path("assets")
    output_dir.mkdir(exist_ok=True)
    
    # Save the script
    with open(output_dir / "demo_script.txt", 'w') as f:
        f.write(script_content)
    
    print("\n✓ Demo script created: assets/demo_script.txt")
    print("\nNote: To create MP4 video, use screen recording software to:")
    print("1. Record code walkthrough")
    print("2. Record live demonstration")
    print("3. Record results presentation")
    print("\nRecommended tools:")
    print("  - OBS Studio (free)")
    print("  - FFmpeg for editing")
    print("  - PowerPoint/Canva for intro slides")
    
    return script_content


if __name__ == "__main__":
    generate_demo_video()
