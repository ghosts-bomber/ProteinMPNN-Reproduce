#!/usr/bin/env python3
"""
End-to-end pipeline for ProteinMPNN protein design.
Combines all modules: PDB parsing, fixed residues, ProteinMPNN, AlphaFold2, evaluation.
"""

import argparse
import os
import json
import sys

def run_pipeline(pdb_path, output_dir='data/output', num_seqs=10,
                  strategy='myoglobin', use_placeholder_alphafold=False):
    """
    Run the complete ProteinMPNN design pipeline.

    Args:
        pdb_path: Input PDB file path
        output_dir: Output directory
        num_seqs: Number of sequences to generate
        strategy: 'myoglobin' or 'tev'
        use_placeholder_alphafold: Use placeholder results (no GPU)

    Returns:
        Dict with pipeline results
    """
    print("=" * 60)
    print("ProteinMPNN Design Pipeline")
    print("=" * 60)

    os.makedirs(output_dir, exist_ok=True)

    # Step 1: Parse PDB
    print("\n[1/5] Parsing PDB file...")
    from scripts.parse_pdb import PDBParser
    parser = PDBParser(pdb_path)
    print(f"  - Loaded {parser.num_residues} residues")

    # Step 2: Detect fixed residues
    print("\n[2/5] Detecting fixed residues...")
    from scripts.fixed_residues import FixedResiduesDetector
    detector = FixedResiduesDetector(pdb_path)
    fixed_indices = detector.get_fixed_residues(strategy)
    print(f"  - Fixed {len(fixed_indices)} residues")

    # Step 3: Generate sequences with ProteinMPNN
    print("\n[3/5] Running ProteinMPNN sequence generation...")
    from scripts.run_proteinmpnn import ProteinMPNNRunner
    runner = ProteinMPNNRunner(pdb_path, fixed_indices, num_seqs)
    sequences = runner.run(os.path.join(output_dir, 'sequences.json'))
    print(f"  - Generated {len(sequences)} sequences")

    # Step 4: Predict structures with AlphaFold2
    print("\n[4/5] Running AlphaFold2 structure prediction...")
    if use_placeholder_alphafold:
        print("  - Using placeholder results (no GPU)")
        from scripts.call_alphafold import AlphaFoldCaller
        caller = AlphaFoldCaller(os.path.join(output_dir, 'sequences.json'), output_dir)
        caller.generate_placeholders()
    else:
        print("  - Please run notebooks/alphafold_colab.ipynb in Google Colab")
    print(f"  - Results saved to {output_dir}/alphafold_results.json")

    # Step 5: Evaluate and filter
    print("\n[5/5] Evaluating designs...")
    from scripts.evaluate import evaluate_designs
    results = evaluate_designs(
        os.path.join(output_dir, 'sequences.json'),
        os.path.join(output_dir, 'alphafold_results.json'),
        reference_seq=parser.sequence,
        plddt_threshold=85.0
    )
    print(f"  - {results['passed_designs']} designs passed filtering")

    # Save final results
    final_output = os.path.join(output_dir, 'final_designs.json')
    with open(final_output, 'w') as f:
        json.dump(results, f, indent=2)

    print("\n" + "=" * 60)
    print("Pipeline complete!")
    print(f"Results saved to: {final_output}")
    print("=" * 60)

    return results

def main():
    parser = argparse.ArgumentParser(description='Run ProteinMPNN design pipeline')
    parser.add_argument('--pdb', required=True, help='Input PDB file')
    parser.add_argument('--output_dir', default='data/output', help='Output directory')
    parser.add_argument('--num_seqs', type=int, default=10, help='Number of sequences')
    parser.add_argument('--strategy', choices=['myoglobin', 'tev'], default='myoglobin')
    parser.add_argument('--use_placeholder', action='store_true',
                        help='Use placeholder AlphaFold results')
    args = parser.parse_args()

    run_pipeline(args.pdb, args.output_dir, args.num_seqs,
                  args.strategy, args.use_placeholder)

if __name__ == '__main__':
    main()