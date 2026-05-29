# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

复现论文 "Improving Protein Expression, Stability, and Function with ProteinMPNN" 的蛋白质序列设计流程。

## 常用命令

```bash
# 运行完整流程（使用模拟 AlphaFold 结果）
python scripts/run_pipeline.py --pdb data/input/3RGK.pdb --num_seqs 10 --use_placeholder

# 运行测试
pytest tests/ -v

# 运行单个测试
pytest tests/test_parse_pdb.py -v

# 运行 Jupyter notebook
jupyter notebook notebooks/proteinmpnn_workflow.ipynb
```

## 系统架构

```
输入 PDB → PDBParser → Graph → ProteinMPNN → 序列 → AlphaFold2 → pLDDT 过滤 → 结果
                    ↓
              FixedResiduesDetector → 固定残基索引
```

### 核心模块

| 模块 | 职责 |
|------|------|
| `scripts/parse_pdb.py` | 读取 PDB 文件，构建图结构 |
| `scripts/fixed_residues.py` | 检测固定残基（myoglobin/tev 策略）|
| `scripts/run_proteinmpnn.py` | 调用 ProteinMPNN 生成序列 |
| `scripts/call_alphafold.py` | AlphaFold2 调用/模拟 |
| `scripts/evaluate.py` | pLDDT、RMSD、序列相似度评估 |
| `scripts/run_pipeline.py` | 端到端编排 |

### 数据流

1. **PDB 解析** - `PDBParser` 读取结构，提取 Cα 坐标和序列
2. **固定残基** - `FixedResiduesDetector` 根据策略返回需固定的残基索引
3. **序列生成** - `ProteinMPNNRunner` 生成候选序列（无 GPU 时生成模拟序列）
4. **结构预测** - AlphaFold2 预测结构（本地需 GPU，或使用 Colab）
5. **评估过滤** - 按 pLDDT > 85 和序列相似度 40-60% 过滤

## Python 环境

- 使用 conda 管理 Python 环境（禁止 venv/virtualenv）
- pip 镜像源：清华 https://pypi.tuna.tsinghua.edu.cn/simple

## 资源需求

- **CPU**: ProteinMPNN 推理可运行
- **GPU**: AlphaFold2 需要（通过 Google Colab 云端使用，无需本地 GPU）

## 测试 PDB 文件

```bash
# Human Myoglobin (3RGK)
curl -o data/input/3RGK.pdb https://files.rcsb.org/download/3RGK.pdb

# TEV Protease (1LVM)
curl -o data/input/1LVM.pdb https://files.rcsb.org/download/1LVM.pdb
```