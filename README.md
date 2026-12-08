# colab-qwen4-infernix

在 Google Colab **G4**（预期 RTX PRO 6000 Blackwell 96GB）上部署中英双语无审查 **Qwen4-35B-A3B** 推理服务，并提供 OpenAI 兼容 API 的工作仓库。

## 目标与参考源（已核验可访问）

- **推理引擎（首选）**：[Wallawalla47/Infernix](https://github.com/Wallawalla47/Infernix)
- **主权重（Infernix 版，含 DFlash2 与视觉）**：[yanauto/Qwen4-35B-A3B-Heretic-NVFP4-Dense8-Infernix](https://huggingface.co/yanauto/Qwen4-35B-A3B-Heretic-NVFP4-Dense8-Infernix)
- **备选方案（SGLang）**：[dealignai/Qwen4-35B-A3B-UNCENSORED-NVFP4](https://huggingface.co/dealignai/Qwen4-35B-A3B-UNCENSORED-NVFP4)
- **Colab 官方 CLI**：[googlecolab/google-colab-cli](https://github.com/googlecolab/google-colab-cli)

## 执行阶段

1. **阶段 1：G4 实例验卡**
   - 运行 `scripts/check_env.sh` 核实实际 GPU 型号、显存、CUDA 版本、编译器与磁盘空间。
2. **阶段 2：部署 Infernix（备选 SGLang）**
   - 核实 `infernix-serve --help` 的 DFlash2、INT8 KV Cache、Prefix Cache、Vision 参数；尽量不做 CPU offload；默认监听 `127.0.0.1:18080`。
3. **阶段 3：功能与速度验收**
   - 运行 `scripts/benchmark_openai.py` 验证 `/v1/chat/completions` 与图片理解，分别记录 JSON、Python、中文深度思考（`thinking=high`）三组的真实 TTFT 与 `token/s`。
4. **阶段 4：按需公网暴露**
   - 验收通过后，再按确认的公网 VPS 与域名配置 `GPU -> FRP 加密隧道 -> VPS -> Caddy HTTPS`，开启 Bearer 鉴权并屏蔽公网 metrics。

> 安全约定：本仓库不保存任何 API Key、Token 或隧道密钥；所有密钥均通过运行时环境变量或密钥库注入。
