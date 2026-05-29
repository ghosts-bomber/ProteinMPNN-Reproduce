# ProteinMPNN 复现项目

复现论文 **"Improving Protein Expression, Stability, and Function with ProteinMPNN"** (J. Am. Chem. Soc. 2024)

---

## 论文概述

本论文展示了如何使用 ProteinMPNN（基于图神经网络的蛋白质序列设计方法）来改善天然蛋白质的：
- **表达量** - 在异源系统中的可溶表达
- **热稳定性** - 熔解温度提高
- **功能活性** - 催化效率提升

### 核心方法

```
蛋白质结构 (PDB)
     ↓
1. 固定功能相关残基（活性位点、保守残基）
     ↓
2. ProteinMPNN 生成序列
     ↓
3. AlphaFold2 预测结构验证
     ↓
4. 按 pLDDT > 85 和 RMSD < 1.0 Å 过滤
     ↓
实验验证
```

---

## 环境准备

### 1. 激活 conda 环境

```bash
conda activate proteinmpnn
```

### 2. 验证环境

```bash
python -c "import torch; import biopandas; import torch_geometric; print('环境就绪')"
```

### 3. 下载 PDB 文件

```bash
# Human Myoglobin (论文测试蛋白 1)
curl -o data/input/3RGK.pdb https://files.rcsb.org/download/3RGK.pdb

# TEV Protease (论文测试蛋白 2)
curl -o data/input/1LVM.pdb https://files.rcsb.org/download/1LVM.pdb
```

---

## 运行方式

### 方式 A：命令行运行（推荐）

#### 完整流程（使用模拟 AlphaFold 结果）

```bash
python scripts/run_pipeline.py \
    --pdb data/input/3RGK.pdb \
    --num_seqs 10 \
    --strategy myoglobin \
    --use_placeholder
```

#### 参数说明

| 参数 | 说明 | 示例 |
|------|------|------|
| `--pdb` | 输入 PDB 文件路径 | `data/input/3RGK.pdb` |
| `--num_seqs` | 生成序列数量 | `10` |
| `--strategy` | 固定残基策略 | `myoglobin` 或 `tev` |
| `--use_placeholder` | 使用模拟结果（无 GPU 时）| - |
| `--output_dir` | 输出目录 | `data/output` |

#### 可用策略

- `myoglobin`：固定 heme 结合位点附近残基
- `tev`：固定活性位点 + 50% 最保守残基

#### 查看结果

```bash
cat data/output/final_designs.json
```

### 方式 B：Jupyter Notebook

```bash
jupyter notebook notebooks/proteinmpnn_workflow.ipynb
```

按顺序运行每个单元格即可。

---

## 各模块详解

### 1. PDB 解析 (`scripts/parse_pdb.py`)

读取 PDB 文件，提取：
- 氨基酸序列
- Cα 原子坐标
- 图结构（邻居关系）

```python
from scripts.parse_pdb import PDBParser

parser = PDBParser("data/input/3RGK.pdb")
print(f"序列: {parser.sequence}")
print(f"残基数: {parser.num_residues}")
print(f"Cα坐标: {parser.ca_coords.shape}")
```

### 2. 固定残基 (`scripts/fixed_residues.py`)

根据蛋白质类型确定必须保留的残基：

| 策略 | 固定内容 |
|------|----------|
| `myoglobin` | heme 结合位点 His64, His93 及邻近残基 |
| `tev` | 活性位点 (C139, H155, D156) + 50% 保守残基 |

```python
from scripts.fixed_residues import FixedResiduesDetector

detector = FixedResiduesDetector("data/input/3RGK.pdb")
fixed = detector.get_fixed_residues(strategy='myoglobin')
print(f"固定 {len(fixed)} 个残基")
```

### 3. 序列生成 (`scripts/run_proteinmpnn.py`)

使用 ProteinMPNN 生成候选序列：

```python
from scripts.run_proteinmpnn import ProteinMPNNRunner

runner = ProteinMPNNRunner(
    pdb_path="data/input/3RGK.pdb",
    fixed_residues=fixed,
    num_seqs=10
)
sequences = runner.run("data/output/sequences.json")
```

**注意**：无 GPU 时自动生成模拟序列用于测试。

### 4. AlphaFold2 结构预测

AlphaFold2 需要 GPU，本项目提供两种方式：

#### 方式 1：Google Colab（推荐，无需 GPU）

1. 打开 `notebooks/alphafold_colab.ipynb`
2. 上传 `data/output/sequences.json`
3. 运行获取 `alphafold_results.json`
4. 下载结果到本地

#### 方式 2：模拟数据（用于测试）

```bash
python scripts/call_alphafold.py \
    --sequences data/output/sequences.json \
    --mode placeholder
```

### 5. 评估过滤 (`scripts/evaluate.py`)

按以下指标过滤设计序列：

| 指标 | 阈值 | 说明 |
|------|------|------|
| pLDDT | > 85 | AlphaFold2 置信度 |
| 序列相似度 | 40-60% | 与天然序列相似 |

```python
from scripts.evaluate import evaluate_designs

results = evaluate_designs(
    sequences_file="data/output/sequences.json",
    alphafold_results_file="data/output/alphafold_results.json",
    reference_seq=parser.sequence,
    plddt_threshold=85.0
)
```

---

## 测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行单个测试文件
pytest tests/test_parse_pdb.py -v

# 运行单个测试
pytest tests/test_parse_pdb.py::test_parser_loads_3RGK -v
```

---

## 项目结构

```
.
├── scripts/
│   ├── parse_pdb.py          # PDB 解析，构建图结构
│   ├── fixed_residues.py     # 固定残基检测
│   ├── run_proteinmpnn.py    # ProteinMPNN 序列生成
│   ├── call_alphafold.py     # AlphaFold2 调用/模拟
│   ├── evaluate.py           # 评估过滤
│   └── run_pipeline.py       # 端到端流程编排
├── notebooks/
│   ├── proteinmpnn_workflow.ipynb  # 完整操作手册
│   └── alphafold_colab.ipynb       # Colab AlphaFold2
├── data/
│   ├── input/                # 输入 PDB 文件
│   └── output/               # 生成序列和结果
├── tests/                    # 单元测试
├── docs/                     # 设计文档
├── requirements.txt
├── setup.sh
├── README.md
├── CLAUDE.md
└── setup.sh
```

---

## 预期结果

### 论文结果参考

| 蛋白质 | 测试设计数 | 通过验证数 | 主要提升 |
|--------|-----------|-----------|----------|
| Myoglobin | 60 | 8 (13%) | 熔解温度提高至 95°C |
| TEV Protease | 144 | 134 (93%) | 催化效率提升 26 倍 |

### 本项目（使用模拟数据）

由于使用模拟 AlphaFold 结果，过滤结果可能与论文不同。真实使用需要：
1. 安装 ProteinMPNN 预训练权重
2. 使用 Google Colab 运行 AlphaFold2

---

## 故障排除

| 问题 | 解决方案 |
|------|----------|
| `ModuleNotFoundError` | `conda activate proteinmpnn` 后重试 |
| `Permission denied` | 检查文件权限或使用 `chmod` |
| AlphaFold2 无法运行 | 使用 `--use_placeholder` 或 Colab |
| PDB 下载失败 | 检查网络连接或手动下载 |

---

## 参考资源

- [ProteinMPNN 论文](https://science.sciencemag.org/content/378/49)
- [ProteinMPNN GitHub](https://github.com/dauparas/ProteinMPNN)
- [AlphaFold2 论文](https://www.nature.com/articles/s41586-021-03819-2)
- [ColabFold](https://github.com/sokrypton/ColabFold)

---

## 资源需求

| 组件 | 需求 |
|------|------|
| ProteinMPNN | CPU 可运行 |
| AlphaFold2 | 需要 GPU（使用 Colab 可跳过）|
| 内存 | 建议 8GB+ |