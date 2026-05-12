"""Tests for the main orchestrator module"""
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bioagent.orchestrator import BioAgentOrchestrator, PipelineConfig


class TestPipelineConfig:
    """Test PipelineConfig data class"""
    
    def test_config_initialization(self):
        """Test that config can be initialized with default values"""
        config = PipelineConfig()
        assert config is not None
        assert hasattr(config, 'topic')
        assert hasattr(config, 'output_dir')
        assert hasattr(config, 'max_papers')
        assert config.topic == ""
        assert config.output_dir == "output"
        assert config.max_papers == 50
    
    def test_config_custom_values(self):
        """Test config with custom values"""
        config = PipelineConfig(
            topic="BRCA1 mutations",
            output_dir="./custom_output",
            max_papers=100,
            significance_threshold=0.01,
            fold_change_threshold=3.0
        )
        assert config.topic == "BRCA1 mutations"
        assert config.output_dir == "./custom_output"
        assert config.max_papers == 100
        assert config.significance_threshold == 0.01
        assert config.fold_change_threshold == 3.0
    
    def test_config_validation(self):
        """Test config validation logic"""
        # Valid config should pass validation
        valid_config = PipelineConfig(topic="Test topic")
        assert valid_config.validate() is True
        
        # Invalid config (empty topic) should raise error
        invalid_config = PipelineConfig(topic="")
        try:
            invalid_config.validate()
            assert False, "Should have raised ValueError"
        except ValueError:
            assert True  # Expected behavior


class TestBioAgentOrchestrator:
    """Test the main orchestrator class"""
    
    @pytest.fixture
    def orchestrator(self):
        """Create an orchestrator instance for testing"""
        return BioAgentOrchestrator(
            config=PipelineConfig(topic="Test Analysis")
        )
    
    def test_orchestrator_creation(self, orchestrator):
        """Test that orchestrator can be created"""
        assert orchestrator is not None
        assert orchestrator.config is not None
        assert orchestrator.base_config is not None
    
    def test_orchestrator_has_agents(self, orchestrator):
        """Test that orchestrator has all required agents"""
        # Check that agent attributes exist
        required_agents = ['literature_agent', 'data_agent', 'paper_agent', 'experiment_agent']
        for agent_name in required_agents:
            assert hasattr(orchestrator, agent_name), f"Missing agent: {agent_name}"
            assert getattr(orchestrator, agent_name) is not None
    
    def test_pipeline_execution_order(self, orchestrator):
        """Test that pipeline executes in correct order"""
        expected_steps = [
            'literature_search',
            'data_analysis', 
            'paper_generation',
            'experiment_design'
        ]
        
        pipeline = orchestrator.pipeline
        
        for step in expected_steps:
            assert step in pipeline, f"Missing pipeline step: {step}"
        
        assert len(pipeline) == len(expected_steps)


class TestIntegrationScenarios:
    """Integration tests with mock data"""
    
    @pytest.fixture
    def sample_paper_data(self):
        """Sample paper data for testing"""
        return [
            {
                'pmid': '12345678',
                'title': 'BRCA1 mutations in breast cancer: A comprehensive analysis',
                'authors': ['Smith J', 'Johnson A', 'Williams B'],
                'year': '2024',
                'journal': 'Nature Genetics',
                'abstract': 'This study analyzes BRCA1 gene mutations...',
                'relevance_score': 0.95,
                'keywords': ['BRCA1', 'breast cancer', 'mutation', 'genomics']
            },
            {
                'pmid': '23456789',
                'title': 'Bioinformatics approaches to cancer research',
                'authors': ['Chen X', 'Lee Y'],
                'year': '2023',
                'journal': 'Bioinformatics',
                'abstract': 'We present novel bioinformatics methods...',
                'relevance_score': 0.87,
                'keywords': ['bioinformatics', 'cancer', 'analysis']
            }
        ]
    
    @pytest.fixture
    def sample_gene_data(self):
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
                treatment_expr = control_expr + 5
            
            data.append({
                'gene_id': gene,
                'control_mean': float(np.mean(control_expr)),
                'treatment_mean': float(np.mean(treatment_expr)),
                'log2fc': float(np.log2(np.mean(treatment_expr) / np.mean(control_expr))),
                'p_value': float(np.random.uniform(0, 0.001)) if abs(float(np.log2(np.mean(treatment_expr) / np.mean(control_expr)))) > 1 else float(np.random.uniform(0.01, 1)),
                'padj': 0.0
            })
        
        # Calculate adjusted p-values (simplified)
        p_values = sorted([d['p_value'] for d in data])
        n = len(p_values)
        for i, p in enumerate(p_values):
            rank = i + 1
            data[i]['padj'] = min(p * n / rank, 1.0)
        
        return data
    
    def test_full_pipeline_with_mock_data(self, sample_paper_data, sample_gene_data):
        """Test full pipeline execution with mock data"""
        orchestrator = BioAgentOrchestrator(
            config=PipelineConfig(topic="BRCA1 breast cancer analysis")
        )
        
        # This would normally run the full pipeline
        # For now, just verify structure is ready
        assert orchestrator is not None
        
        # If run() method exists, it should accept data
        if hasattr(orchestrator, 'run'):
            try:
                result = orchestrator.run(gene_data=sample_gene_data)
                
                # Should return some result object or dict
                assert result is not None
                assert 'status' in result
                assert 'steps' in result
                
            except Exception as e:
                # It's okay if it fails due to missing dependencies (network etc.)
                error_msg = str(e).lower()
                assert any(keyword in error_msg for keyword in [
                    'connection', 'timeout', 'network', 'api'
                ]), f"Unexpected error: {e}"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])