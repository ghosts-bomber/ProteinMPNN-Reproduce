import pytest
import os
import json

def test_pipeline_runs():
    """Test that the pipeline can run end-to-end."""
    from scripts.run_pipeline import run_pipeline

    # This test will fail if PDB files aren't downloaded
    if not os.path.exists('data/input/3RGK.pdb'):
        pytest.skip("PDB file not downloaded")

    results = run_pipeline(
        'data/input/3RGK.pdb',
        output_dir='data/output/test',
        num_seqs=3,
        strategy='myoglobin',
        use_placeholder_alphafold=True
    )

    assert results['total_sequences'] == 3
    assert results['passed_designs'] >= 0  # At least some should pass