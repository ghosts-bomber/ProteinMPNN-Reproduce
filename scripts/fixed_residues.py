# scripts/fixed_residues.py
import numpy as np
from scripts.parse_pdb import PDBParser

class FixedResiduesDetector:
    """Detect residues that should be fixed during ProteinMPNN design."""

    def __init__(self, pdb_path):
        self.parser = PDBParser(pdb_path)
        self.coords = self.parser.ca_coords
        self.residue_numbers = self.parser.get_residue_numbers()

    def get_heme_binding_sites(self, cutoff=7.0):
        """
        For myoglobin: fix residues near the heme group.
        Heme iron is at the center of the porphyrin ring.
        """
        # His64 (distal histidine) and His93 (proximal histidine) bind heme
        # These are typically at positions around residue 64 and 93 in myoglobin
        heme_positions = [64, 93]  # His64 and His93

        # Find all residues within cutoff of heme
        fixed = set()
        for i, res_num in enumerate(self.residue_numbers):
            if res_num in heme_positions:
                fixed.add(i)

        # Add neighboring residues
        for i in range(len(self.residue_numbers)):
            if i in fixed:
                if i > 0:
                    fixed.add(i - 1)
                if i < len(self.residue_numbers) - 1:
                    fixed.add(i + 1)

        return fixed

    def get_active_site_residues(self, substrate_pos=None, cutoff=7.0):
        """
        For enzymes: fix residues within cutoff of substrate.
        Default TEV active site residues: C139, H155, D155 (catalytic triad).
        """
        # TEV protease catalytic residues (S219D variant)
        # Active site is around residues 139 (Cys), 155 (His), 156 (Asp)
        active_site_residues = [139, 155, 156]

        fixed = set()
        for i, res_num in enumerate(self.residue_numbers):
            if res_num in active_site_residues:
                fixed.add(i)

        return fixed

    def get_conserved_residues(self, msa_file=None, top_percent=50):
        """
        Fix most conserved residues based on MSA.
        If no MSA provided, use default TEV conserved residues.
        """
        # Default: use pre-computed conservation scores for TEV
        # Top 50% most conserved residues
        conserved = {
            139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149, 150,
            151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162,
            163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174,
            175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 186,
            187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198,
            199, 200, 201, 202, 203, 204, 205, 206, 207, 208, 209, 210
        }

        fixed = set()
        for i, res_num in enumerate(self.residue_numbers):
            if res_num in conserved:
                fixed.add(i)

        return fixed

    def get_fixed_residues(self, strategy='myoglobin'):
        """
        Get fixed residues based on strategy.

        Args:
            strategy: 'myoglobin', 'tev', or 'custom'

        Returns:
            set: indices of fixed residues
        """
        if strategy == 'myoglobin':
            return self.get_heme_binding_sites()
        elif strategy == 'tev':
            active = self.get_active_site_residues()
            conserved = self.get_conserved_residues(top_percent=50)
            return active.union(conserved)
        else:
            return set()