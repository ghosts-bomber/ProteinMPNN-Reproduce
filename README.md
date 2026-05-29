# ProteinMPNN Reproduction Project

复现论文 "Improving Protein Expression, Stability, and Function with ProteinMPNN"

## 项目概述

本项目实现了一个完整的蛋白质序列设计流程：
1. 输入蛋白质结构 (PDB)
2. 使用 ProteinMPNN 生成优化序列
3. 使用 AlphaFold2 预测结构验证
4. 计算评估指标（pLDDT、RMSD）并过滤

## 目录结构

```
.
├── scripts/
│   ├── parse_pdb.py          # PDB 解析
│   ├── fixed_residues.py     # 固定残基定义
│   ├── run_proteinmpnn.py    # ProteinMPNN 推理
│   ├── call_alphafold.py     # AlphaFold2 调用
│   ├── evaluate.py           # 评估过滤
│   └── run_pipeline.py       # 端到端流程
├── notebooks/
│   └── alphafold_colab.ipynb # AlphaFold2 Colab 笔记本
├── data/
│   ├── input/                # 输入 PDB
│   └── output/                # 输出结果
├── tests/                    # 测试
└── docs/                     # 设计文档
```

## 快速开始

### 1. 环境安装

```bash
bash setup.sh
```

### 2. 运行完整流程

```bash
# 下载 PDB 文件
curl -o data/input/3RGK.pdb "https://files.rcsb.org/download/3RGK.pdb"

# 运行 pipeline
python scripts/run_pipeline.py --pdb data/input/3RGK.pdb --num_seqs 10 --use_placeholder
```

### 3. 使用 AlphaFold2 验证

1. 打开 `notebooks/alphafold_colab.ipynb`
2. 在 Google Colab 中运行
3. 将结果复制到 `data/output/alphafold_results.json`

### 4. 查看结果

```bash
cat data/output/final_designs.json
```

## 测试

```bash
pytest tests/ -v
```

## 资源需求

- CPU: 运行 ProteinMPNN 推理（轻量）
- GPU: 运行 AlphaFold2（通过 Colab 云端使用）