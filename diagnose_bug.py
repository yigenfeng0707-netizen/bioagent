"""Quick diagnostic script - Bug fix version"""
import sys
import os
import traceback

# Fix import path
src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
if src_path not in sys.path:
    sys.path.insert(0, src_path)

print("=" * 70)
print("BioAgent Bug Diagnostic Tool v2")
print("=" * 70)

errors = []

# Test 1: Import all modules
print("\n[1/6] Testing imports...")
try:
    from bioagent.orchestrator import BioAgentOrchestrator, PipelineConfig
    print("  [OK] bioagent.orchestrator")
except Exception as e:
    errors.append(f"orchestrator import: {e}")
    print(f"  [FAIL] orchestrator: {e}")

try:
    from bioagent.agents.literature_agent import LiteratureAgent
    print("  [OK] literature_agent")
except Exception as e:
    errors.append(f"literature_agent import: {e}")
    print(f"  [FAIL] literature_agent: {e}")

try:
    from bioagent.agents.data_agent import DataAnalysisAgent
    print("  [OK] data_agent")
except Exception as e:
    errors.append(f"data_agent import: {e}")
    print(f"  [FAIL] data_agent: {e}")

try:
    from bioagent.agents.paper_agent import PaperWritingAgent
    print("  [OK] paper_agent")
except Exception as e:
    errors.append(f"paper_agent import: {e}")
    print(f"  [FAIL] paper_agent: {e}")

try:
    from bioagent.agents.experimental_agent import ExperimentDesignAgent
    print("  [OK] experimental_agent")
except Exception as e:
    errors.append(f"experimental_agent import: {e}")
    print(f"  [FAIL] experimental_agent: {e}")

try:
    from bioagent.config import Config, load_config, ensure_directory
    print("  [OK] config")
except Exception as e:
    errors.append(f"config import: {e}")
    print(f"  [FAIL] config: {e}")

# Test 2: Create PipelineConfig
print("\n[2/6] Testing PipelineConfig...")
try:
    config = PipelineConfig(topic="BRCA1 cancer analysis", max_papers=30)
    config.validate()
    print("  [OK] PipelineConfig creation and validation")
except Exception as e:
    errors.append(f"PipelineConfig: {e}")
    print(f"  [FAIL] PipelineConfig: {e}")
    traceback.print_exc()

# Test 3: Create Orchestrator
print("\n[3/6] Testing Orchestrator initialization...")
try:
    orchestrator = BioAgentOrchestrator(config=config)
    print("  [OK] BioAgentOrchestrator created")
    print(f"       - Has {len(orchestrator.pipeline)} pipeline steps")
except Exception as e:
    errors.append(f"Orchestrator init: {e}")
    print(f"  [FAIL] Orchestrator init: {e}")
    traceback.print_exc()

# Test 4: Run full pipeline with custom data
print("\n[4/6] Testing full pipeline execution...")
try:
    import numpy as np
    
    custom_data = [
        {'gene_id': f'GENE_{i}', 'log2fc': float(np.random.uniform(-3, 3)), 
         'p_value': float(np.random.uniform(0, 0.001))}
        for i in range(20)
    ]
    
    result = orchestrator.run(gene_data=custom_data)
    
    if result['status'] == 'completed':
        print("  [OK] Pipeline executed successfully")
        print(f"       - Status: {result['status']}")
        print(f"       - Duration: {result.get('duration_seconds', 'N/A')}s")
        print(f"       - Genes analyzed: {result['steps']['analysis']['total_genes_analyzed']}")
        print(f"       - Paper sections: {len(result['steps']['paper'].get('sections', {}))}")
    else:
        errors.append(f"Pipeline failed: {result.get('error', 'Unknown')}")
        print(f"  [FAIL] Pipeline status: {result['status']}")
        
except Exception as e:
    errors.append(f"Pipeline run: {e}")
    print(f"  [FAIL] Pipeline run error: {e}")
    traceback.print_exc()

# Test 5: Test individual agents
print("\n[5/6] Testing individual agents...")

try:
    lit_agent = LiteratureAgent(max_results=10)
    search_result = lit_agent.search(topic="cancer research")
    print(f"  [OK] LiteratureAgent.search() returned {len(search_result)} results")
except Exception as e:
    errors.append(f"LiteratureAgent: {e}")
    print(f"  [FAIL] LiteratureAgent: {e}")

try:
    data_agent = DataAnalysisAgent(significance_threshold=0.05)
    test_genes = [
        {'gene_id': f'G{i}', 'log2fc': float(i/10), 'p_value': 0.001}
        for i in range(15)
    ]
    analysis = data_agent.analyze_data(test_genes, "differential_expression")
    print(f"  [OK] DataAnalysisAgent: {analysis['significant_genes']} significant genes")
except Exception as e:
    errors.append(f"DataAnalysisAgent: {e}")
    print(f"  [FAIL] DataAnalysisAgent: {e}")

try:
    paper_agent = PaperWritingAgent(template="iclr")
    paper = paper_agent.generate_paper(
        topic="Test topic",
        literature_review={'total_papers': 10, 'results': {}},
        analysis_results={'significant_genes': 20}
    )
    print(f"  [OK] PaperWritingAgent: Paper generated ({paper['word_count']} words)")
except Exception as e:
    errors.append(f"PaperWritingAgent: {e}")
    print(f"  [FAIL] PaperWritingAgent: {e}")

try:
    exp_agent = ExperimentDesignAgent(budget=10000)
    design = exp_agent.design_experiment(
        topic="Test experiment",
        literature_review={'total_papers': 5, 'results': {}},
        analysis_results={'significant_genes': 8}
    )
    print(f"  [OK] ExperimentDesignAgent: Design has {len(design.get('methods', []))} methods")
except Exception as e:
    errors.append(f"ExperimentDesignAgent: {e}")
    print(f"  [FAIL] ExperimentDesignAgent: {e}")

# Test 6: Utility functions
print("\n[6/6] Testing utility functions...")
try:
    from bioagent.utils.validation import validate_gene_data
    valid, invalid = validate_gene_data([
        {'gene_id': 'TP53', 'log2fc': 2.5, 'p_value': 0.001},
        {'gene_id': None, 'log2fc': 'bad'}
    ])
    assert len(valid) == 1 and len(invalid) == 1
    print("  [OK] validate_gene_data()")
except Exception as e:
    errors.append(f"validate_gene_data: {e}")
    print(f"  [FAIL] validate_gene_data: {e}")

try:
    from bioagent.utils.text import clean_text, extract_keywords
    text = clean_text("  Hello World  ")
    keywords = extract_keywords("cancer research BRCA1 gene mutations")
    assert text == "Hello World"
    assert len(keywords) > 0
    print("  [OK] Text utilities (clean_text, extract_keywords)")
except Exception as e:
    errors.append(f"text utils: {e}")
    print(f"  [FAIL] text utils: {e}")

try:
    from bioagent.utils.stats import calculate_log2fc, bh_correction, interpret_effect_size
    log2fc = calculate_log2fc(20, 10)
    corrected = bh_correction([0.01, 0.05, 0.1])
    interp = interpret_effect_size(2.0)
    assert abs(log2fc - 1.0) < 0.001
    assert len(corrected) == 3
    print("  [OK] Statistical utilities")
except Exception as e:
    errors.append(f"stats utils: {e}")
    print(f"  [FAIL] stats utils: {e}")

# Summary
print("\n" + "=" * 70)
if not errors:
    print("*** ALL TESTS PASSED - NO BUGS FOUND! ***")
    print("=" * 70)
    sys.exit(0)
else:
    print(f"*** FOUND {len(errors)} ERROR(S) ***")
    print("=" * 70)
    print("\nError details:")
    for i, err in enumerate(errors, 1):
        print(f"\n{i}. {err}")
    sys.exit(1)