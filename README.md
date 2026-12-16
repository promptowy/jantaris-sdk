# jantaris-sdk

Official zero-dependency Python SDK for **[Jantaris](https://jantaris.com)** - one pay-as-you-go API for AI video (**Kling 4.5 Preview**, **Wan 4**, **Seedance 2.5**, **Veo 3.1**), images (**Nano Banana 3**, **GPT Image 2.6**), music and LLMs (**GPT-6.3 Astra**, **Claude Fable 5.2**, **DeepSeek V4**, **MiniMax M4**, **Qwen4 Max**).

- **Zero external dependencies** (pure Python standard library `urllib.request`)
- **Live pricing & speed index:** [jantaris.com/api-price-index](https://jantaris.com/api-price-index)
- **Model status:** [jantaris.com/status](https://jantaris.com/status)

## Install

```bash
pip install git+https://github.com/promptowy/jantaris-sdk.git
```

## Quickstart

```python
from jantaris import JantarisClient

client = JantarisClient()  # reads JANTARIS_API_KEY env var

# 1. Chat completion (OpenAI-compatible)
reply = client.chat(
    model="gpt-6.3-astra",
    messages=[{"role": "user", "content": "Give 3 video prompt tips."}],
)
print(reply["choices"][0]["message"]["content"])

# 2. Generate image or video and wait for result
task = client.generate_and_wait(
    model="kling-4.5-preview",
    prompt="Cinematic shot of a lighthouse in winter storm, 35mm film",
    duration=4,
    resolution="480p",
)
print(task["output"])
```
