"""Performance benchmark tests for BioAgent"""
import pytest
import numpy as np
import time
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bioagent.utils.validation import validate_gene_data
from bioagent.utils.text import extract_keywords, summarize_text, clean_text
from bioagent.utils.stats import bh_correction, calculate_log2fc
from bioagent.agents.data_agent import DataAnalysisAgent
from bioagent.agents.literature_agent import LiteratureAgent
from bioagent.agents.paper_agent import PaperWritingAgent
from bioagent.agents.experimental_agent import ExperimentDesignAgent


class TestValidationPerformance:
    """Benchmark data validation performance"""
    
    @pytest.fixture
    def large_dataset_1k(self):
        """Generate 1000 gene entries"""
        np.random.seed(42)
        return [
            {
                'gene_id': f'GENE_{i:06d}',
                'log2fc': round(np.random.uniform(-5, 5), 4),
                'p_value': round(np.random.uniform(0, 0.001), 6)
            }
            for i in range(1000)
        ]
    
    @pytest.fixture
    def large_dataset_10k(self):
        """Generate 10000 gene entries"""
        np.random.seed(123)
        return [
            {
                'gene_id': f'GENE_{i:06d}',
                'log2fc': round(np.random.uniform(-5, 5), 4),
                'p_value': round(np.random.uniform(0, 0.001), 6)
            }
            for i in range(10000)
        ]
    
    def test_validation_speed_1k(self, large_dataset_1k):
        """Test validation speed for 1K entries (< 100ms)"""
        start = time.time()
        valid, invalid = validate_gene_data(large_dataset_1k)
        elapsed = time.time() - start
        
        assert len(valid) == 1000
        assert elapsed < 0.1, f"Validation took {elapsed:.3f}s (should be < 100ms)"
    
    def test_validation_speed_10k(self, large_dataset_10k):
        """Test validation speed for 10K entries (< 500ms)"""
        start = time.time()
        valid, invalid = validate_gene_data(large_dataset_10k)
        elapsed = time.time() - start
        
        assert len(valid) == 10000
        assert elapsed < 0.5, f"Validation took {elapsed:.3f}s (should be < 500ms)"


class TestTextProcessingPerformance:
    """Benchmark text processing performance"""
    
    @pytest.fixture
    def long_abstract(self):
        """Generate a long abstract (~5KB)"""
        base_text = """
        Breast cancer is one of the most common malignancies affecting women worldwide. 
        BRCA1 and BRCA2 gene mutations significantly increase the risk of developing 
        breast and ovarian cancer. This comprehensive study analyzed gene expression 
        profiles from over 2000 patients to identify key molecular signatures associated 
        with BRCA1 mutations. Our findings reveal significant dysregulation of cell cycle 
        control genes, DNA repair pathways, and apoptotic mechanisms. The identification 
        of these biomarkers provides new insights into the molecular pathogenesis of 
        hereditary breast cancer and may lead to improved diagnostic and therapeutic strategies.
        Advanced computational methods including machine learning algorithms were employed 
        to analyze high-dimensional genomic data. We identified a panel of 15 genes that 
        could serve as potential biomarkers for early detection. Pathway enrichment analysis 
        highlighted several critical biological processes including p53 signaling pathway, 
        PI3K-Akt signaling pathway, and homologous recombination repair mechanism.
        """
        return base_text * 20  # ~5KB
    
    def test_clean_text_performance(self, long_abstract):
        """Test text cleaning speed for 5KB text (< 50ms)"""
        iterations = 100
        
        start = time.time()
        for _ in range(iterations):
            clean_text(long_abstract)
        elapsed = time.time() - start
        
        avg_time = elapsed / iterations
        assert avg_time < 0.05, f"Average clean time: {avg_time*1000:.2f}ms (should be < 50ms)"
    
    def test_keyword_extraction_performance(self, long_abstract):
        """Test keyword extraction speed (< 200ms)"""
        start = time.time()
        keywords = extract_keywords(long_abstract)
        elapsed = time.time() - start
        
        assert isinstance(keywords, list)
        assert elapsed < 0.2, f"Extraction took {elapsed*1000:.2f}ms"
    
    def test_summarization_performance(self, long_abstract):
        """Test summarization speed (< 300ms)"""
        start = time.time()
        summary = summarize_text(long_abstract, max_sentences=3)
        elapsed = time.time() - start
        
        assert isinstance(summary, str)
        assert len(summary) < len(long_abstract)
        assert elapsed < 0.3, f"Summarization took {elapsed*1000:.2f}ms"


class TestStatisticalPerformance:
    """Benchmark statistical calculation performance"""
    
    @pytest.fixture
    def large_pvalue_list(self):
        """Generate 10000 p-values"""
        np.random.seed(42)
        return list(np.random.uniform(0, 0.001, 10000))
    
    def test_bh_correction_speed_10k(self, large_pvalue_list):
        """Test BH correction speed for 10K values (< 200ms)"""
        start = time.time()
        corrected = bh_correction(large_pvalue_list)
        elapsed = time.time() - start
        
        assert len(corrected) == 10000
        assert elapsed < 0.2, f"BH correction took {elapsed*1000:.2f}ms"
        
        # Verify monotonicity (allow small numerical differences)
        for i in range(len(corrected)-1):
            assert corrected[i] <= corrected[i+1] + 0.01, f"Monotonicity violated at index {i}: {corrected[i]} > {corrected[i+1]}"
    
    def test_log2fc_batch_calculation(self):
        """Test batch log2FC calculation speed"""
        n = 10000
        np.random.seed(42)
        treatments = np.abs(np.random.normal(10, 3, n))
        controls = np.abs(np.random.normal(8, 2, n)) + 0.01  # Avoid zeros
        
        start = time.time()
        results = [calculate_log2fc(t, c) for t, c in zip(treatments, controls)]
        elapsed = time.time() - start
        
        assert len(results) == n
        assert elapsed < 0.05, f"Batch calculation took {elapsed*1000:.2f}ms"


class TestAgentPerformance:
    """Benchmark agent initialization and basic operations"""
    
    def test_literature_agent_init_speed(self):
        """Test LiteratureAgent initialization speed (< 50ms)"""
        start = time.time()
        agent = LiteratureAgent(max_results=100)
        elapsed = time.time() - start
        
        assert agent is not None
        assert elapsed < 0.05, f"Init took {elapsed*1000:.2f}ms"
    
    def test_data_agent_analysis_speed(self):
        """Test DataAnalysisAgent analysis speed with 1K genes (< 1s)"""
        np.random.seed(42)
        gene_data = [
            {
                'gene_id': f'GENE_{i:06d}',
                'log2fc': round(np.random.uniform(-3, 3), 4),
                'p_value': round(np.random.uniform(0, 0.001), 6)
            }
            for i in range(1000)
        ]
        
        agent = DataAnalysisAgent(significance_threshold=0.05)
        
        start = time.time()
        result = agent.analyze_data(gene_data=gene_data, analysis_type="differential_expression")
        elapsed = time.time() - start
        
        assert result is not None
        assert result['total_genes_analyzed'] == 1000
        assert elapsed < 1.0, f"Analysis took {elapsed:.2f}s (should be < 1s)"
    
    def test_paper_agent_generation_speed(self):
        """Test PaperWritingAgent generation speed (< 2s)"""
        agent = PaperWritingAgent(template="iclr", max_words=9000)
        
        sample_inputs = {
            'topic': 'BRCA1 mutations in breast cancer',
            'literature_review': {'total_papers': 25, 'results': {}},
            'analysis_results': {
                'significant_genes': 150,
                'upregulated_genes': 80,
                'downregulated_genes': 70,
                'top_upregulated': [
                    {'gene': f'GENE_{i}', 'log2fc': float(i/10), 'p_value': 0.001}
                    for i in range(10)
                ],
                'enriched_pathways': [
                    {'pathway': f'Pathway_{i}', 'fdr': 0.001 * i}
                    for i in range(5)
                ]
            }
        }
        
        start = time.time()
        paper = agent.generate_paper(**sample_inputs)
        elapsed = time.time() - start
        
        assert paper is not None
        assert 'title' in paper
        assert 'abstract' in paper
        assert elapsed < 2.0, f"Generation took {elapsed:.2f}s (should be < 2s)"
    
    def test_experiment_design_generation_speed(self):
        """Test ExperimentDesignAgent generation speed (< 1s)"""
        agent = ExperimentDesignAgent(budget=50000.0, timeline_weeks=26)
        
        inputs = {
            'topic': 'Comprehensive validation study',
            'literature_review': {'total_papers': 30, 'results': {}},
            'analysis_results': {
                'significant_genes': 200,
                'top_genes': [
                    {'gene': f'TARGET_{i}', 'log2fc': float(i/5)}
                    for i in range(10)
                ]
            }
        }
        
        start = time.time()
        design = agent.design_experiment(**inputs)
        elapsed = time.time() - start
        
        assert design is not None
        assert 'methods' in design
        assert 'timeline' in design
        assert elapsed < 1.0, f"Design generation took {elapsed:.2f}s (should be < 1s)"


class TestMemoryEfficiency:
    """Test memory usage patterns"""
    
    def test_large_data_memory_footprint(self):
        """Test that processing 10K entries doesn't cause memory issues"""
        import sys
        np.random.seed(42)
        
        # Generate large dataset
        large_data = [
            {
                'gene_id': f'GENE_{i:06d}',
                'log2fc': round(np.random.uniform(-5, 5), 4),
                'p_value': round(np.random.uniform(0, 0.001), 6),
                'padj': 0.0
            }
            for i in range(10000)
        ]
        
        # Get initial size
        size_before = sys.getsizeof(large_data)
        
        # Process data
        valid, invalid = validate_gene_data(large_data)
        
        # Check result sizes are reasonable
        size_valid = sys.getsizeof(valid)
        size_invalid = sys.getsizeof(invalid)
        
        # Should not blow up memory excessively
        assert size_valid < size_before * 1.5  # Max 50% overhead
        assert size_invalid < 1000  # Invalid should be small (all valid)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])