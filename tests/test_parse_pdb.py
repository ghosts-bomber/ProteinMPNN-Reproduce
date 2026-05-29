# tests/test_parse_pdb.py
import pytest
from scripts.parse_pdb import PDBParser

def test_parser_loads_3RGK():
    parser = PDBParser("data/input/3RGK.pdb")
    assert parser.num_residues > 0
    assert len(parser.sequence) > 0

def test_parser_extracts_coordinates():
    parser = PDBParser("data/input/3RGK.pdb")
    coords = parser.get_ca_coordinates()
    assert coords.shape[1] == 3  # x, y, z
    assert coords.shape[0] > 100  # typical protein

def test_parser_builds_graph():
    parser = PDBParser("data/input/3RGK.pdb")
    graph = parser.build_graph()
    assert graph.num_nodes > 0
    assert graph.num_edges > 0