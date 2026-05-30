# ProteinMPNN 论文复现完整方案

**目标：** 复现论文 "Improving Protein Expression, Stability, and Function with ProteinMPNN"
**硬件：** Windows WSL2 + RTX 5070 Ti (16GB VRAM)
**资源限制：** 实验验证机会少，需要仿真手段提高成功率

---

## 一、环境架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Windows 主机                              │
│  ├── WSL2 (Ubuntu 22.04)                                   │
│  │     ├── conda 环境: proteinmpnn                          │
│  │     ├── ProteinMPNN (CPU 推理)                           │
│  │     └── 本项目代码                                       │
│  └── RTX 5070 Ti (16GB) → CUDA 驱动                         │
│          └── AlphaFold2 (GPU 加速)                          │
└─────────────────────────────────────────────────────────────┘
```

---

## 二、环境配置步骤

### 2.1 WSL2 基础配置

```bash
# 检查 WSL2 状态 (Windows PowerShell)
wsl --status
wsl --list -v

# 如未安装，执行以下命令 (Windows PowerShell)
wsl --install Ubuntu-22.04
```

### 2.2 CUDA 环境配置

```bash
# 在 WSL2 中验证 NVIDIA 驱动
nvidia-smi
# 确认输出显示 RTX 5070 Ti

# 安装 CUDA Toolkit (已包含在 WSL 驱动中，跳过安装)
# 如需完整 CUDA：
# wget https://developer.download.nvidia.com/compute/cuda/repos/wsl-ubuntu/x86_64/cuda-keyring_1.0-1_all.deb
# sudo dpkg -i cuda-keyring_1.0-1_all.deb
# sudo apt-get update
# sudo apt-get install cuda
```

### 2.3 Conda 环境创建

```bash
# 创建 conda 环境
conda create -n proteinmpnn python=3.11 -y
conda activate proteinmpnn

# 安装 PyTorch with CUDA 12.1
pip install torch torchvision torchaudio \
    --index-url https://download.pytorch.org/whl/cu121

# 安装基础依赖
pip install biopandas==0.5.1 biopython==1.87 pandas numpy scipy pyyaml

# 安装 PyTorch Geometric (图神经网络)
pip install torch-geometric
pip install torch-scatter torch-sparse torch-cluster torch-spline-conv \
    -f https://data.pyg.org/whl/torch-2.1.0+cu121.html
```

### 2.4 项目代码部署

```bash
# 克隆本项目到 WSL2
cd ~
git clone https://github.com/YOUR_USERNAME/ProteinMPNN-Reproduce.git
cd ProteinMPNN-Reproduce

# 或手动复制文件夹后：
cd ~/proteinmpnn
conda activate proteinmpnn
pip install -r requirements.txt
```

### 2.5 ProteinMPNN 模型下载

```bash
# 克隆 ProteinMPNN 官方仓库
cd ~/proteinmpnn
git clone https://github.com/dauparas/ProteinMPNN.git

# 下载预训练权重
mkdir -p ProteinMPNN/protein_mpnn_models
cd ProteinMPNN/protein_mpnn_models

# 从 GitHub Releases 下载
wget https://github.com/dauparas/ProteinMPNN/releases/download/v1.0/vanilla_model_weights.pt

# 验证
ls -lh vanilla_model_weights.pt  # 应该 ~27MB
```

### 2.6 AlphaFold2 (ColabFold) 配置

```bash
# 克隆 ColabFold
cd ~
git clone https://github.com/sokrypton/ColabFold.git

# 安装依赖
cd ColabFold
pip install -e .  # 或 pip install colabfold

# 测试运行 (需要 GPU)
python -c "import colabfold; print('ColabFold OK')"
```

### 2.7 测试 PDB 文件下载

```bash
# 创建目录
mkdir -p ~/proteinmpnn/data/input ~/proteinmpnn/data/output

# Human Myoglobin (3RGK)
wget -O ~/proteinmpnn/data/input/3RGK.pdb https://files.rcsb.org/download/3RGK.pdb

# TEV Protease (1LVM)
wget -O ~/proteinmpnn/data/input/1LVM.pdb https://files.rcsb.org/download/1LVM.pdb

# 验证
ls -lh ~/proteinmpnn/data/input/
```

---

## 三、仿真验证流程（提高实验成功率）

### 3.1 过滤流程图

```
┌─────────────────────────────────────────────────────────────────┐
│                   候选序列生成                                    │
│              (ProteinMPNN, 目标 60-144 个)                        │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                   第1层: AlphaFold2 预测                          │
│              批量预测所有序列，检查 pLDDT > 85                     │
│              RTX 5070 Ti 16GB: 约 20-30 序列/批                  │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                   第2层: RMSD 筛选                                │
│              Cα RMSD < 1.0 Å vs 输入结构                          │
│              排除结构偏差过大的设计                               │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                   第3层: 序列相似度                               │
│              与天然序列相似度 40-60%                              │
│              排除过于保守或过于激进的变异                          │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                   第4层: PyMOL 可视化检查                         │
│              人工检查显著结构异常                                │
│              快速排除 1-2 个明显问题设计                          │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                   精选设计 (Top 5-10)                             │
│              进入湿实验验证                                      │
└─────────────────────────────────────────────────────────────────┘
```

### 3.2 批量预测脚本 (AlphaFold2)

```python
# scripts/batch_alphafold.py
#!/usr/bin/env python3
"""
RTX 5070 Ti (16GB) 批量结构预测
分批处理避免显存溢出
"""

import os
import json
import subprocess
from pathlib import Path

def predict_batch(sequences, batch_size=20):
    """
    分批预测序列结构

    Args:
        sequences: 序列列表
        batch_size: 每批数量 (16GB显存建议20-25)
    """
    results = []

    for i in range(0, len(sequences), batch_size):
        batch = sequences[i:i+batch_size]
        print(f"处理批次 {i//batch_size + 1}: 序列 {i+1} - {i+len(batch)}")

        # 保存当前批次
        batch_file = f"/tmp/seq_batch_{i//batch_size}.json"
        with open(batch_file, 'w') as f:
            json.dump({'sequences': batch}, f)

        # 调用 ColabFold
        cmd = [
            'python', '-m', 'colabfold.batch',
            batch_file,
            '--result-dir', '/tmp/af2_results',
            '--model-type', 'alphafold2_multimer_v3',
            '--num-recycle', '3',
            '--use-gpu',
            '--bfd-database', '...',  # 路径配置
            '--jackhmmer-database', '...'
        ]

        subprocess.run(cmd)

        # 收集结果
        # ... 结果解析代码 ...

    return results
```

### 3.3 PyMOL 可视化检查

```python
# scripts/visualize_designs.py
"""
使用 PyMOL API 检查设计结构
"""

from pymol import cmd

def visualize_design(design_pdb, reference_pdb, output_image):
    """
    叠加显示设计结构与参考结构
    人工检查明显异常
    """
    cmd.load(design_pdb, 'design')
    cmd.load(reference_pdb, 'reference')
    cmd.align('design', 'reference')
    cmd.save(output_image)

# 可疑设计标记
suspicious = []
for design in designs:
    if design['rmsd'] > 0.8 or design['plddt'] < 90:
        suspicious.append(design)
        # 生成可疑区域特写
```

---

## 四、实验验证前的最终筛选标准

### 4.1 Myoglobin (3RGK) 设计筛选

| 指标 | 阈值 | 说明 |
|------|------|------|
| pLDDT | > 85 | 单序列预测置信度 |
| Cα RMSD | < 1.0 Å | 与输入结构一致性 |
| 序列相似度 | 41-55% | 与天然序列比对 |
| heme 结合位点 | 保持完整 | PyMOL 检查 |
| Soret 带位置 | 407-413 nm | 预计光谱 |

**Top 4 设计** → 进入表达量测试

### 4.2 TEV Protease (1LVM) 设计筛选

| 指标 | 阈值 | 说明 |
|------|------|------|
| pLDDT | > 87.5 | 略高于论文标准 |
| Cα RMSD | < 1.0 Å | 结构一致性 |
| 序列相似度 | 40-60% | 与亲本比对 |
| 活性位点距离 | < 0.5 Å | 催化三联体位置 |
| 保守残基比例 | > 50% | MSA 比对结果 |

**Top 10-20 设计** → 进入催化活性测试

---

## 五、完整复现清单

### Phase 1: 环境配置 (1-2 小时)

- [ ] WSL2 安装和配置
- [ ] CUDA 驱动验证 (nvidia-smi)
- [ ] conda 环境创建
- [ ] PyTorch + CUDA 安装
- [ ] 依赖包安装
- [ ] ProteinMPNN 克隆和权重下载
- [ ] ColabFold 配置
- [ ] 测试 PDB 下载

### Phase 2: 单元测试 (30 分钟)

- [ ] `conda activate proteinmpnn`
- [ ] `pytest tests/ -v`
- [ ] 单独运行各模块验证

### Phase 3: Myoglobin 复现 (2-3 天)

- [ ] 生成 60 个候选序列
- [ ] AlphaFold2 批量预测 (~2 小时)
- [ ] pLDDT/RMSD 过滤
- [ ] PyMOL 视觉检查
- [ ] 精选 4 个设计
- [ ] **湿实验验证** (表达能力、热稳定性)

### Phase 4: TEV Protease 复现 (2-3 天)

- [ ] 生成 144 个候选序列
- [ ] AlphaFold2 批量预测 (~3 小时)
- [ ] pLDDT/RMSD 过滤
- [ ] PyMOL 视觉检查
- [ ] 精选 10-20 个设计
- [ ] **湿实验验证** (催化活性)

### Phase 5: 结果分析 (1-2 天)

- [ ] 对比论文数据
- [ ] 统计分析
- [ ] 绘制图表

---

## 六、关键技术参数

### 6.1 GPU 显存估算

| 模型 | 显存占用 | 16GB 可批处理量 |
|------|----------|----------------|
| AlphaFold2 (单序列) | ~4GB | 3-4 个 |
| AlphaFold2 (batch) | ~10GB | 20-25 个 |
| ColabFold (推荐) | ~8GB | 20 个 |

### 6.2 运行时间估算

| 步骤 | 时间 |
|------|------|
| ProteinMPNN 推理 (60 序列) | ~10-15 分钟 |
| AlphaFold2 预测 (60 序列) | ~2 小时 |
| RMSD 计算 | ~1 分钟 |
| 湿实验准备 | 1-2 天 |
| **总计** | ~4 小时 + 实验时间 |

---

## 七、常见问题处理

### Q1: AlphaFold2 显存不足
```bash
# 减小 batch_size，或使用
python -m colabfold.batch ... --batch 15
```

### Q2: ProteinMPNN 推理过慢
```bash
# 使用多线程加速
export OMP_NUM_THREADS=8
python scripts/run_proteinmpnn.py ...
```

### Q3: WSL2 和 Windows 文件互访
```bash
# 在 WSL2 中访问 Windows 文件
cd /mnt/c/Users/YourName/...

# 在 Windows 中访问 WSL 文件
# 使用 \\wsl$\Ubuntu-22.04\...
```

---

## 八、复现成功标准

| 指标 | 论文结果 | 复现目标 |
|------|----------|----------|
| Myoglobin 通过率 | 8/60 (13%) | 接近 |
| TEV 通过率 | 134/144 (93%) | 接近 |
| 热稳定性提升 | +15°C (dnMb19) | 验证 |
| 催化效率提升 | 26x (hyperTEV60) | 验证 |
| 表达量提升 | 4.1x (dnMb13) | 验证 |

---

## 九、参考资源

- [ProteinMPNN GitHub](https://github.com/dauparas/ProteinMPNN)
- [ColabFold GitHub](https://github.com/sokrypton/ColabFold)
- [AlphaFold2 论文](https://www.nature.com/articles/s41586-021-03819-2)
- [PyMOL 文档](https://pymol.org/2/support/)
- [Biopython 文档](https://biopython.org/wiki/Documentation)