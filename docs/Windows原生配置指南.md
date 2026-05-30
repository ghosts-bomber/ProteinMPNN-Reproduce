# Windows 原生配置指南 (PyMOL 已安装)

**目标：** 在 Windows 原生环境复现论文，PyMOL 用于可视化

---

## 一、环境架构

```
Windows 主机
├── Anaconda (Miniconda)
│     └── conda 环境: proteinmpnn (Python 3.11)
├── ProteinMPNN (CPU 推理)
├── PyMOL (已安装) → 可视化
└── RTX 5070 Ti (16GB) → AlphaFold2 (云端替代)
        ↓
    LATCH Bio / Google Colab (云端预测)
```

---

## 二、安装步骤

### 2.1 Miniconda 安装

1. 下载：[Miniconda Windows 64-bit](https://docs.conda.io/en/latest/miniconda.html)
2. 安装到默认位置：`C:\Users\<YourName>\miniconda3`
3. 打开 **Anaconda Prompt (Miniconda3)** 终端

### 2.2 Conda 环境创建

```bash
# 在 Miniconda 终端中执行
conda create -n proteinmpnn python=3.11 -y
conda activate proteinmpnn
```

### 2.3 依赖安装

```bash
# 激活环境后执行 (使用清华镜像加速)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121 -i https://pypi.tuna.tsinghua.edu.cn/simple

pip install biopandas==0.5.1 biopython==1.87 pandas numpy scipy pyyaml -i https://pypi.tuna.tsinghua.edu.cn/simple

pip install torch-geometric torch-scatter torch-sparse torch-cluster torch-spline-conv -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2.4 ProteinMPNN 下载

```bash
# 在 Miniconda 终端中执行
cd C:\Users\<YourName>\Documents

git clone https://github.com/dauparas/ProteinMPNN.git
cd ProteinMPNN

# 创建模型目录并下载权重
mkdir protein_mpnn_models
# 访问: https://github.com/dauparas/ProteinMPNN/releases
# 下载 vanilla_model_weights.pt 到该目录
```

### 2.5 本项目克隆

```bash
cd C:\Users\<YourName>\Documents
git clone https://github.com/YOUR_USERNAME/ProteinMPNN-Reproduce.git
cd ProteinMPNN-Reproduce
```

### 2.6 测试数据下载

```bash
# 在 Miniconda 终端中执行
mkdir data\input data\output

# 下载 Human Myoglobin
curl -o data\input\3RGK.pdb https://files.rcsb.org/download/3RGK.pdb

# 下载 TEV Protease
curl -o data\input\1LVM.pdb https://files.rcsb.org/download/1LVM.pdb
```

---

## 三、快速验证

### 3.1 环境测试

```bash
# 在 Miniconda 终端中执行
conda activate proteinmpnn

python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import biopandas; print(f'Biopandas: {biopandas.__version__}')"
python -c "import torch_geometric; print(f'TorchGeo: {torch_geometric.__version__}')"
```

### 3.2 运行测试

```bash
# 进入项目目录
cd C:\Users\<YourName>\Documents\ProteinMPNN-Reproduce

# 运行测试
pytest tests/ -v
```

### 3.3 运行完整流程

```bash
# 生成序列 (CPU 运行，约 10-15 分钟)
python scripts/run_proteinmpnn.py --pdb data/input/3RGK.pdb --num_seqs 60 --output data/output/sequences.json

# 查看生成结果
type data\output\sequences.json
```

---

## 四、PyMOL 可视化

### 4.1 启动 PyMOL

直接在 Windows 桌面/开始菜单启动已安装的 PyMOL

### 4.2 加载结构

```python
# 在 PyMOL 命令行中执行
cd C:\Users\<YourName>\Documents\ProteinMPNN-Reproduce\data\output

# 加载参考结构
load ../input/3RGK.pdb, reference

# 加载 AlphaFold2 预测结果 (如果有)
load alphafold_results_1.pdb, design_1
```

### 4.3 对齐和检查

```python
# 对齐设计和参考
align design_1, reference

# 检查 RMSD
rms rmsd_1, design_1, reference, 10  # 10 Å 范围内的 RMSD
```

---

## 五、云端 AlphaFold2 预测

### 5.1 LATCH Bio (最简单)

1. **生成 FASTA 文件**
   ```bash
   python scripts/convert_for_cloud.py --input data/output/sequences.json --format fasta --output data/output/sequences.fasta
   ```

2. **上传到 LATCH Bio**
   - 访问 https://latch.bio
   - 注册账号
   - 上传 `sequences.fasta`
   - 选择 "AlphaFold2"
   - 输入邮箱接收结果

3. **下载结果**
   - 接收邮件
   - 下载 PDB 文件
   - 放置到 `data/output/` 目录

### 5.2 Google Colab

1. 打开 `notebooks/alphafold_colab.ipynb`
2. 上传到 Google Colab
3. 挂载 Google Drive
4. 上传 `sequences.json`
5. 运行单元格

---

## 六、完整复现命令速查

```bash
# ===== 环境激活 =====
conda activate proteinmpnn
cd C:\Users\<YourName>\Documents\ProteinMPNN-Reproduce

# ===== 1. 生成候选序列 =====
python scripts/run_proteinmpnn.py --pdb data/input/3RGK.pdb --num_seqs 60 --output data/output/sequences.json

# ===== 2. 转换为 FASTA =====
python scripts/convert_for_cloud.py --input data/output/sequences.json --format fasta --output data/output/sequences.fasta

# ===== 3. 云端 AlphaFold2 预测 =====
# 手动: 访问 https://latch.bio 上传 sequences.fasta

# ===== 4. 本地评估 =====
python scripts/evaluate.py --sequences data/output/sequences.json --alphafold data/output/alphafold_results.json --reference "MVLSED..."

# ===== 5. 查看结果 =====
type data\output\final_designs.json

# ===== 6. PyMOL 可视化检查 =====
# 打开 PyMOL，手动加载 PDB 文件检查
```

---

## 七、常见问题

### Q1: `conda: command not found`
**解决：** 重新安装 Miniconda，或使用 Anaconda Prompt 终端

### Q2: PyTorch GPU 不可用
```bash
# 检查 CUDA
python -c "import torch; print(torch.cuda.is_available())"
```

### Q3: Git 克隆慢
```bash
# 使用国内镜像
git clone https://gitee.com/dauparas/ProteinMPNN.git
```

### Q4: 路径问题 (Windows vs Linux)
```python
# Python 中使用
from pathlib import Path
data_dir = Path("data/input")  # 自动适配 Windows
```

---

## 八、PyMOL 可视化检查流程

### 8.1 加载设计

```python
# PyMOL 命令行
fetch 3RGK, async=0
load design_1.pdb, design_1
```

### 8.2 检查要点

| 检查项 | 方法 | 异常信号 |
|--------|------|----------|
| 整体折叠 | align 后观察 | 明显错位 |
|活性位点| zoom active_site | 残基偏离 > 2Å |
| heme 结合 | show sticks, resn HEM | 位移 |
| Loop 区域 | show cartoon, loop | 过度扭曲 |

### 8.3 批处理检查脚本

```python
# save check_designs.py
import pymol
from pymol import cmd

designs = ['design_1', 'design_2', 'design_3']
for d in designs:
    cmd.load(f'{d}.pdb', d)
    cmd.align(d, '3RGK')
    # 检查 RMSD
    rms = cmd.rms(d, '3RGK', 10)
    if rms > 1.5:
        print(f'WARNING: {d} RMSD = {rms}')
```

---

## 九、环境备份

```bash
# 导出环境
conda activate proteinmpnn
conda env export > proteinmpnn_env.yml

# 其他机器上重建
conda env create -f proteinmpnn_env.yml
```