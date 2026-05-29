#!/bin/bash
set -e

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo "Cloning ProteinMPNN..."
git clone https://github.com/dauparas/ProteinMPNN
cd ProteinMPNN && pip install -e . && cd ..

echo "Cloning ColabFold..."
git clone https://github.com/sokrypton/ColabFold

echo "Downloading sample PDB files..."
mkdir -p data/input
# 3RGK - Human Myoglobin
# 1LVM - TEV Protease
echo "Setup complete!"
