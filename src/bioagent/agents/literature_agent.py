"""
Literature Agent - Handles literature search, retrieval, and summarization
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from functools import lru_cache
import xml.etree.ElementTree as ET
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from ..config import Config

logger = logging.getLogger(__name__)

# Constants
DEFAULT_MAX_RESULTS = 50
DEFAULT_MIN_RELEVANCE = 0.0
DEFAULT_TIMEOUT = 30
MAX_RETRIES = 3
BACKOFF_FACTOR = 1
STATUS_FORCELIST = [502, 503, 504]
PUBMED_FETCH_LIMIT = 10
MAX_AUTHORS_DISPLAY = 5


def create_retry_session(
    retries: int = MAX_RETRIES,
    backoff_factor: float = BACKOFF_FACTOR,
    status_forcelist: List[int] = None
) -> requests.Session:
    """Create a requests session with retry logic"""
    if status_forcelist is None:
        status_forcelist = STATUS_FORCELIST
    
    session = requests.Session()
    retry = Retry(
        total=retries,
        read=retries,
        connect=retries,
        backoff_factor=backoff_factor,
        status_forcelist=status_forcelist,
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session


class LiteratureAgent:
    """
    Agent for academic literature search and review.
    Supports PubMed, bioRxiv, and arXiv APIs.
    """
    
    def __init__(
        self,
        config: Optional[Config] = None,
        databases: Optional[List[str]] = None,
        max_results: int = DEFAULT_MAX_RESULTS,
        api_key: Optional[str] = None,
        min_relevance: float = DEFAULT_MIN_RELEVANCE
    ):
        self.config = config or Config()
        self.databases = databases or ['pubmed', 'biorxiv']
        self.max_results = max_results
        self.api_key = api_key or ""
        self.min_relevance = min_relevance
        
        self.pubmed_base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
        self.biorxiv_base_url = "https://api.biorxiv.org"
        self.arxiv_base_url = "http://export.arxiv.org/api/query"
        
        # Create session with retry logic
        self.session = create_retry_session()
    
    def search(self, topic: str) -> List[Dict[str, Any]]:
        """
        Search for papers by topic (main interface for tests)
        
        Args:
            topic: Search query string
            
        Returns:
            List of paper dictionaries with relevance scores
        """
        results = self.search_and_review(
            query=topic,
            databases=self.databases,
            max_results=self.max_results
        )
        
        papers = []
        for db, db_results in results.get('results', {}).items():
            for paper in db_results:
                paper['relevance_score'] = self._calculate_relevance(paper, topic)
                papers.append(paper)
        
        return papers
    
    def _calculate_relevance(self, paper: Dict[str, Any], topic: str) -> float:
        """Calculate relevance score for a paper"""
        score = 0.5
        
        topic_words = set(topic.lower().split())
        
        if paper.get('title'):
            title_words = set(paper['title'].lower().split())
            common = topic_words & title_words
            score += len(common) * 0.1
        
        if paper.get('abstract'):
            abstract_words = set(paper['abstract'].lower().split())
            common = topic_words & abstract_words
            score += len(common) * 0.05
        
        return min(score, 1.0)
    
    def filter_by_relevance(self, papers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter papers by minimum relevance score"""
        return [p for p in papers if p.get('relevance_score', 0) >= self.min_relevance]
    
    def limit_results(self, papers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Limit number of results to max_results"""
        return papers[:self.max_results]
    
    def sort_by_relevance(self, papers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Sort papers by relevance score (descending)"""
        return sorted(papers, key=lambda x: x.get('relevance_score', 0), reverse=True)
    
    def extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text"""
        from ..utils.text import extract_keywords as utils_extract_keywords
        return utils_extract_keywords(text, top_n=10)
    
    @lru_cache(maxsize=128)
    def search_and_review(
        self,
        query: str,
        databases: tuple = ("pubmed", "biorxiv"),
        max_results: int = DEFAULT_MAX_RESULTS
    ) -> Dict[str, Any]:
        """
        Search literature and generate comprehensive review.
        Results are cached for improved performance.
        
        Args:
            query: Search query
            databases: Tuple of databases to search
            max_results: Maximum number of results per database
        
        Returns:
            Dictionary with search results and review summary
        """
        all_results = {}
        
        for db in databases:
            if db == "pubmed":
                all_results['pubmed'] = self.search_pubmed(query, max_results)
            elif db == "biorxiv":
                all_results['biorxiv'] = self.search_biorxiv(query, max_results)
            elif db == "arxiv":
                all_results['arxiv'] = self.search_arxiv(query, max_results)
        
        review = self.generate_review_summary(all_results, query)
        
        return {
            "query": query,
            "databases": list(databases),
            "results": all_results,
            "total_papers": sum(len(r) for r in all_results.values()),
            "review_summary": review,
            "timestamp": datetime.now().isoformat()
        }
    
    def search_pubmed(self, query: str, max_results: int = DEFAULT_MAX_RESULTS) -> List[Dict[str, Any]]:
        """Search PubMed database"""
        logger.info(f"Searching PubMed for: {query}")
        
        try:
            search_url = f"{self.pubmed_base_url}/esearch.fcgi"
            search_params = {
                "db": "pubmed",
                "term": query,
                "retmax": max_results,
                "retmode": "json",
                "sort": "relevance"
            }
            
            response = self.session.get(
                search_url, 
                params=search_params, 
                timeout=DEFAULT_TIMEOUT
            )
            response.raise_for_status()
            data = response.json()
            ids = data['esearchresult']['idlist']
            
            if not ids:
                logger.info("No results found in PubMed")
                return []
            
            return self.fetch_pubmed_details(ids[:min(PUBMED_FETCH_LIMIT, len(ids))])
            
        except requests.exceptions.RequestException as e:
            logger.error(f"PubMed search failed: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error in PubMed search: {e}")
            return []
    
    def fetch_pubmed_details(self, ids: List[str]) -> List[Dict[str, Any]]:
        """Fetch detailed information from PubMed"""
        if not ids:
            return []
            
        fetch_url = f"{self.pubmed_base_url}/efetch.fcgi"
        params = {
            "db": "pubmed",
            "id": ",".join(ids),
            "retmode": "xml",
            "rettype": "abstract"
        }
        
        try:
            response = self.session.get(fetch_url, params=params, timeout=DEFAULT_TIMEOUT)
            response.raise_for_status()
            
            papers = []
            root = ET.fromstring(response.content)
            
            for article in root.findall('.//PubmedArticle'):
                paper = self.parse_pubmed_article(article)
                if paper:
                    papers.append(paper)
            
            return papers
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch PubMed details: {e}")
            return []
        except ET.ParseError as e:
            logger.error(f"Failed to parse PubMed XML: {e}")
            return []
    
    def parse_pubmed_article(self, article) -> Optional[Dict[str, Any]]:
        """Parse PubMed XML article"""
        try:
            title = article.find('.//ArticleTitle')
            title = title.text if title is not None else "Unknown"
            
            abstract = article.find('.//AbstractText')
            abstract = abstract.text if abstract is not None else ""
            
            authors = []
            for author in article.findall('.//Author'):
                lastname = author.find('LastName')
                forename = author.find('ForeName')
                if lastname is not None:
                    name = f"{lastname.text}"
                    if forename is not None:
                        name += f", {forename.text}"
                    authors.append(name)
            
            pub_date = article.find('.//PubDate/Year')
            year = pub_date.text if pub_date is not None else "Unknown"
            
            pmid = article.find('.//PMID')
            pmid = pmid.text if pmid is not None else ""
            
            return {
                "title": title,
                "authors": authors[:MAX_AUTHORS_DISPLAY],
                "year": year,
                "abstract": abstract,
                "pmid": pmid,
                "source": "PubMed"
            }
        except Exception as e:
            logger.error(f"Failed to parse article: {e}")
            return None
    
    def search_biorxiv(self, query: str, max_results: int = DEFAULT_MAX_RESULTS) -> List[Dict[str, Any]]:
        """Search bioRxiv preprint server"""
        logger.info(f"Searching bioRxiv for: {query}")
        
        try:
            url = f"{self.biorxiv_base_url}/details/biorxiv/2024-01-01/2026-12-31/{max_results}"
            response = self.session.get(url, timeout=DEFAULT_TIMEOUT)
            response.raise_for_status()
            data = response.json()
            
            papers = []
            if 'collection' in data:
                for paper in data['collection']:
                    if query.lower() in paper.get('title', '').lower() or \
                       query.lower() in paper.get('abstract', '').lower():
                        papers.append({
                            "title": paper.get('title', ''),
                            "authors": paper.get('authors', '').split('; ')[:MAX_AUTHORS_DISPLAY],
                            "year": paper.get('date', '')[:4],
                            "abstract": paper.get('abstract', ''),
                            "doi": paper.get('doi', ''),
                            "source": "bioRxiv"
                        })
            
            return papers[:max_results]
            
        except requests.exceptions.RequestException as e:
            logger.error(f"bioRxiv search failed: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error in bioRxiv search: {e}")
            return []
    
    def search_arxiv(self, query: str, max_results: int = DEFAULT_MAX_RESULTS) -> List[Dict[str, Any]]:
        """Search arXiv preprint server"""
        logger.info(f"Searching arXiv for: {query}")
        
        try:
            search_query = f"all:{query}"
            url = f"{self.arxiv_base_url}?search_query={search_query}&start=0&max_results={max_results}"
            
            response = self.session.get(url, timeout=DEFAULT_TIMEOUT)
            response.raise_for_status()
            
            papers = []
            root = ET.fromstring(response.content)
            
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            for entry in root.findall('atom:entry', ns):
                title = entry.find('atom:title', ns)
                summary = entry.find('atom:summary', ns)
                published = entry.find('atom:published', ns)
                authors = entry.findall('atom:author', ns)
                
                author_names = []
                for author in authors[:MAX_AUTHORS_DISPLAY]:
                    name = author.find('atom:name', ns)
                    if name is not None:
                        author_names.append(name.text)
                
                papers.append({
                    "title": title.text if title is not None else "",
                    "authors": author_names,
                    "year": published.text[:4] if published is not None else "",
                    "abstract": summary.text if summary is not None else "",
                    "source": "arXiv"
                })
            
            return papers
            
        except requests.exceptions.RequestException as e:
            logger.error(f"arXiv search failed: {e}")
            return []
        except ET.ParseError as e:
            logger.error(f"Failed to parse arXiv XML: {e}")
            return []
    
    def generate_review_summary(self, results: Dict[str, List[Dict[str, Any]]], query: str) -> str:
        """Generate a comprehensive literature review summary"""
        total_papers = sum(len(r) for r in results.values())
        
        summary = f"## Literature Review Summary\n\n"
        summary += f"**Search Query**: {query}\n"
        summary += f"**Total Papers Found**: {total_papers}\n\n"
        
        for db, papers in results.items():
            summary += f"### {db.title()} Results ({len(papers)} papers)\n\n"
            
            for i, paper in enumerate(papers[:10], 1):
                summary += f"{i}. **{paper['title']}**\n"
                summary += f"   - Authors: {', '.join(paper.get('authors', [])[:3])} et al.\n"
                summary += f"   - Year: {paper.get('year', 'Unknown')}\n"
                if paper.get('abstract'):
                    abstract_preview = paper['abstract'][:200] + "..."
                    summary += f"   - Abstract: {abstract_preview}\n"
                summary += "\n"
        
        summary += "\n---\n"
        summary += f"*Generated by BioAgent on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*"
        
        return summary
