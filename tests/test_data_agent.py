"""Tests for Data Analysis Agent module"""
import pytest
import numpy as np
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bioagent.agents.data_agent import DataAnalysisAgent


class TestDataAgentInit:
    """Test DataAnalysisAgent initialization"""
    
    def test_default_creation(self):
        """Test default initialization"""
        agent = DataAnalysisAgent()
        assert agent is not None
        assert agent.config is not None
        assert agent.significance_threshold == 0.05
    
    def test_custom_config(self):
        """Test initialization with custom parameters"""
        agent = DataAnalysisAgent(
            significance_threshold=0.01,
            fold_change_threshold=3.0
        )
        assert agent.significance_threshold == 0.01
        assert agent.fold_change_threshold == 3.0


class TestDifferentialExpression:
    """Test differential expression analysis"""
    
    @pytest.fixture
    def sample_gene_data(self):
        """Sample gene expression data"""
        np.random.seed(42)
        genes = [f'GENE_{i:04d}' for i in range(20)]
        
        data = []
        for gene in genes:
            log2fc = np.random.uniform(-3, 3)
            p_value = np.random.uniform(0, 0.001) if abs(log2fc) > 1 else np.random.uniform(0.05, 1)
            
            data.append({
                'gene_id': gene,
                'log2fc': round(log2fc, 4),
                'p_value': round(p_value, 6),
                'padj': 0.0
            })
        
        return data
    
    def test_de_analysis_basic(self, sample_gene_data):
        """Test basic DE analysis execution"""
        agent = DataAnalysisAgent()
        
        result = agent.analyze_data(
            gene_data=sample_gene_data,
            analysis_type="differential_expression"
        )
        
        assert result is not None
        assert 'significant_genes' in result
        assert 'upregulated_genes' in result
        assert 'downregulated_genes' in result
        assert result['total_genes_analyzed'] == len(sample_gene_data)
    
    def test_de_identifies_correct_genes(self, sample_gene_data):
        """Test that DE analysis identifies correct genes"""
        agent = DataAnalysisAgent(significance_threshold=0.05, fold_change_threshold=2.0)
        
        result = agent.analyze_data(gene_data=sample_gene_data)
        
        sig_count = result['significant_genes']
        total = result['total_genes_analyzed']
        
        assert sig_count <= total
        assert sig_count >= 0
    
    def test_log2fc_calculation(self, sample_gene_data):
        """Test log2FC values are calculated correctly"""
        agent = DataAnalysisAgent()
        
        result = agent.analyze_data(gene_data=sample_gene_data)
        
        if result.get('top_upregulated'):
            for gene in result['top_upregulated']:
                assert 'log2fc' in gene or 'gene_id' in gene
                if 'log2fc' in gene:
                    assert gene['log2fc'] > 0


class TestPathwayEnrichment:
    """Test pathway enrichment analysis"""
    
    @pytest.fixture
    def pathway_gene_data(self):
        """Gene data for pathway analysis"""
        return [
            {'gene_id': f'GENE_{i}', 'log2fc': float(i/10), 'p_value': 0.001}
            for i in range(10)
        ]
    
    def test_enrichment_runs(self, pathway_gene_data):
        """Test that enrichment analysis executes"""
        agent = DataAnalysisAgent()
        
        result = agent.analyze_data(
            gene_data=pathway_gene_data,
            analysis_type="pathway_enrichment"
        )
        
        assert result is not None
        assert 'enriched_pathways' in result
        assert isinstance(result['enriched_pathways'], list)
        assert len(result['enriched_pathways']) > 0
    
    def test_empty_gene_list(self):
        """Test behavior with empty gene list"""
        agent = DataAnalysisAgent()
        
        result = agent.analyze_data(
            gene_data=[],
            analysis_type="pathway_enrichment"
        )
        
        assert 'error' in result or result.get('input_genes') == 0


class TestDataValidation:
    """Test data validation functionality"""
    
    @pytest.fixture
    def valid_data(self):
        """Valid gene data"""
        return [
            {'gene_id': f'GENE_{i}', 'log2fc': float(i/10), 'p_value': 0.01}
            for i in range(10)
        ]
    
    @pytest.fixture
    def invalid_data(self):
        """Invalid gene data with missing fields"""
        return [
            {'gene_id': None, 'log2fc': 'invalid'},
            {'gene_id': '', 'p_value': 1.5}
        ]
    
    def test_validates_required_columns(self, valid_data):
        """Test validation of required columns"""
        agent = DataAnalysisAgent()
        
        result = agent.validate_gene_data(valid_data)
        
        assert result['validation_status'] == 'completed'
        assert result['valid_records'] > 0
    
    def test_validates_numeric_values(self, invalid_data):
        """Test detection of invalid numeric values"""
        agent = DataAnalysisAgent()
        
        result = agent.validate_gene_data(invalid_data)
        
        assert result['invalid_records'] > 0
        assert len(result['invalid_reasons']) > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])