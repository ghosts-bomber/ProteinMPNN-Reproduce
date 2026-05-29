# scripts/evaluate.py
#!/usr/bin/env python3
"""
Evaluation and filtering module for ProteinMPNN designs.
Computes pLDDT, RMSD, and sequence similarity metrics.
"""

import argparse
import json
import numpy as np
from scipy.spatial.distance import cdist
from Bio import pairwise2

def filter_by_plddt(results, threshold=85.0):
    """
    Filter designs by pLDDT score.

    Args:
        results: List of dicts with 'sequence' and 'pLDDT' keys
        threshold: Minimum pLDDT score

    Returns:
        List of filtered results
    """
    return [r for r in results if r.get('pLDDT', 0) >= threshold]

def compute_rmsd(coords1, coords2):
    """
    Compute Cα RMSD between two structures.

    Args:
        coords1: Nx3 array of coordinates
        coords2: Nx3 array of coordinates

    Returns:
        RMSD value
    """
    if coords1.shape != coords2.shape:
        raise ValueError(f"Coordinate mismatch: {coords1.shape} vs {coords2.shape}")

    diff = coords1 - coords2
    rmsd = np.sqrt(np.mean(np.sum(diff**2, axis=1)))
    return rmsd

def sequence_similarity(seq1, seq2):
    """
    Compute sequence similarity (identity fraction).

    Args:
        seq1: First sequence
        seq2: Second sequence

    Returns:
        Similarity score (0-1)
    """
    if len(seq1) != len(seq2):
        # Use alignment for different lengths
        alignments = pairwise2.align.globalxx(seq1, seq2)
        best = max(alignments, key=lambda a: a[2])
        matches = sum(1 for a, b in zip(best[0], best[1]) if a == b)
        length = max(len(seq1), len(seq2))
    else:
        matches = sum(1 for a, b in zip(seq1, seq2) if a == b)
        length = len(seq1)

    return matches / length if length > 0 else 0

def filter_by_similarity(sequences, reference_seq, min_sim=0.4, max_sim=0.6):
    """
    Filter sequences by similarity to reference.

    Args:
        sequences: List of sequences
        reference_seq: Reference sequence
        min_sim: Minimum similarity
        max_sim: Maximum similarity

    Returns:
        List of filtered sequences
    """
    filtered = []
    for seq in sequences:
        sim = sequence_similarity(seq, reference_seq)
        if min_sim <= sim <= max_sim:
            filtered.append(seq)
    return filtered

def evaluate_designs(sequences_file, alphafold_results_file, reference_seq=None,
                     plddt_threshold=85.0, rmsd_threshold=1.0,
                     min_similarity=0.4, max_similarity=0.6):
    """
    Evaluate and filter design sequences.

    Args:
        sequences_file: JSON file with generated sequences
        alphafold_results_file: JSON file with AlphaFold2 predictions
        reference_seq: Original/reference sequence
        plddt_threshold: Minimum pLDDT
        rmsd_threshold: Maximum RMSD (if coordinates available)
        min_similarity: Minimum sequence similarity
        max_similarity: Maximum sequence similarity

    Returns:
        Dict with evaluation results
    """
    # Load data
    with open(sequences_file) as f:
        seq_data = json.load(f)
    sequences = seq_data['sequences']

    with open(alphafold_results_file) as f:
        af_results = json.load(f)

    # Combine sequences with AF2 results
    results = []
    for seq, af_result in zip(sequences, af_results):
        results.append({
            'sequence': seq,
            'pLDDT': af_result.get('pLDDT', 0)
        })

    # Filter by pLDDT
    filtered = filter_by_plddt(results, plddt_threshold)
    print(f"After pLDDT filter (> {plddt_threshold}): {len(filtered)} designs")

    # Filter by sequence similarity
    if reference_seq:
        filtered = [r for r in filtered
                   if min_similarity <= sequence_similarity(r['sequence'], reference_seq) <= max_similarity]
        print(f"After similarity filter ({min_similarity}-{max_similarity}): {len(filtered)} designs")

    return {
        'total_sequences': len(sequences),
        'passed_designs': len(filtered),
        'passed_designs_detail': filtered
    }

def main():
    parser = argparse.ArgumentParser(description='Evaluate ProteinMPNN designs')
    parser.add_argument('--sequences', required=True, help='Sequences JSON file')
    parser.add_argument('--alphafold', required=True, help='AlphaFold results JSON file')
    parser.add_argument('--reference', help='Reference sequence')
    parser.add_argument('--plddt_threshold', type=float, default=85.0)
    parser.add_argument('--rmsd_threshold', type=float, default=1.0)
    parser.add_argument('--output', default='data/output/evaluation_results.json')
    args = parser.parse_args()

    results = evaluate_designs(
        args.sequences,
        args.alphafold,
        args.reference,
        args.plddt_threshold,
        args.rmsd_threshold
    )

    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2)

    print(f"\nEvaluation complete. Results saved to {args.output}")
    print(f"Passed designs: {results['passed_designs']}/{results['total_sequences']}")

if __name__ == '__main__':
    main()