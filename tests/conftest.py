"""Pytest configuration and fixtures for BioAgent tests"""
import pytest
import sys
import os

# Ensure src is in path
src_path = os.path.join(os.path.dirname(__file__), '..', 'src')
if src_path not in sys.path:
    sys.path.insert(0, os.path.abspath(src_path))


@pytest.fixture
def sample_config():
    """Sample configuration for testing"""
    return {
        'project_name': 'BioAgent',
        'version': '1.0.0',
        'max_papers': 100,
        'min_confidence': 0.8,
        'output_dir': 'test_output'
    }


@pytest.fixture
def sample_paper_data():
    """Sample paper data for testing"""
    return [
        {
            'pmid': '12345678',
            'title': 'BRCA1 mutations in breast cancer: A comprehensive analysis',
            'authors': ['Smith J', 'Johnson A', 'Williams B'],
            'year': 2024,
            'journal': 'Nature Genetics',
            'abstract': 'This study analyzes BRCA1 gene mutations...',
            'relevance_score': 0.95,
            'keywords': ['BRCA1', 'breast cancer', 'mutation', 'genomics']
        },
        {
            'pmid': '23456789',
            'title': 'Bioinformatics approaches to cancer research',
            'authors': ['Chen X', 'Lee Y'],
            'year': 2023,
            'journal': 'Bioinformatics',
            'abstract': 'We present novel bioinformatics methods...',
            'relevance_score': 0.87,
            'keywords': ['bioinformatics', 'cancer', 'analysis']
        }
    ]


@pytest.fixture
def sample_gene_data():
    """Sample gene expression data"""
    import numpy as np
    np.random.seed(42)
    
    genes = [f'GENE_{i:04d}' for i in range(20)]
    
    data = []
    for gene in genes:
        control_expr = np.random.normal(10, 2, 50)
        treatment_expr = np.random.normal(15, 3, 50)
        
        # Make some genes differentially expressed
        if int(gene.split('_')[1]) % 5 == 0:
            treatment_expr = control_expr + 5  # Upregulated
        
        data.append({
            'gene_id': gene,
            'control_mean': float(np.mean(control_expr)),
            'treatment_mean': float(np.mean(treatment_expr)),
            'log2fc': float(np.log2(np.mean(treatment_expr) / np.mean(control_expr))),
            'p_value': float(np.random.uniform(0, 0.001)) if abs(float(np.log2(np.mean(treatment_expr) / np.mean(control_expr)))) > 1 else float(np.random.uniform(0.01, 1)),
            'padj': 0.0  # Will be calculated
        })
    
    # Calculate adjusted p-values (simplified)
    p_values = sorted([d['p_value'] for d in data])
    n = len(p_values)
    for i, p in enumerate(p_values):
        rank = i + 1
        data[i]['padj'] = min(p * n / rank, 1.0)
    
    return data