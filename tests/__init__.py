# BioAgent Test Suite
# Unit tests for all modules

import pytest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

@pytest.fixture(scope="session")
def test_config():
    """Test configuration fixture"""
    return {
        'project_name': 'BioAgent',
        'version': '1.0.0',
        'data_dir': os.path.join(os.path.dirname(__file__), '..', 'test_data'),
        'output_dir': os.path.join(os.path.dirname(__file__), '..', 'test_output')
    }