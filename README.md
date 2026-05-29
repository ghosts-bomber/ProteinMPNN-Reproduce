# ProteinMPNN Reproduction Project

复现论文 "Improving Protein Expression, Stability, and Function with ProteinMPNN"

## 环境安装

```bash
pip install -r requirements.txt
git clone https://github.com/dauparas/ProteinMPNN
cd ProteinMPNN && pip install -e .
```

## 使用方法

1. 准备 PDB 文件到 `data/input/`
2. 运行序列生成：`python scripts/run_proteinmpnn.py --pdb data/input/3RGK.pdb`
3. 使用 Colab 验证结构
4. 运行评估：`python scripts/evaluate.py`

## 目录结构

- `scripts/` - 核心脚本
- `notebooks/` - AlphaFold2 Colab 笔记本
- `data/input/` - 输入 PDB
- `data/output/` - 生成的序列和结果
