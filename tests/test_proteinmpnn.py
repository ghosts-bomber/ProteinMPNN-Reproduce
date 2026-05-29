# tests/test_proteinmpnn.py
import pytest
import os

def test_proteinmpnn_import():
    """Test that ProteinMPNN can be imported."""
    try:
        from ProteinMPNN.protein_mpnn import ProteinMPNN
        assert True
    except ImportError:
        pytest.skip("ProteinMPNN not installed")

def test_sequence_generation():
    """Test basic sequence generation."""
    # This requires actual model weights
    pytest.skip("Requires model weights download")