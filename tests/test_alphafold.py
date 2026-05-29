# tests/test_alphafold.py
import pytest
import os
import sys
import json

# Add project root to path for module imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_caller_placeholder():
    """Test placeholder generation."""
    from scripts.call_alphafold import AlphaFoldCaller

    # Create test sequences file
    test_seqs = {'sequences': ['ACDEFGHIKLMNPQRSTVWY'] * 3}
    os.makedirs('data/output', exist_ok=True)
    with open('data/output/test_seqs.json', 'w') as f:
        json.dump(test_seqs, f)

    caller = AlphaFoldCaller('data/output/test_seqs.json', 'data/output')
    result_path = caller.generate_placeholders()

    assert os.path.exists(result_path)

    with open(result_path) as f:
        results = json.load(f)

    assert len(results) == 3
    assert all('pLDDT' in r for r in results)