"""Edge case tests for validation and utility functions"""
import pytest
import numpy as np
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bioagent.utils.validation import validate_gene_data, validate_paper
from bioagent.utils.text import clean_text, extract_keywords, summarize_text
from bioagent.utils.stats import calculate_log2fc, bh_correction, interpret_effect_size


class TestValidationEdgeCases:
    """Test edge cases for data validation"""
    
    def test_none_input(self):
        """Test handling of None input"""
        valid, invalid = validate_gene_data([None])
        assert len(invalid) == 1
        assert len(valid) == 0
    
    def test_empty_list(self):
        """Test handling of empty list"""
        valid, invalid = validate_gene_data([])
        assert len(valid) == 0
        assert len(invalid) == 0
    
    def test_missing_gene_id(self):
        """Test entries with missing gene_id"""
        invalid_entries = [
            {'log2fc': 1.5, 'p_value': 0.01},
            {'gene_id': '', 'log2fc': -2.3, 'p_value': 0.05},
            {'gene_id': None, 'p_value': 0.001}
        ]
        valid, invalid = validate_gene_data(invalid_entries)
        assert len(invalid) == 3
    
    def test_extreme_p_values(self):
        """Test boundary p-values (exactly 0 and 1)"""
        edge_cases = [
            {'gene_id': 'GENE_1', 'log2fc': 2.5, 'p_value': 0.0},  # Boundary: exactly 0
            {'gene_id': 'GENE_2', 'log2fc': -1.8, 'p_value': 1.0},  # Boundary: exactly 1
            {'gene_id': 'GENE_3', 'log2fc': 0.5, 'p_value': 1e-10}  # Very small p-value
        ]
        valid, invalid = validate_gene_data(edge_cases)
        assert len(valid) == 3  # All should be valid (boundary inclusive)
    
    def test_invalid_p_values(self):
        """Test out-of-range p-values (negative or >1)"""
        invalid_cases = [
            {'gene_id': 'GENE_A', 'log2fc': 1.0, 'p_value': -0.001},  # Negative
            {'gene_id': 'GENE_B', 'log2fc': 1.0, 'p_value': 1.0001},  # Slightly >1
            {'gene_id': 'GENE_C', 'log2fc': 1.0, 'p_value': 100.0},   # Way >1
            {'gene_id': 'GENE_D', 'log2fc': 1.0, 'p_value': -100.0}   # Way negative
        ]
        valid, invalid = validate_gene_data(invalid_cases)
        assert len(invalid) == 4
    
    def test_non_numeric_log2fc(self):
        """Test non-numeric log2fc values"""
        bad_log2fc = [
            {'gene_id': 'G1', 'log2fc': 'high', 'p_value': 0.05},
            {'gene_id': 'G2', 'log2fc': '', 'p_value': 0.03},
            {'gene_id': 'G3', 'log2fc': None, 'p_value': 0.02}
        ]
        valid, invalid = validate_gene_data(bad_log2fc)
        assert len(invalid) == 3
    
    def test_mixed_valid_invalid(self):
        """Test mixed list of valid and invalid entries"""
        mixed = [
            {'gene_id': 'VALID_1', 'log2fc': 2.0, 'p_value': 0.01},      # Valid
            {'gene_id': None, 'log2fc': 1.5, 'p_value': 0.05},           # Invalid: no gene_id
            {'gene_id': 'VALID_2', 'log2fc': -1.8, 'p_value': 0.003},   # Valid
            {},                                                             # Invalid: empty dict
            {'gene_id': 'INVALID_P', 'log2fc': 0.5, 'p_value': 1.5},     # Invalid: p>1
            {'gene_id': 'VALID_3', 'log2fc': 0.0, 'p_value': 0.99}       # Valid: boundary
        ]
        valid, invalid = validate_gene_data(mixed)
        assert len(valid) == 3
        assert len(invalid) == 3
    
    def test_paper_validation_none_fields(self):
        """Test paper validation with None fields"""
        paper = {
            'title': None,
            'relevance_score': 'not_a_number',
            'year': 'invalid'
        }
        result = validate_paper(paper)
        assert result['relevance_score'] == 0.5  # Default fallback
        assert result['year'] is None  # Invalid year becomes None
    
    def test_paper_validation_extreme_scores(self):
        """Test paper validation with extreme relevance scores"""
        high_paper = {'relevance_score': 999.9}
        low_paper = {'relevance_score': -50.0}
        
        high_result = validate_paper(high_paper)
        low_result = validate_paper(low_paper)
        
        assert high_result['relevance_score'] == 1.0  # Capped at 1.0
        assert low_result['relevance_score'] == 0.0   # Capped at 0.0


class TestTextProcessingEdgeCases:
    """Test edge cases for text processing"""
    
    def test_empty_string(self):
        """Test processing of empty string"""
        assert clean_text("") == ""
        assert extract_keywords("") == []
        assert summarize_text("", max_sentences=3) == ""
    
    def test_whitespace_only(self):
        """Test string with only whitespace"""
        assert clean_text("   \t\n  ") == ""
    
    def test_unicode_characters(self):
        """Test handling of Unicode characters"""
        text = "BRCA1基因突变与乳腺癌研究"
        cleaned = clean_text(text)
        assert "BRCA1" in cleaned
        assert len(cleaned) > 0
    
    def test_very_long_text(self):
        """Test processing of very long text (>10KB)"""
        long_text = "This is a test sentence. " * 500  # ~10KB
        
        summary = summarize_text(long_text, max_sentences=2)
        assert isinstance(summary, str)
        assert len(summary) < len(long_text)
    
    def test_single_word_input(self):
        """Test single word input for keyword extraction"""
        keywords = extract_keywords("cancer")
        assert isinstance(keywords, list)
    
    def test_special_characters_only(self):
        """Test string with only special characters"""
        result = clean_text("@#$%^&*()")
        assert result == "" or result == "()"  # Parentheses may be preserved
    
    def test_numbers_in_text(self):
        """Test text with numbers"""
        text = "Study of BRCA1 gene in 2024 patients"
        keywords = extract_keywords(text)
        assert any('brca1' in k.lower() or 'patients' in k.lower() for k in keywords)


class TestStatisticalEdgeCases:
    """Test edge cases for statistical calculations"""
    
    def test_zero_control_mean(self):
        """Test log2FC when control mean is zero"""
        log2fc = calculate_log2fc(treatment_mean=10, control_mean=0)
        assert not np.isinf(log2fc)  # Should handle gracefully
        assert not np.isnan(log2fc)
    
    def test_negative_control_mean(self):
        """Test log2FC when control mean is negative"""
        log2fc = calculate_log2fc(treatment_mean=-5, control_mean=-10)
        expected = np.log2(0.5)
        assert abs(log2fc - expected) < 0.001
    
    def test_empty_bh_correction(self):
        """Test BH correction with empty list"""
        result = bh_correction([])
        assert result == []
    
    def test_single_p_value(self):
        """Test BH correction with single p-value"""
        result = bh_correction([0.05])
        assert len(result) == 1
        assert result[0] >= 0.05  # Corrected should be >= original
    
    def test_identical_p_values(self):
        """Test BH correction with identical p-values"""
        p_vals = [0.05] * 10
        corrected = bh_correction(p_vals)
        assert len(corrected) == 10
        # All should have same correction factor applied
        assert all(c >= 0.05 for c in corrected)
    
    def test_effect_size_zero(self):
        """Test effect size interpretation for d=0"""
        result = interpret_effect_size(0.0)
        assert 'negligible' in result.lower()
    
    def test_very_large_effect_size(self):
        """Test effect size interpretation for very large d"""
        result = interpret_effect_size(10.0)
        assert 'large' in result.lower() or 'strong' in result.lower()
    
    def test_negative_effect_sizes(self):
        """Test effect sizes with negative values"""
        neg_large = interpret_effect_size(-2.5)
        neg_small = interpret_effect_size(-0.3)
        
        assert 'negative' in neg_large.lower()
        assert 'negative' in neg_small.lower()


class TestDataIntegrity:
    """Test data integrity under various conditions"""
    
    def test_large_dataset_validation(self):
        """Test validation performance on larger dataset (1000 entries)"""
        import numpy as np
        np.random.seed(42)
        
        large_data = []
        for i in range(1000):
            entry = {
                'gene_id': f'GENE_{i:06d}',
                'log2fc': round(np.random.uniform(-5, 5), 4),
                'p_value': round(np.random.uniform(0, 1), 6)
            }
            large_data.append(entry)
        
        valid, invalid = validate_gene_data(large_data)
        
        # All should be valid (we constructed them correctly)
        assert len(valid) == 1000
        assert len(invalid) == 0
    
    def test_malformed_json_like_data(self):
        """Test data that looks like JSON but has issues"""
        weird_data = [
            "this is a string",
            12345,
            ['list', 'of', 'items'],
            {'nested': {'dict': True}},
            True,
            False
        ]
        valid, invalid = validate_gene_data(weird_data)
        assert len(invalid) == 6  # All should be invalid


if __name__ == '__main__':
    pytest.main([__file__, '-v'])