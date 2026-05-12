"""Comprehensive coverage tests to boost coverage from 81% to 88%+"""
import pytest
import numpy as np
import sys
import os
import tempfile
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bioagent.agents.literature_agent import LiteratureAgent
from bioagent.agents.data_agent import DataAnalysisAgent
from bioagent.agents.paper_agent import PaperWritingAgent
from bioagent.agents.experimental_agent import ExperimentDesignAgent
from bioagent.orchestrator import BioAgentOrchestrator, PipelineConfig
from bioagent.config import Config, load_config


class TestLiteratureAgentCoverage:
    """Additional tests for LiteratureAgent to reach 85%+ coverage"""
    
    @pytest.fixture
    def agent(self):
        return LiteratureAgent(max_results=10)
    
    def test_calculate_relevance_with_title_and_abstract(self, agent):
        """Test relevance calculation with both title and abstract"""
        paper = {
            'title': 'BRCA1 mutations in breast cancer research',
            'abstract': 'This study analyzes BRCA1 gene mutations in breast cancer patients'
        }
        
        score = agent._calculate_relevance(paper, "BRCA1 breast cancer")
        
        assert isinstance(score, float)
        assert 0.5 <= score <= 1.0
        assert score > 0.5  # Should have matches
    
    def test_calculate_relevance_title_only(self, agent):
        """Test relevance with title only (no abstract)"""
        paper = {
            'title': 'Cancer genomics analysis',
            'abstract': None
        }
        
        score = agent._calculate_relevance(paper, "cancer genomics")
        
        assert isinstance(score, float)
        assert score >= 0.5
    
    def test_calculate_relevance_no_match(self, agent):
        """Test relevance when no words match"""
        paper = {
            'title': 'Quantum physics theory',
            'abstract': 'Discussion of quantum mechanics'
        }
        
        score = agent._calculate_relevance(paper, "biology genetics")
        
        assert score == 0.5  # Base score only
    
    def test_search_with_mock_api_success(self, agent):
        """Test search with mocked successful API response"""
        mock_response = Mock()
        mock_response.json.return_value = {
            'esearchresult': {
                'idlist': ['12345', '67890'],
                'count': '2'
            }
        }
        mock_response.raise_for_status = Mock()
        
        with patch('bioagent.agents.literature_agent.requests.get') as mock_get:
            mock_get.return_value = mock_response
            
            result = agent.search_pubmed("test query", max_results=2)
            
            assert isinstance(result, list)
    
    def test_search_with_empty_results(self, agent):
        """Test search when API returns empty results"""
        mock_response = Mock()
        mock_response.json.return_value = {'esearchresult': {'idlist': []}}
        mock_response.raise_for_status = Mock()
        
        with patch('bioagent.agents.literature_agent.requests.get') as mock_get:
            mock_get.return_value = mock_response
            
            result = agent.search_pubmed("nonexistent", max_results=50)
            
            assert result == []
    
    def test_generate_review_summary(self, agent):
        """Test review summary generation"""
        results = {
            'pubmed': [
                {
                    'title': 'Paper A about BRCA1',
                    'authors': ['Author X'],
                    'year': '2024',
                    'abstract': 'Abstract text here',
                    'source': 'PubMed'
                },
                {
                    'title': 'Paper B on cancer',
                    'authors': ['Author Y'],
                    'year': '2023',
                    'abstract': 'Another abstract',
                    'source': 'PubMed'
                }
            ]
        }
        
        summary = agent.generate_review_summary(results, "BRCA1 cancer")
        
        assert isinstance(summary, str)
        assert len(summary) > 100
        assert 'Literature Review Summary' in summary
    
    def test_parse_pubmed_article_complete(self, agent):
        """Test parsing complete PubMed article XML"""
        from xml.etree.ElementTree import fromstring
        
        xml_str = '''
        <PubmedArticle>
            <MedlineCitation>
                <Article>
                    <ArticleTitle>Test Title</ArticleTitle>
                    <Abstract>
                        <AbstractText>This is the abstract</AbstractText>
                    </Abstract>
                    <AuthorList>
                        <Author>
                            <LastName>Smith</LastName>
                            <ForeName>John</ForeName>
                        </Author>
                    </AuthorList>
                    <Journal>
                        <JournalIssue>
                            <PubDate>
                                <Year>2024</Year>
                            </PubDate>
                        </JournalIssue>
                    </Journal>
                </Article>
            </MedlineCitation>
            <PubmedData>
                <ArticleIdList>
                    <PMID>12345</PMID>
                </ArticleIdList>
            </PubmedData>
        </PubmedArticle>
        '''
        
        article = fromstring(xml_str)
        result = agent.parse_pubmed_article(article)
        
        assert result is not None
        assert result['title'] == 'Test Title'
        assert result['pmid'] == '12345'


class TestOrchestratorCoverage:
    """Additional tests for Orchestrator to reach 88%+ coverage"""
    
    @pytest.fixture
    def valid_config(self):
        return PipelineConfig(
            topic="Test Analysis",
            max_papers=20,
            significance_threshold=0.01,
            fold_change_threshold=3.0
        )
    
    def test_pipeline_config_validation_invalid_topic(self):
        """Test validation fails with empty topic"""
        config = PipelineConfig(topic="")
        
        with pytest.raises(ValueError, match="Topic cannot be empty"):
            config.validate()
    
    def test_pipeline_config_validation_invalid_max_papers(self):
        """Test validation fails with invalid max_papers"""
        config = PipelineConfig(topic="test", max_papers=0)
        
        with pytest.raises(ValueError, match="max_papers must be between"):
            config.validate()
    
    def test_pipeline_config_validation_invalid_significance(self):
        """Test validation fails with invalid significance threshold"""
        config = PipelineConfig(topic="test", significance_threshold=0)
        
        with pytest.raises(ValueError, match="significance_threshold must be in"):
            config.validate()
    
    def test_pipeline_config_validation_invalid_foldchange(self):
        """Test validation fails with negative fold change"""
        config = PipelineConfig(topic="test", fold_change_threshold=-1)
        
        with pytest.raises(ValueError, match="fold_change_threshold must be positive"):
            config.validate()
    
    def test_orchestrator_run_with_custom_gene_data(self, valid_config):
        """Test pipeline with pre-provided gene data"""
        orchestrator = BioAgentOrchestrator(config=valid_config)
        
        custom_data = [
            {'gene_id': f'GENE_{i}', 'log2fc': float(i/10), 'p_value': 0.001}
            for i in range(15)
        ]
        
        result = orchestrator.run(gene_data=custom_data)
        
        assert result['status'] == 'completed'
        assert result['steps']['analysis']['total_genes_analyzed'] == 15
    
    def test_orchestrator_error_handling(self, valid_config):
        """Test error handling when pipeline fails"""
        orchestrator = BioAgentOrchestrator(config=valid_config)
        
        with patch.object(orchestrator.literature_agent, 'search_and_review', 
                         side_effect=Exception("API Error")):
            
            with pytest.raises(Exception, match="API Error"):
                orchestrator.run()
    
    def test_generate_sample_data_structure(self, valid_config):
        """Test that sample data has correct structure"""
        orchestrator = BioAgentOrchestrator(config=valid_config)
        
        sample_data = orchestrator._generate_sample_data()
        
        assert isinstance(sample_data, list)
        assert len(sample_data) > 0
        
        for gene in sample_data:
            assert 'gene_id' in gene
            assert 'log2fc' in gene
            assert 'p_value' in gene
            assert 'padj' in gene
    
    def test_pipeline_property(self, valid_config):
        """Test pipeline property returns correct steps"""
        orchestrator = BioAgentOrchestrator(config=valid_config)
        
        pipeline = orchestrator.pipeline
        
        assert isinstance(pipeline, list)
        assert len(pipeline) == 4
        assert 'literature_search' in pipeline
        assert 'data_analysis' in pipeline


class TestPaperAgentCoverage:
    """Additional tests for PaperWritingAgent to reach 92%+ coverage"""
    
    @pytest.fixture
    def agent(self):
        return PaperWritingAgent(template="iclr")
    
    def test_save_paper_creates_file(self, agent, tmp_path):
        """Test that save_paper creates a file on disk"""
        paper = {
            'title': 'Test Paper',
            'authors': ['Test Author'],
            'abstract': 'Test abstract',
            'keywords': ['test'],
            'sections': {
                'introduction': '# Introduction\nContent here',
                'methods': '# Methods\nMethods content',
                'conclusion': '# Conclusion\nConclusion text',
                'references': ['[1] Reference 1']
            },
            'word_count': 500
        }
        
        output_file = tmp_path / "output" / "test_paper.md"
        
        result = agent.save_paper(paper, str(output_file))
        
        assert Path(result).exists()
        assert Path(result).name == "test_paper.md"
        
        with open(result, 'r', encoding='utf-8') as f:
            content = f.read()
            assert 'Test Paper' in content
            assert 'Test Author' in content
    
    def test_save_paper_creates_directory_if_not_exists(self, agent, tmp_path):
        """Test save_paper creates output directory if it doesn't exist"""
        paper = {
            'title': 'Dir Test',
            'authors': ['A'],
            'abstract': 'B',
            'keywords': ['k'],
            'sections': {'introduction': 'Content'},
            'word_count': 100
        }
        
        output_file = tmp_path / "new_nested_dir" / "subdir" / "paper.md"
        
        result = agent.save_paper(paper, str(output_file))
        
        assert Path(result).exists()


class TestConfigCoverage:
    """Additional tests for Config to reach 88%+ coverage"""
    
    def test_ensure_directory_function(self, tmp_path):
        """Test ensure_directory utility function"""
        from bioagent.config import ensure_directory
        
        new_dir = tmp_path / "new_test_dir" / "nested"
        
        result = ensure_directory(str(new_dir))
        
        assert Path(new_dir).exists()
    
    def test_load_config_from_file(self, tmp_path):
        """Test loading config from YAML file"""
        import yaml
        
        config_dict = {
            'project_name': 'LoadedProject',
            'version': '1.5.0',
            'max_papers': 75,
            'llm': {'model_name': 'gpt-4', 'api_key': 'test_key'},
            'database': {'host': 'localhost', 'port': 5432},
            'analysis': {'significance_threshold': 0.01},
            'output': {'format': 'markdown'}
        }
        
        yaml_path = tmp_path / "loaded_config.yaml"
        with open(yaml_path, 'w') as f:
            yaml.dump(config_dict, f)
        
        loaded = load_config(str(yaml_path))
        
        assert loaded.get('project_name') == 'LoadedProject'
        assert loaded.get('max_papers') == 75


class TestDataAgentCoverage:
    """Additional tests for DataAnalysisAgent to reach 96%+ coverage"""
    
    def test_de_analysis_with_all_upregulated(self):
        """Test DE analysis when all genes are upregulated"""
        agent = DataAnalysisAgent(significance_threshold=0.05)
        
        gene_data = [
            {'gene_id': f'UP_{i}', 'log2fc': 2.0 + i*0.1, 'p_value': 0.0001 * (i+1)}
            for i in range(10)
        ]
        
        result = agent.analyze_data(gene_data=gene_data)
        
        assert result['upregulated_genes'] > 0
        assert result['downregulated_genes'] == 0
    
    def test_de_analysis_with_all_downregulated(self):
        """Test DE analysis when all genes are downregulated"""
        agent = DataAnalysisAgent(significance_threshold=0.05)
        
        gene_data = [
            {'gene_id': f'DOWN_{i}', 'log2fc': -(2.0 + i*0.1), 'p_value': 0.0001 * (i+1)}
            for i in range(10)
        ]
        
        result = agent.analyze_data(gene_data=gene_data)
        
        assert result['downregulated_genes'] > 0
        assert result['upregulated_genes'] == 0
    
    def test_pathway_enrichment_with_specific_genes(self):
        """Test pathway enrichment with specific gene list"""
        agent = DataAnalysisAgent()
        
        gene_data = [
            {'gene_id': f'TP53_PATH_{i}', 'log2fc': 1.5, 'p_value': 0.001}
            for i in range(15)
        ]
        
        result = agent.analyze_data(
            gene_data=gene_data,
            analysis_type="pathway_enrichment"
        )
        
        pathways = result.get('enriched_pathways', [])
        if isinstance(pathways, list):
            assert len(pathways) > 0
        elif isinstance(pathways, dict):
            assert len(pathways.get('enriched_pathways', [])) > 0


class TestIntegrationEndToEnd:
    """End-to-end integration tests for complete workflow"""
    
    def test_full_research_workflow_with_custom_data(self):
        """Test complete research workflow from start to finish with custom data"""
        config = PipelineConfig(
            topic="BRCA1 breast cancer",
            max_papers=30
        )
        
        custom_gene_data = [
            {'gene_id': f'GENE_{i}', 'log2fc': np.random.uniform(-3, 3), 
             'p_value': np.random.uniform(0, 0.001)}
            for i in range(25)
        ]
        
        orchestrator = BioAgentOrchestrator(config=config)
        
        result = orchestrator.run(gene_data=custom_gene_data)
        
        assert result['status'] == 'completed'
        assert result['topic'] == 'BRCA1 breast cancer'
        
        lit = result['steps']['literature']
        assert 'query' in lit
        assert 'review_summary' in lit
        
        analysis = result['steps']['analysis']
        assert analysis['total_genes_analyzed'] == 25
        
        experiment = result['steps']['experiment']
        assert 'title' in experiment
        assert 'methods' in experiment
        assert len(experiment['methods']) >= 3
        
        paper = result['steps']['paper']
        assert 'title' in paper
        assert 'abstract' in paper
        assert 'sections' in paper
        assert len(paper['sections']) >= 5
    
    def test_workflow_output_consistency(self):
        """Test that multiple runs produce consistent structure"""
        custom_data = [
            {'gene_id': f'G{i}', 'log2fc': float(i/10), 'p_value': 0.001}
            for i in range(20)
        ]
        
        config = PipelineConfig(topic="Consistency test", max_papers=15)
        
        results = []
        for _ in range(3):
            orchestrator = BioAgentOrchestrator(config=config)
            result = orchestrator.run(gene_data=custom_data)
            results.append(result)
        
        for result in results:
            assert set(result.keys()) == set(results[0].keys())
            assert set(result['steps'].keys()) == {'literature', 'analysis', 'experiment', 'paper'}


if __name__ == '__main__':
    pytest.main([__file__, '-v'])