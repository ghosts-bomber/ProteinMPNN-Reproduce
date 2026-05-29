# tests/test_evaluate.py
import pytest
import json
import os
import numpy as np

def test_filter_by_plddt():
    """Test pLDDT filtering."""
    from scripts.evaluate import filter_by_plddt

    results = [
        {'sequence': 'ACDEFGH', 'pLDDT': 90},
        {'sequence': 'HHHHHHH', 'pLDDT': 85},
        {'sequence': 'LLLLLLL', 'pLDDT': 50},
    ]

    filtered = filter_by_plddt(results, threshold=85.0)
    assert len(filtered) == 2

def test_compute_rmsd():
    """Test RMSD computation."""
    from scripts.evaluate import compute_rmsd

    # Two identical structures
    coords1 = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]])
    coords2 = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]])

    rmsd = compute_rmsd(coords1, coords2)
    assert rmsd < 0.01

    # Two different structures
    coords3 = np.array([[0, 0, 0], [2, 0, 0], [0, 2, 0]])
    rmsd = compute_rmsd(coords1, coords3)
    assert rmsd > 0.5

def test_sequence_similarity():
    """Test sequence similarity calculation."""
    from scripts.evaluate import sequence_similarity

    seq1 = "ACDEFGH"
    seq2 = "ACDEFGH"
    seq3 = "AAAAAAA"

    sim1 = sequence_similarity(seq1, seq2)
    sim2 = sequence_similarity(seq1, seq3)

    assert sim1 > 0.9
    assert sim2 < 0.5