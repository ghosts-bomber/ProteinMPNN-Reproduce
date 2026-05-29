# tests/test_fixed_residues.py
import pytest
from scripts.fixed_residues import FixedResiduesDetector

def test_detector_loads_pdb():
    detector = FixedResiduesDetector("data/input/3RGK.pdb")
    assert detector.parser is not None

def test_heme_binding_sites():
    """Myoglobin should have heme-related fixed sites."""
    detector = FixedResiduesDetector("data/input/3RGK.pdb")
    # Heme is bound near residue 64 (His64) and others
    fixed = detector.get_heme_binding_sites()
    assert len(fixed) > 0

def test_active_site_detection():
    """TEV protease should detect active site residues."""
    detector = FixedResiduesDetector("data/input/1LVM.pdb")
    fixed = detector.get_active_site_residues(substrate_pos=(50, 51, 52))
    assert len(fixed) > 0