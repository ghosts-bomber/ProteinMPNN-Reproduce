# scripts/parse_pdb.py
import numpy as np
from biopandas.pdb import PandasPdb
import torch
from torch_geometric.data import Data

class PDBParser:
    """Parse PDB files and extract structure information."""

    def __init__(self, pdb_path):
        self.pdb_path = pdb_path
        self.parser = PandasPdb()
        self.parser.read_pdb(pdb_path)
        self.df = self.parser.df['ATOM']
        self.sequence = self._extract_sequence()
        self.ca_coords = self.get_ca_coordinates()

    def _extract_sequence(self):
        """Extract amino acid sequence from PDB."""
        df = self.df
        residues = df.groupby('residue_number').first()
        seq = ''.join([self._three_to_one(r['residue_name']) for _, r in residues.iterrows()])
        return seq

    @staticmethod
    def _three_to_one(three):
        """Convert 3-letter code to 1-letter code."""
        mapping = {
            'ALA': 'A', 'CYS': 'C', 'ASP': 'D', 'GLU': 'E', 'PHE': 'F',
            'GLY': 'G', 'HIS': 'H', 'ILE': 'I', 'LYS': 'K', 'LEU': 'L',
            'MET': 'M', 'ASN': 'N', 'PRO': 'P', 'GLN': 'Q', 'ARG': 'R',
            'SER': 'S', 'THR': 'T', 'VAL': 'V', 'TRP': 'W', 'TYR': 'Y'
        }
        return mapping.get(three, 'X')

    def get_ca_coordinates(self):
        """Get Cα coordinates for all residues."""
        ca_df = self.df[self.df['atom_name'] == 'CA']
        coords = ca_df[['x_coord', 'y_coord', 'z_coord']].values
        return coords

    def get_residue_numbers(self):
        """Get list of residue numbers."""
        return self.df['residue_number'].unique().tolist()

    def build_graph(self, cutoff=8.0):
        """Build graph representation of protein structure."""
        coords = self.ca_coords
        n = len(coords)

        # Compute distances
        dists = np.linalg.norm(coords[:, None] - coords[None, :], axis=2)

        # Create edges based on cutoff
        edge_index = []
        for i in range(n):
            for j in range(i + 1, n):
                if dists[i, j] < cutoff:
                    edge_index.append([i, j])
                    edge_index.append([j, i])

        edge_index = torch.tensor(edge_index, dtype=torch.long).t().contiguous()

        # Node features: sequence position embedding (simplified)
        x = torch.eye(n)  # One-hot encoding of position

        graph = Data(x=x, edge_index=edge_index, pos=torch.from_numpy(coords))
        return graph

    @property
    def num_residues(self):
        return len(self.sequence)