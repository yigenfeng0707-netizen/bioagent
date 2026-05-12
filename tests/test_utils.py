"""Tests for utility functions and helper modules"""
import pytest
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


class TestFileOperations:
    """Test file I/O utility functions"""
    
    def test_output_directory_creation(self):
        """Test that output directory can be created"""
        from bioagent.config import ensure_directory
        
        test_dir = "test_output_temp"
        
        try:
            result = ensure_directory(test_dir)
            assert os.path.exists(test_dir)
            assert result == test_dir or result is True
        finally:
            if os.path.exists(test_dir):
                import shutil
                shutil.rmtree(test_dir)
    
    def test_config_file_loading(self):
        """Test that config files can be loaded"""
        from bioagent.config import load_config
        
        # Create temp config file
        test_config = """
project_name: BioAgent_Test
version: 1.0.0
max_papers: 50
"""
        config_path = "test_config_temp.yaml"
        
        with open(config_path, 'w') as f:
            f.write(test_config)
        
        try:
            config = load_config(config_path)
            assert config is not None
            assert config.get('project_name') == 'BioAgent_Test'
        finally:
            if os.path.exists(config_path):
                os.remove(config_path)


class TestDataValidation:
    """Test data validation utilities"""
    
    @pytest.fixture
    def valid_gene_data(self):
        return [
            {'gene_id': f'GENE_{i}', 'log2fc': float(i/10), 'p_value': 0.01}
            for i in range(10)
        ]
    
    @pytest.fixture
    def invalid_gene_data(self):
        return [
            {'gene_id': None, 'log2fc': 'invalid', 'p_value': -1},
            {'gene_id': '', 'log2fc': 1.5, 'p_value': 1.5},  # p-value > 1 invalid
        ]
    
    def test_validate_gene_entries(self, valid_gene_data):
        """Test validation of gene data entries"""
        from bioagent.utils.validation import validate_gene_data
        
        valid, invalid = validate_gene_data(valid_gene_data)
        
        assert len(valid) > 0
        assert len(invalid) == 0
    
    def test_detect_invalid_data(self, invalid_gene_data):
        """Test detection of invalid entries"""
        from bioagent.utils.validation import validate_gene_data
        
        valid, invalid = validate_gene_data(invalid_gene_data)
        
        assert len(invalid) > 0
    
    def test_relevance_score_range(self):
        """Test that relevance scores are in [0,1] range"""
        from bioagent.utils.validation import validate_paper
        
        valid_paper = {
            'title': 'Test paper',
            'relevance_score': 0.85,
            'year': 2024
        }
        
        result = validate_paper(valid_paper)
        assert result['relevance_score'] <= 1.0
        assert result['relevance_score'] >= 0.0


class TestTextProcessing:
    """Test text processing utilities"""
    
    def test_text_cleaning(self):
        """Test text cleaning functions"""
        from bioagent.utils.text import clean_text
        
        dirty = "  Hello   World!  \n\t"
        clean = clean_text(dirty)
        
        assert clean == "Hello World!"
        assert not clean.startswith(' ')
        assert not clean.endswith(' ')
    
    def test_keyword_extraction(self):
        """Test keyword extraction from text"""
        from bioagent.utils.text import extract_keywords
        
        text = "BRCA1 gene mutations cause breast cancer through cell cycle disruption and genetic analysis"
        keywords = extract_keywords(text)
        
        assert isinstance(keywords, list)
        assert len(keywords) > 3
        # Check that biological terms are extracted
        assert any('cancer' in k.lower() or 'gene' in k.lower() or 'cell' in k.lower() for k in keywords)
    
    def test_abstract_summarization(self):
        """Test abstract/paper summarization"""
        from bioagent.utils.text import summarize_text
        
        long_text = """This is a very long abstract that describes a comprehensive 
        study about BRCA1 gene mutations and their effects on breast cancer 
        development. The study includes extensive analysis of multiple patient 
        cohorts and various experimental conditions. We found significant 
        correlations between mutation types and clinical outcomes."""
        
        summary = summarize_text(long_text, max_sentences=2)
        
        assert isinstance(summary, str)
        assert len(summary) < len(long_text)  # Should be shorter
        assert len(summary.split('.')) <= 3  # Max 2-3 sentences


class TestStatisticalCalculations:
    """Test statistical calculation utilities"""
    
    def test_log_fold_change_calculation(self):
        """Test log2 fold change calculation"""
        from bioagent.utils.stats import calculate_log2fc
        import numpy as np
        
        log2fc = calculate_log2fc(treatment_mean=20, control_mean=10)
        expected = np.log2(20 / 10)
        
        assert abs(log2fc - expected) < 0.001
    
    def test_bh_correction(self):
        """Test Benjamini-Hochberg FDR correction"""
        from bioagent.utils.stats import bh_correction
        
        p_values = [0.001, 0.005, 0.01, 0.02, 0.05, 0.1, 0.15, 0.2]
        corrected = bh_correction(p_values)
        
        assert len(corrected) == len(p_values)
        # Corrected values should be >= original (for FDR)
        for orig, corr in zip(p_values, corrected):
            assert corr >= orig * 0.9  # Allow small numerical differences
    
    def test_effect_size_interpretation(self):
        """Test effect size interpretation"""
        from bioagent.utils.stats import interpret_effect_size
        
        large_effect = interpret_effect_size(2.5)
        small_effect = interpret_effect_size(0.3)
        
        assert 'large' in large_effect.lower() or 'strong' in large_effect.lower()
        assert 'small' in small_effect.lower() or 'weak' in small_effect.lower()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])