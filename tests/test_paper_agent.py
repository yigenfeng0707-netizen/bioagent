"""Tests for Paper Writing Agent module"""
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bioagent.agents.paper_agent import PaperWritingAgent


class TestPaperAgentInit:
    """Test PaperWritingAgent initialization"""
    
    def test_default_init(self):
        """Test default initialization"""
        agent = PaperWritingAgent()
        assert agent is not None
        assert agent.template == "iclr"
        assert agent.max_words == 9000
    
    def test_custom_template(self):
        """Test initialization with custom template"""
        agent = PaperWritingAgent(template="nature", max_words=12000)
        assert agent.template == "nature"
        assert agent.max_words == 12000


class TestPaperStructure:
    """Test paper structure and content generation"""
    
    @pytest.fixture
    def sample_inputs(self):
        """Sample inputs for paper generation"""
        return {
            'topic': 'BRCA1 mutations in breast cancer',
            'literature_review': {
                'total_papers': 25,
                'results': {
                    'pubmed': [
                        {
                            'title': 'BRCA1 and cancer',
                            'authors': ['Smith J', 'Johnson A'],
                            'year': '2024',
                            'source': 'PubMed'
                        }
                    ]
                }
            },
            'analysis_results': {
                'significant_genes': 15,
                'upregulated_genes': 8,
                'downregulated_genes': 7,
                'total_genes_analyzed': 100,
                'top_upregulated': [
                    {'gene': 'TP53', 'log2fc': 2.5, 'p_value': 0.001},
                    {'gene': 'BRCA1', 'log2fc': 1.8, 'p_value': 0.002}
                ],
                'enriched_pathways': [
                    {'pathway': 'p53 signaling', 'fdr': 0.005},
                    {'pathway': 'Cell cycle', 'fdr': 0.02}
                ]
            }
        }
    
    def test_abstract_generation(self, sample_inputs):
        """Test abstract generation"""
        agent = PaperWritingAgent()
        
        abstract = agent.generate_abstract(
            topic=sample_inputs['topic'],
            literature_review=sample_inputs['literature_review'],
            analysis_results=sample_inputs['analysis_results']
        )
        
        assert abstract is not None
        assert len(abstract) > 100
        assert 'Background' in abstract
        assert 'Methods' in abstract
        assert 'Results' in abstract
        assert 'Conclusions' in abstract
    
    def test_introduction_generation(self, sample_inputs):
        """Test introduction section generation"""
        agent = PaperWritingAgent()
        
        intro = agent.write_introduction(
            topic=sample_inputs['topic'],
            literature_review=sample_inputs['literature_review']
        )
        
        assert intro is not None
        assert 'Introduction' in intro
        assert sample_inputs['topic'] in intro
    
    def test_methods_section(self, sample_inputs):
        """Test methods section generation"""
        agent = PaperWritingAgent()
        
        methods = agent.write_methods(
            analysis_results=sample_inputs['analysis_results'],
            experiment_design=None
        )
        
        assert methods is not None
        assert 'Methods' in methods
        assert 'Literature Mining' in methods
    
    def test_results_section_with_tables(self, sample_inputs):
        """Test results section with data tables"""
        agent = PaperWritingAgent()
        
        results = agent.write_results(sample_inputs['analysis_results'])
        
        assert results is not None
        assert 'Results' in results
        assert str(sample_inputs['analysis_results']['significant_genes']) in results


class TestCitationFormatting:
    """Test citation and reference formatting"""
    
    def test_apa_citation_format(self):
        """Test APA citation format"""
        agent = PaperWritingAgent()
        
        lit_review = {
            'results': {
                'pubmed': [
                    {
                        'title': 'Test Paper',
                        'authors': ['John Doe', 'Jane Smith', 'Bob Johnson'],
                        'year': '2024',
                        'source': 'PubMed'
                    }
                ]
            }
        }
        
        refs = agent.format_references(lit_review)
        
        assert len(refs) > 0
        assert '[1]' in refs[0]
        assert 'Doe' in refs[0]
        assert '2024' in refs[0]
    
    def test_reference_list_generation(self):
        """Test reference list generation with multiple sources"""
        agent = PaperWritingAgent()
        
        lit_review = {
            'results': {
                'pubmed': [{'title': 'Paper 1', 'authors': ['A'], 'year': '2023', 'source': 'PubMed'}] * 10,
                'biorxiv': [{'title': 'Paper 2', 'authors': ['B'], 'year': '2024', 'source': 'bioRxiv'}] * 5
            }
        }
        
        refs = agent.format_references(lit_review)
        
        assert len(refs) == 15  # Limited to 15 per source * 1 source shown


class TestWordCountValidation:
    """Test word count management"""
    
    def test_word_count_enforcement(self):
        """Test that word count stays within limit"""
        agent = PaperWritingAgent(max_words=5000)
        
        paper = agent.generate_paper(
            topic="Short topic",
            literature_review={'total_papers': 5, 'results': {}},
            analysis_results={'significant_genes': 3}
        )
        
        assert 'word_count' in paper
        assert paper['word_count'] <= agent.max_words
    
    def test_section_balancing(self):
        """Test balanced section lengths"""
        agent = PaperWritingAgent()
        
        paper = agent.generate_paper(
            topic="Balanced test",
            literature_review={'total_papers': 10, 'results': {}},
            analysis_results={'significant_genes': 5}
        )
        
        sections = paper['sections']
        
        assert 'introduction' in sections
        assert 'methods' in sections
        assert 'results' in sections
        assert 'discussion' in sections
        assert 'conclusion' in sections
        
        # All sections should have substantial content (except references which may be a list)
        for name, content in sections.items():
            if name == 'references' and isinstance(content, list):
                continue  # Skip list type validation
            assert len(content) > 100, f"Section {name} too short"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])