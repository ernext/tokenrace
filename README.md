<p align="center"><img src="https://raw.githubusercontent.com/ernext/tokenrace/main/assets/logo/tokenrace-mascot.png" alt="TokenRace mascot: a running token" width="190"></p>

# TokenRace — Local LLM Speed Test

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![License MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Servers](https://img.shields.io/badge/servers-18-FF5A1F)](#supported-servers)
[![Languages](https://img.shields.io/badge/UI-English%20%7C%20Italiano-lightgrey)](#languages)

**English** · [Italiano](README.it.md)

An **LLM inference speed test**: compare local inference servers (Ollama, LM Studio, Rapid-MLX, oMLX, llama.cpp, vLLM and more) on your own hardware, with **the exact same measuring code** for all of them.

Speed depends on the combination of model, inference server and hardware: there is no universal winner, and numbers measured elsewhere, with other rules, rarely apply to your machine. **Measure first, then choose.**

A small [Streamlit](https://streamlit.io) app: pick a server and a model, start the test and watch TTFT, tokens per second, total time and RAM live, with a summary, a chart and CSV export.

<p align="center">
  <img src="https://raw.githubusercontent.com/ernext/tokenrace/main/docs/tokenrace-en.png" alt="TokenRace: LFM3 1.7B at 8-bit on Rapid-MLX, oMLX and Ollama, with streaming response, live metrics and summary" width="900">
</p>
<p align="center"><sub>LFM3 1.7B at 8-bit on Rapid-MLX and oMLX (same MLX weights) and on Ollama (mxfp8), "Short" prompt, no reasoning, 3 runs on one Mac. A single example, not a ranking.</sub></p>

## Features

- Same method for every server: streaming `POST /chat/completions`, timed on the client with `time.perf_counter()`, never with the servers' own stats.
- Three preset tests: **Short** (long answer), **Long** (≈8,000 tokens of context) and **Cache** (identical prompt on every run).
- Streaming response and live metrics.
- Reasoning models timed correctly, with reasoning and answer tokens shown separately, plus a **No reasoning** switch.
- First run marked "cold" and excluded from the median.
- Summary with median, min and max, a chart per server and model, CSV export.
- **Hardware passport**: every CSV row carries the machine that measured — CPU/SoC, cores, RAM, GPU and OS — because a number without its machine is just a number.
- **Share your runs** with the public results registry: a standard JSON file and a pull request, opened with one click from the app (GitHub device-flow login, no tokens to create). A **Community** section charts everyone's medians by machine, comparably.
- English and Italian interface; servers, defaults and texts in easy-to-edit TOML files.
- Fully local: no database, accounts or telemetry. Results leave your machine only when you share them.

## Example results

LFM3 1.7B at 8-bit on an Apple M5 Pro (24 GB), "Short" prompt, 512 tokens, median of 3 warm runs. Effective speed in tok/s.

| Server | IT, no reasoning | EN, no reasoning |
|---|---:|---:|
| oMLX | **129.1** | **117.2** |
| Rapid-MLX | 126.8 | 103.2 |
| Ollama (mxfp8) | 113.9 | 104.4 |

- oMLX and Rapid-MLX use the same MLX weights (`LiquidAI/LFM3-1.7B-MLX-8bit`).
- When a request states no preference, Rapid-MLX turns reasoning off while Ollama and oMLX leave it on ([details](https://github.com/raullenchai/Rapid-MLX/issues/5691)). The "reasoning on" columns are removed until they are re-measured with every server in the same mode.
- The same test can vary by 10–20% from one minute to the next on the same Mac: treat small gaps as a tie and run your own tests.

Got different numbers on your hardware? **[Share your results](https://github.com/ernext/tokenrace/discussions/categories/share-your-results)**.

## Requirements

- Python 3.11 or newer
- At least one local OpenAI-compatible LLM server, already running

Built for Apple Silicon Macs, works on Linux and Windows too.

## Install

The quickest way needs only [uv](https://docs.astral.sh/uv/getting-started/installation/) (macOS/Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`):

```bash
uvx tokenrace
```

The app opens at http://localhost:8501. Options: `uvx tokenrace --port 8600 --lang it`.

Alternatively, from the source code:

```bash
git clone https://github.com/ernext/tokenrace.git
cd tokenrace
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run

If you installed from the source code:

```bash
streamlit run app.py
```

Then open http://localhost:8501. The interface opens in English; switch language with the selector at the top right, or open http://localhost:8501/?lang=it.

## Supported servers

TokenRace never installs or starts servers: start them yourself. They all speak the same OpenAI-compatible API, and the app shows the start command of the selected server.

If your server is not listed but is OpenAI-compatible, pick any entry and change the base URL, or add it to `config/servers.toml` (see below).

| Server | Default URL | Start | Notes |
|---|---|---|---|
| <img src="https://github.com/ollama.png?size=40" width="20" alt="">&nbsp;[Ollama](https://ollama.com) | `http://localhost:11434/v1` | `ollama serve` | Mac, Linux, Windows. |
| <img src="https://github.com/lmstudio-ai.png?size=40" width="20" alt="">&nbsp;[LM Studio](https://lmstudio.ai) | `http://localhost:1234/v1` | `lms server start && lms load <model>` | Mac, Linux, Windows. |
| <img src="https://raw.githubusercontent.com/raullenchai/Rapid-MLX/e2114cf9e7c16dfa3c668832ea6780c02779ca89/docs/assets/logo.png" width="20" alt="">&nbsp;[Rapid-MLX](https://github.com/raullenchai/Rapid-MLX) | `http://localhost:7659/v1` | `rapid-mlx serve <model> --port 8000` | Mac only. The Rapid-MLX Desktop app uses port 7659 and requires the API key; the CLI uses 8000. |
| <img src="https://raw.githubusercontent.com/jundot/omlx/2165e75726ba83d9651dbaced61c97728da77bba/apps/omlx-web/omlx_web/static/favicon.svg" width="20" alt="">&nbsp;[oMLX](https://github.com/jundot/omlx) | `http://localhost:8000/v1` | — | Mac only. Start it from the oMLX app: it uses port 8000 and requires the API key set in the app. |
| <img src="https://github.com/ml-explore.png?size=40" width="20" alt="">&nbsp;[mlx_lm.server](https://github.com/ml-explore/mlx-lm) | `http://localhost:8080/v1` | `mlx_lm.server --model <model> --port 8080` | Mac only. The reference MLX server, with no extra optimizations. |
| <img src="https://github.com/goodmai.png?size=40" width="20" alt="">&nbsp;[Basalt](https://github.com/goodmai/basalt) | `http://localhost:8080/v1` | `basalt serve --model <model> --rest` | Mac only (Apple Silicon). MLX server in pure Swift, no Python; no API key on localhost. It is goodmai/basalt for Apple Silicon, not the same-named C++/CUDA engine for NVIDIA. |
| <img src="https://github.com/ggml-org.png?size=40" width="20" alt="">&nbsp;[llama.cpp (llama-server)](https://github.com/ggml-org/llama.cpp) | `http://localhost:8080/v1` | `llama-server -m <file.gguf> --port 8080` | Mac, Linux, Windows. The engine used by Ollama and LM Studio. |
| <img src="https://github.com/vllm-project.png?size=40" width="20" alt="">&nbsp;[vLLM](https://github.com/vllm-project/vllm) | `http://localhost:8000/v1` | `vllm serve <model>` | Linux with NVIDIA/AMD GPU. The most widely used in production. |
| <img src="https://github.com/sgl-project.png?size=40" width="20" alt="">&nbsp;[SGLang](https://github.com/sgl-project/sglang) | `http://localhost:30000/v1` | `python -m sglang.launch_server --model-path <model>` | Linux with NVIDIA/AMD GPU. |
| <img src="https://github.com/Niko1221.png?size=40" width="20" alt="">&nbsp;[Strata](https://github.com/Niko1221/Strata) | `http://localhost:8080/v1` | `strata launch` | Mac, Linux, Windows (NVIDIA/AMD/Intel/Apple). Engine for large MoE models streaming experts across VRAM/RAM/SSD. Shares port 8080; works with any API key (if you configured one, paste it in the field). |
| <img src="https://raw.githubusercontent.com/ValerioDolci/capy-flash/5f911dd8d75cabf7dd533b4b42414f2c3c7fcdec/docs/logo/capy-flash-mark.svg" width="20" alt="">&nbsp;[capy-flash](https://github.com/ValerioDolci/capy-flash) | `http://localhost:8080/v1` | `./serve-<model>.sh <file.ninfer>` | Linux with one or two 16 GB NVIDIA RTX 50 GPUs (Blackwell). Engine for large MoE models, with experts in RAM and a VRAM cache. Shares port 8080. NemoChonk, Muse Glimmer and Inkling always reason: "no reasoning" selects their lowest effort. |
| <img src="https://github.com/lemonade-sdk.png?size=40" width="20" alt="">&nbsp;[Lemonade](https://github.com/lemonade-sdk/lemonade) | `http://localhost:13305/api/v1` | `lemonade-server serve` | Windows/Linux, optimized for AMD Ryzen AI. Older versions use port 8000. |
| <img src="https://github.com/docker.png?size=40" width="20" alt="">&nbsp;[Docker Model Runner](https://docs.docker.com/ai/model-runner/) | `http://localhost:12434/engines/v1` | `docker desktop enable model-runner --tcp 12434` | Mac, Linux, Windows. Host-side TCP access must be enabled. |
| <img src="https://github.com/unslothai.png?size=40" width="20" alt="">&nbsp;[Unsloth Studio](https://github.com/unslothai/unsloth) | `http://localhost:8888/v1` | `unsloth run --model <model>` | Port 8888 comes from examples: «unsloth run» prints the real one at startup. Needs the sk-unsloth-… API key (Studio → Settings → API). |
| <img src="https://github.com/go-skynet.png?size=40" width="20" alt="">&nbsp;[LocalAI](https://github.com/mudler/LocalAI) | `http://localhost:8080/v1` | `local-ai run <model>` | Mac, Linux, Windows. |
| <img src="https://github.com/janhq.png?size=40" width="20" alt="">&nbsp;[Jan](https://github.com/janhq/jan) | `http://localhost:1337/v1` | — | Mac, Linux, Windows. In Jan: Settings → Local API Server → Start. Requires the API key set in Jan. |
| <img src="https://raw.githubusercontent.com/LostRuins/koboldcpp/6d2fedf8624e5f05926af3191f9efdcb13c4133c/niko.ico" width="20" alt="">&nbsp;[KoboldCpp](https://github.com/LostRuins/koboldcpp) | `http://localhost:5001/v1` | `koboldcpp --model <file.gguf>` | Mac, Linux, Windows. |
| <img src="https://raw.githubusercontent.com/oobabooga/textgen/c93f8871239550de2ccfe1e95d469aa82616f07e/css/icon.png" width="20" alt="">&nbsp;[text-generation-webui](https://github.com/oobabooga/textgen) | `http://localhost:5000/v1` | — | Mac, Linux, Windows. Start it with --api. On Mac port 5000 is taken by AirPlay Receiver: use --api-port 5005 and change the URL. |

Notes:
- Several servers share port 8000 or 8080: run one at a time, or change the port with `--port` and update the URL in the app.
- The **API key** field is optional: it is needed for Rapid-MLX Desktop, oMLX, Jan, Unsloth Studio or vLLM started with `--api-key`. It is never saved or exported.

## Metrics

- **TTFT**: time from sending the request to the first non-empty chunk (content or reasoning, so reasoning included).
- **Generation (tok/s)**: (output tokens − 1) / (last token − first token).
- **Effective speed (tok/s)**: output tokens / (last token − request sent).
- **Prompt processing (estimate)**: input tokens / TTFT.
- **Answer TTFT** and **Visible speed (tok/s)**: the same measures for the visible answer only, shown when the model reasons. Answer TTFT runs to the first chunk with answer text; visible speed is answer tokens / (last token − request sent), so reasoning time counts as waiting. Without reasoning they equal TTFT and effective speed. Empty if the model only reasoned.
- **Reasoning/answer ratio**: reasoning tokens / answer tokens, how many reasoning tokens the model spends for each visible token. 0 without reasoning. In the summary it sits next to visible and effective speed; when the server does not provide the reasoning/answer split, both visible speed and ratio are estimated and marked.
- **RAM**: memory in use on the whole system, sampled every 0.5 s (value before the test and peak).

Tokens come from the `usage` field. If the server does not send it, chunks are counted and an "estimated count" warning appears.

## Presets

- **Short**: short prompt, long answer.
- **Long**: about 8,000 tokens of context, short answer.
- **Cache**: the same long prompt, identical on every run.

In Short and Long every run starts with a unique ID, so prompt caching does not skew the result. Prompts exist in both languages: compare only runs made with the same prompt language (the CSV records it).

Every CSV row also has a **prompt hash**: the first 12 hex characters of the SHA-256 of the exact messages sent (without the run ID) and of the parameters that change the workload: max tokens, temperature, seed and the reasoning fields sent. Same hash means same workload, even if `config/prompts.toml` changes between versions: use it to check that two CSVs are comparable.

Since 1.0.4 each row carries three more columns: **content hash** (messages only), **params hash** (the parameters above) and **hash version**. They answer *what* changed between two runs: same content + different params means someone changed a setting, not the input; different content means the prompt changed; both different means the runs are not comparable. `hash_version` marks the definition that produced the hashes (1.0.3 rows are implicitly v1): compare rows only when the version matches.

The **No reasoning** switch sends a different parameter depending on the server (✅ = tested):
- Ollama: `reasoning_effort: "none"` ✅
- LM Studio: `reasoning_effort: "none"` plus `chat_template_kwargs` ✅
- oMLX: `chat_template_kwargs: {"enable_thinking": false}` ✅
- Rapid-MLX: `chat_template_kwargs: {"enable_thinking": false}` ✅
- capy-flash: `chat_template_kwargs: {"enable_thinking": false}` ✅
- text-generation-webui: `enable_thinking: false`
- all others (llama.cpp, MLX, vLLM, SGLang…): `chat_template_kwargs: {"enable_thinking": false}`

Some models reason anyway: the app shows a warning in that case.

With the switch off, servers with a tested parameter are asked for reasoning explicitly (`enable_thinking: true`), so they all run in the same mode. Ollama needs no field because reasoning is its default; untested servers get no extra field.

## Share your results

Since 1.1.0 the CSV has six more columns — CPU/SoC, cores, total RAM, GPU, OS and a
`hw_estimated` flag — detected at startup, best effort: a number without its machine
is not comparable.

**Share these runs** turns the session into a standard JSON file for the
[results registry](https://github.com/ernext/tokenrace/tree/main/registry) — the
`registry/` folder of this repository: one pull request per submission, CI validates
every file and rebuilds the public index, and a snapshot travels inside the package so
the gallery works offline. With a GitHub OAuth
app configured (`github_oauth_client_id` in `config/defaults.toml`) one click logs you
in with a code — GitHub device flow, no tokens to create — and opens the pull request
for you through the REST API: no git binary needed. Without it the app shows the file
and the few manual steps. The `url` column never enters the file: private hostnames
stay home.

The **Community** section reads the registry index: median effective speed by machine
and submissions over time for the model and preset you pick. Runs are grouped only
when the params hash and hash version match — comparable means comparable. Everything
is self-reported and labelled as such: the registry makes results comparable, not
certified, and every row links back to its commit.

## Project structure

```
app.py               Streamlit interface
tokenrace/
  bench.py           measuring logic (streaming, timing, RAM, token counts), no Streamlit
  cli.py             the `tokenrace` command
  config.py          reads the TOML files
  hardware.py        hardware passport: CPU, cores, RAM, GPU, OS (best effort)
  i18n.py            translations
  share.py           results registry: JSON file, device flow, pull request via REST API
config/
  servers.toml       preconfigured servers
  defaults.toml      default parameters, timeouts, languages, colours, registry
  prompts.toml       preset prompt texts, per language
locales/
  en.toml, it.toml   interface texts
registry/            the results registry repository: schema, CI validator, index builder
assets/style.css     visual style
assets/logo/         mascot, icon and favicon (SVG + PNG)
tools/make_logo.py   regenerates the logo: python tools/make_logo.py --png
```

**Add a server**: add a `[[server]]` block to `config/servers.toml` and its note under `[server_notes]` in each `locales/*.toml` file.

<a id="languages"></a>**Add a language**: copy `locales/en.toml` to `locales/<code>.toml`, translate it, add the prompt texts in `config/prompts.toml` and the code to `languages` in `config/defaults.toml`.

## Limitations

- RAM is the whole system's, not just the server's.
- It measures speed, not the quality of the answers.
- Reasoning is told apart from the answer only when the server sends it in a separate field (`reasoning_content` or `reasoning`). If it arrives inside the text (for example between `<think>` tags), answer TTFT and visible speed equal TTFT and effective speed.
- Some servers report more reasoning tokens than total tokens (seen on oMLX): answer tokens then count as 0 and visible speed and ratio stay empty.
- Prompt processing speed is an estimate (input tokens / TTFT) and includes network latency and any model loading.
- Default ports for Unsloth Studio and text-generation-webui come from examples in their docs: check them when you start the server.

## Contributing

Issues and pull requests are welcome, especially:
- confirmations or fixes for ports and "no reasoning" parameters of servers not yet tested;
- new OpenAI-compatible servers;
- new translations.

If TokenRace is useful to you, a ⭐ on GitHub is always appreciated.

## License

[MIT](LICENSE). Server logos belong to their respective projects and are shown only to identify them.
