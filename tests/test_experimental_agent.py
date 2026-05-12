"""Tests for Experimental Design Agent module"""
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bioagent.agents.experimental_agent import ExperimentDesignAgent


class TestExperimentAgentInit:
    """Test ExperimentDesignAgent initialization"""
    
    def test_default_init(self):
        """Test default initialization"""
        agent = ExperimentDesignAgent()
        assert agent is not None
        assert agent.budget == 10000.0
        assert agent.timeline_weeks == 14
    
    def test_custom_config(self):
        """Test initialization with custom parameters"""
        agent = ExperimentDesignAgent(
            budget=50000.0,
            timeline_weeks=26
        )
        assert agent.budget == 50000.0
        assert agent.timeline_weeks == 26


class TestExperimentDesignGeneration:
    """Test experiment design generation"""
    
    @pytest.fixture
    def sample_inputs(self):
        """Sample inputs for experiment design"""
        return {
            'topic': 'BRCA1 mutation validation',
            'literature_review': {
                'total_papers': 30,
                'results': {}
            },
            'analysis_results': {
                'significant_genes': 20,
                'top_genes': [
                    {'gene': 'TP53', 'log2fc': 2.5},
                    {'gene': 'BRCA1', 'log2fc': 1.8},
                    {'gene': 'EGFR', 'log2fc': -2.1}
                ]
            }
        }
    
    def test_design_generation(self, sample_inputs):
        """Test experiment design generation"""
        agent = ExperimentDesignAgent()
        
        design = agent.design_experiment(
            topic=sample_inputs['topic'],
            literature_review=sample_inputs['literature_review'],
            analysis_results=sample_inputs['analysis_results']
        )
        
        assert design is not None
        assert 'title' in design
        assert 'objectives' in design
        assert 'hypothesis' in design
        assert 'methods' in design
        assert 'timeline' in design
        assert 'resources' in design
        assert sample_inputs['topic'] in design['title']
    
    def test_design_contains_required_elements(self, sample_inputs):
        """Test that design contains all required elements"""
        agent = ExperimentDesignAgent()
        
        design = agent.design_experiment(**sample_inputs)
        
        # Check objectives are present and meaningful
        assert len(design['objectives']) > 0
        assert all(isinstance(obj, str) for obj in design['objectives'])
        
        # Check hypothesis exists
        assert len(design['hypothesis']) > 50
        
        # Check methods are detailed
        assert len(design['methods']) >= 3
        for method in design['methods']:
            assert 'name' in method
            assert 'description' in method
            assert 'duration' in method


class TestResourceEstimation:
    """Test resource and budget estimation"""
    
    def test_budget_estimation(self):
        """Test budget estimation calculation"""
        agent = ExperimentDesignAgent(budget=20000.0)
        
        design = agent.design_experiment(
            topic='Test',
            literature_review={'total_papers': 10, 'results': {}},
            analysis_results={'significant_genes': 5}
        )
        
        budget = design['budget_estimate']
        
        assert 'total_budget' in budget
        assert '$20,000' in budget['total_budget']
        assert 'personnel' in budget
        assert 'equipment' in budget
        assert 'contingency' in budget
    
    def test_timeline_estimation(self):
        """Test timeline generation"""
        agent = ExperimentDesignAgent(timeline_weeks=12)
        
        design = agent.design_experiment(
            topic='Timeline test',
            literature_review={'total_papers': 5, 'results': {}},
            analysis_results={'significant_genes': 3}
        )
        
        timeline = design['timeline']
        
        assert len(timeline) == 4  # 4 phases
        for phase in timeline:
            assert 'phase' in phase
            assert 'duration' in phase
            assert 'tasks' in phase
            assert len(phase['tasks']) > 0
    
    def test_sample_size_calculation(self):
        """Test sample size estimation"""
        agent = ExperimentDesignAgent()
        
        design = agent.design_experiment(
            topic='Sample size test',
            literature_review={'total_papers': 8, 'results': {}},
            analysis_results={'significant_genes': 12}
        )
        
        sample_size = design['sample_size']
        
        assert 'biological_replicates' in sample_size
        assert 'technical_replicates' in sample_size
        assert sample_size['biological_replicates'] >= 3
        assert sample_size['technical_replicates'] == 3


class TestValidationCriteria:
    """Test validation criteria inclusion"""
    
    def test_criteria_for_gene_validation(self):
        """Test gene validation criteria"""
        agent = ExperimentDesignAgent()
        
        design = agent.design_experiment(
            topic='Gene validation',
            literature_review={'total_papers': 6, 'results': {}},
            analysis_results={
                'significant_genes': 8,
                'top_genes': [
                    {'gene': 'GENE_A'},
                    {'gene': 'GENE_B'},
                    {'gene': 'GENE_C'}
                ]
            }
        )
        
        methods = design['methods']
        
        qpcr_method = next((m for m in methods if 'qPCR' in m['name'].lower() or 'RT-PCR' in m['name']), None)
        assert qpcr_method is not None
        assert 'target_genes' in qpcr_method
        assert len(qpcr_method['target_genes']) > 0
    
    def test_criteria_for_pathway_validation(self):
        """Test pathway validation criteria"""
        agent = ExperimentDesignAgent()
        
        design = agent.design_experiment(
            topic='Pathway validation',
            literature_review={'total_papers': 12, 'results': {}},
            analysis_results={'significant_genes': 15}
        )
        
        functional_method = next(
            (m for m in design['methods'] if 'Functional' in m['name']),
            None
        )
        assert functional_method is not None
        assert 'assays' in functional_method
        assert len(functional_method['assays']) > 0


class TestEthicsAndCompliance:
    """Test ethics and compliance considerations"""
    
    def test_ethics_review_included(self):
        """Test ethics review section"""
        agent = ExperimentDesignAgent()
        
        design = agent.design_experiment(
            topic='Ethics test',
            literature_review={'total_papers': 7, 'results': {}},
            analysis_results={'significant_genes': 9}
        )
        
        ethics = design['ethics_considerations']
        
        assert 'irb_approval_required' in ethics
        assert ethics['irb_approval_required'] == True
        assert 'ethical_considerations' in ethics
        assert len(ethics['ethical_considerations']) > 0
        assert 'compliance_checklist' in ethics
    
    def test_reproducibility_section(self):
        """Test reproducibility measures"""
        agent = ExperimentDesignAgent()
        
        design = agent.design_experiment(
            topic='Reproducibility test',
            literature_review={'total_papers': 9, 'results': {}},
            analysis_results={'significant_genes': 11}
        )
        
        repro = design['reproducibility']
        
        assert 'protocols_publicly_available' in repro
        assert repro['protocols_publicly_available'] == True
        assert 'data_sharing_plan' in repro
        assert 'code_availability' in repro


if __name__ == '__main__':
    pytest.main([__file__, '-v'])