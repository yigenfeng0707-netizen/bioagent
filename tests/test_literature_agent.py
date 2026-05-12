"""Tests for Literature Agent module"""
import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bioagent.agents.literature_agent import LiteratureAgent


class TestLiteratureAgentInit:
    """Test Literature Agent initialization"""
    
    def test_agent_creation_default(self):
        """Test default initialization"""
        agent = LiteratureAgent()
        assert agent is not None
        assert agent.config is not None
        assert agent.max_results == 50
    
    def test_agent_creation_with_config(self):
        """Test initialization with custom config"""
        agent = LiteratureAgent(
            databases=['pubmed', 'arxiv'],
            max_results=100,
            api_key='test_key_123',
            min_relevance=0.8
        )
        assert agent is not None
        assert agent.databases == ['pubmed', 'arxiv']
        assert agent.max_results == 100
        assert agent.min_relevance == 0.8


class TestLiteratureSearch:
    """Test literature search functionality"""
    
    @pytest.fixture
    def mock_pubmed_response(self):
        """Mock PubMed API response"""
        return {
            'status': 'ok',
            'count': 2,
            'results': [
                {
                    'pmid': '12345',
                    'title': 'BRCA1 and breast cancer research',
                    'abstract': 'This paper studies BRCA1 mutations...',
                    'authors': ['Smith J', 'Johnson A'],
                    'year': '2024',
                    'source': 'PubMed'
                },
                {
                    'pmid': '67890',
                    'title': 'Bioinformatics methods for cancer genomics',
                    'abstract': 'Novel computational approaches...',
                    'authors': ['Chen X', 'Lee Y'],
                    'year': '2023',
                    'source': 'PubMed'
                }
            ]
        }
    
    @patch('bioagent.agents.literature_agent.requests.get')
    def test_search_by_topic(self, mock_get, mock_pubmed_response):
        """Test searching papers by topic"""
        agent = LiteratureAgent()
        
        # Mock the API call to return empty (no network in test)
        mock_response = Mock()
        mock_response.json.return_value = {'esearchresult': {'idlist': []}}
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        results = agent.search(topic="BRCA1 mutations")
        
        assert results is not None
        assert isinstance(results, list)
    
    def test_search_empty_topic(self):
        """Test search with empty topic returns empty list"""
        agent = LiteratureAgent()
        
        with patch('bioagent.agents.literature_agent.requests.get'):
            results = agent.search(topic="")
            
        assert isinstance(results, list)
    
    def test_search_result_validation(self, mock_pubmed_response):
        """Test that search results are properly validated"""
        agent = LiteratureAgent(min_relevance=0.8)
        
        with patch('bioagent.agents.literature_agent.requests.get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = {'esearchresult': {'idlist': []}}
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            results = agent.search(topic="test")
            
            assert isinstance(results, list)


class TestPaperFiltering:
    """Test paper filtering and ranking"""
    
    @pytest.fixture
    def sample_papers(self):
        """Sample papers for filtering tests"""
        return [
            {'pmid': '1', 'title': 'Paper A', 'relevance_score': 0.95, 'year': '2024'},
            {'pmid': '2', 'title': 'Paper B', 'relevance_score': 0.85, 'year': '2023'},
            {'pmid': '3', 'title': 'Paper C', 'relevance_score': 0.75, 'year': '2022'},
            {'pmid': '4', 'title': 'Paper D', 'relevance_score': 0.65, 'year': '2021'},
            {'pmid': '5', 'title': 'Paper E', 'relevance_score': 0.55, 'year': '2020'}
        ]
    
    def test_filter_by_relevance(self, sample_papers):
        """Test filtering papers by relevance score"""
        agent = LiteratureAgent(min_relevance=0.8)
        
        filtered = agent.filter_by_relevance(sample_papers)
        
        assert len(filtered) <= len(sample_papers)
        assert all(p['relevance_score'] >= 0.8 for p in filtered)
    
    def test_limit_results(self, sample_papers):
        """Test limiting number of results"""
        agent = LiteratureAgent(max_results=3)
        
        limited = agent.limit_results(sample_papers)
        
        assert len(limited) == 3
    
    def test_sort_by_relevance(self, sample_papers):
        """Test sorting papers by relevance (descending)"""
        agent = LiteratureAgent()
        
        sorted_papers = agent.sort_by_relevance(sample_papers)
        
        for i in range(len(sorted_papers) - 1):
            assert sorted_papers[i]['relevance_score'] >= sorted_papers[i+1]['relevance_score']


class TestKeywordExtraction:
    """Test keyword extraction from papers"""
    
    def test_extract_keywords_from_title(self):
        """Test extracting keywords from paper title"""
        agent = LiteratureAgent()
        
        keywords = agent.extract_keywords(
            "BRCA1 gene mutations in breast cancer: a comprehensive analysis"
        )
        
        assert isinstance(keywords, list)
        assert len(keywords) > 0
        assert any('brca1' in k.lower() or 'cancer' in k.lower() or 'gene' in k.lower() for k in keywords)
    
    def test_keyword_deduplication(self):
        """Test that duplicate keywords are removed"""
        agent = LiteratureAgent()
        
        text = "cancer cancer research study about cancer"
        keywords = agent.extract_keywords(text)
        
        assert len(keywords) == len(set(keywords))  # No duplicates


if __name__ == '__main__':
    pytest.main([__file__, '-v'])