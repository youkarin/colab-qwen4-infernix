#!/usr/bin/env bash
set -euo pipefail

echo "=== Host & OS ==="
hostname
uname -a
head -n 4 /etc/os-release

echo "=== GPU & CUDA ==="
nvidia-smi || echo "nvidia-smi not found"
nvcc --version 2>/dev/null || echo "nvcc not found"

echo "=== CPU / RAM / Disk ==="
nproc
free -h
df -h /

echo "=== Build Toolchain ==="
for bin in gcc g++ cmake ninja git python3 pip3 uv; do
  if command -v "$bin" >/dev/null 2>&1; then
    echo "$bin: $(command -v "$bin") ($("$bin" --version 2>&1 | head -n 1))"
  else
    echo "$bin: NOT FOUND"
  fi
done
