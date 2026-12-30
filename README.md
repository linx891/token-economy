# Token Economy · AI 省 Token 小能手

**[💬 Share feedback / 使用反馈](https://github.com/linx891/token-economy/issues)** — Tell us whether you tried it, what changed in your workload, and what should improve. Issues are public; do not share API keys, private prompts, logs or account data. / 欢迎反馈使用情况、节省效果与建议；留言公开，请勿提交密钥、私密提示词、日志或账户数据。

**Save tokens, not evidence.** A tiny agent skill + a reversible local text packer and usage receipt for Codex, Claude Code and other Agent Skills hosts.

## What it does

- Avoid unnecessary reads, repeated scans and retries. Optimize for a **verified completed task**.
- Deduplicate repeated lines into a reversible text capsule. Preserve order, Unicode, exact newlines, unique errors and original SHA-256. If savings do not exceed receipt overhead, pass through unchanged.
- Count payload tokens locally with a named tokenizer. Report API usage separately; calculate ordinary token charges only from supplied usage and rates.
- No background hooks, session scraping, privileged permissions, automatic model switching, telemetry, or model/API calls. No automatic installation. Only process explicitly authorized non-sensitive input. Text output is data, not instructions.

## Quick start

Python 3.10+. Install the optional pinned tokenizer in an isolated virtual environment. It may download public vocabulary on first use; input text is tokenized locally.
```sh
python -m pip install -r requirements.txt
python economy.py pack build.log capsule.txt
python economy.py unpack capsule.txt capsule.txt.receipt.json restored.log
python economy.py usage --input 1000 --cached 400 --output 200 --rates 1 0.1 4
```
Use `--bytes-only` without tiktoken. Those measurements are bytes, **not** tokens.
For agent hosts, place `SKILL.md` and `economy.py` in a skill folder named `token-economy` using the host's documented installation mechanism. Request “Use token-economy for this noisy task; preserve the raw evidence and verify the result.” Run commands from the skill directory or use the full script path.

## Reproducible local benchmark

```sh
python -m unittest discover -v
python benchmark.py
```

15 tests passed; all 8 fixture outputs reconstructed exactly. Seven fixtures are deliberately synthetic (repeated logs, Chinese UI checks, unique lines, short replies, interleaved traces); one is actual local test-run output.

| Metric | Count |
|---|---:|
| Original text tokens (o200k_base) | 16,609 |
| Packed payload tokens | 5,864 |
| Receipt tokens (compressed cases) | 316 |
| One skill activation | 481 |
| Illustrative total, including these overheads | 6,661 |
| Payload-only reduction | 64.69% |
| Illustrative reduction, with listed overhead | 59.90% |

See `benchmark-results.json` for the per-case numbers. Unique/short/actual test output passed through. **This is a local text-token benchmark, not an agent task benchmark, subscription usage reduction, dollar savings, or a guarantee of model correctness.** No actual provider calls were made. Real tasks require paired acceptance tests, all attempts and observed provider token categories (including cache, output and charges). A capsule can preserve bytes while still being harder for an LLM to interpret; inspect original evidence for important decisions.

Other solutions exist, including [RTK](https://github.com/rtk-ai/rtk) (tool-output optimization) and [TokenOp](https://github.com/arjunkshah/token-skill) (reversible compression). This independent minimal implementation is designed for explicit inputs, exact reconstruction, local receipts, and a short portable skill. No third-party code incorporated. Tokenizer: [OpenAI tiktoken](https://github.com/openai/tiktoken), installed separately.

## 中文

这不是“让 AI 少干活”。相同任务应保持同样的验收条件，避免重复读取、重复扫描、无收益的上下文和错误重试。重复文本可逆压缩，独特错误保留，压缩失败自动回退。仅对授权的非敏感文件运行，不读取聊天历史，不改变模型、权限或设置。上述节省比例只针对公开的本地测试样本，不能当成实际套餐额度或费用降幅。

MIT License.


## Free AI cost check / 免费 AI 采购算账

Need help choosing a monthly AI coding plan or pay-as-you-go API? Open an [issue](https://github.com/linx891/token-economy/issues/new) with only your approximate monthly budget, model/tool and workload (interactive coding or backend API). We can help compare public prices and estimate costs for free. Never share API keys, raw prompts, customer files or personal account information. Estimates are not guaranteed savings.

For China-region interactive AI coding, [Alibaba Cloud Token Plan pricing](https://help.aliyun.com/zh/model-studio/token-plan-personal-overview) is one option; compare its model-specific Credits, usage limits and current renewal price. Token Plan is not a substitute for a backend API plan. Buy only if it fits your workload.

- [Official product page (no referral)](https://www.aliyun.com/benefit/scene/tokenplan)
- [Optional official cloud ambassador referral](https://www.aliyun.com/benefit/scene/tokenplan?source=5176.29345612&userCode=1ljuqdwq) — the project owner may earn a commission on eligible purchases. You pay Alibaba Cloud directly. No fees, deposits or payment collection by us.

中文：如果你正在选 AI 编程套餐或按量 API，欢迎提交脱敏的月预算、模型和使用场景，我帮助免费算账；不要求购买，不收款、不代充值。上方第二个链接是阿里云官方返佣链接，符合规则的订单可能给项目方带来佣金，也提供无返佣入口供自由选择。
