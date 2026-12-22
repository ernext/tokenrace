# Changelog

## 1.1.0 — 2026-12-22

### Added

- **Hardware passport**: every CSV row now carries the machine that measured — CPU/SoC, physical cores, total RAM, GPUs (nvidia-smi when present; on Apple Silicon the GPU lives in the SoC) and operating system. Detection is best-effort and flagged: `hw_estimated` says when a field is a guess. Six new columns at the end of the CSV, existing ones untouched.
- **Share these runs**: the session becomes a standard JSON file for the new public results registry — the `registry/` folder of this repository: one pull request per submission, CI validates every file and regenerates the public `index.json`, and a snapshot travels inside the package so the gallery works offline. With a GitHub OAuth app configured (`github_oauth_client_id`), one click logs in with the device flow — a code you type in the browser, no tokens to create — and opens the pull request for you: fork, file, PR, all through the REST API, no git binary needed. Without the app configured, the file and the few manual steps are there anyway. The `url` column never enters the file: private hostnames stay home.
- **Community section**: median effective speed by machine and submissions timeline for the selected model and preset, read from the public registry index (cached 15 minutes, short timeouts, never blocks startup). Runs are grouped only when `prompt_hash_params` and `hash_version` match — comparable means comparable. Results are self-reported and stay labelled as such.

## 1.0.6 — 2026-12-22

### Added

- Preconfigured server: **capy-flash** (Linux, one or two 16 GB NVIDIA RTX 50 GPUs): engine for large MoE models with experts in RAM and a VRAM cache; OpenAI-compatible API on port 8080. First external server contribution, with the "no reasoning" parameter already verified on real hardware: thinking turns off on the Qwen families, while NemoChonk, Muse Glimmer and Inkling fall back to their lowest effort, as the server note says. Thanks Valerio Dolci! 18 servers in all.

## 1.0.5 — 2026-12-21

### Added

- Two preconfigured servers: **Strata** (cross-platform engine for large MoE models that stream experts across VRAM/RAM/SSD; OpenAI-compatible API, port 8080, works with any API key) and **Basalt** (MLX server in pure Swift for Apple Silicon; OpenAI-compatible API on loopback, no key needed, started with `--rest`). Both use the default "no reasoning" parameter and are not yet verified, like most of the list. 17 servers in all.

## 1.0.4 — 2026-12-17

### Added

- Prompt hash split in three columns at the end of the CSV: `prompt_hash_content` (messages sent only), `prompt_hash_params` (max tokens, temperature, seed and reasoning fields) and `hash_version` (the hash construction that produced the row; 1.0.3 rows are implicitly v1). A diff between two CSVs now says *what* changed: same content + different params means a setting changed, not the input; different content means the workload changed; both different means not comparable. `prompt_hash` itself is unchanged and still means "same workload" at a glance. Existing metrics, interface and CSV columns are unchanged.
- CI guard: a test asserts every field sent in the request is covered by the hashes, so a new sampling parameter added to the payload without being hashed fails the test instead of silently breaking comparisons. Suggested, together with the split, by a reader in the thread on [Why your local LLM tok/s numbers don't match mine](https://dev.to/ernext/why-your-local-llm-toks-numbers-dont-match-mine-5dn6).

## 1.0.3 — 2026-11-25

### Added

- Prompt hash column at the end of the CSV: the first 12 hex characters of the SHA-256 of the exact messages sent (run ID excluded) plus max tokens, temperature, seed and the reasoning fields sent. The same workload always gets the same hash, so two CSVs can be compared even if the prompts change. Existing metrics, interface and CSV columns are unchanged. Suggested by a reader in the discussion on [Why your local LLM tok/s numbers don't match mine](https://dev.to/ernext/why-your-local-llm-toks-numbers-dont-match-mine-5dn6).
- Unit tests for the prompt hash (`python -m unittest discover tests`).

## 1.0.2 — 2026-11-12

### Added

- Answer TTFT, visible speed (tok/s) and reasoning/answer ratio: time to the first token of the visible answer, answer tokens / (last token − request sent), and reasoning tokens / answer tokens. Shown after each run when the model reasons and in the summary (median, min, max), where visible speed, effective speed and ratio sit side by side and are marked when the split is estimated. Three new columns at the end of the CSV; existing metrics and CSV columns are unchanged. The idea came from the discussion on [Why your local LLM tok/s numbers don't match mine](https://dev.to/ernext/why-your-local-llm-toks-numbers-dont-match-mine-5dn6).

### Changed

- TTFT help text now says it includes reasoning.

## 1.0.1 — 2026-11-10

### Fixed

- With "No reasoning" off, servers with a tested parameter (Rapid-MLX, oMLX, LM Studio) are now asked for reasoning explicitly, so they all run in the same mode. Rapid-MLX turns reasoning off when a request states no preference ([Rapid-MLX#5691](https://github.com/raullenchai/Rapid-MLX/issues/5691)). Ollama keeps its default, and untested servers get no extra field.
- Rapid-MLX marked as tested for the "No reasoning" parameter.
- README: removed the "reasoning on" columns from the example results until they are re-measured, and corrected the note on Rapid-MLX.

## 1.0.0 — 2026-11-10

First public release.

### Added

- Install and run with `uvx tokenrace`, with `--port` and `--lang` options.
- Speed test for local OpenAI-compatible LLM inference servers, with the same client-side measuring code for all: TTFT, generation and effective tokens per second, total time, input and output tokens, estimated prompt speed, system RAM.
- 15 preconfigured servers, including Ollama, LM Studio, Rapid-MLX, oMLX, llama.cpp and vLLM, with editable URL and optional API key.
- Three preset tests: Short, Long (≈8,000 tokens of context) and Cache.
- Reasoning and answer tokens shown separately, and a "No reasoning" switch with the right parameter for each server.
- Streaming response and live metrics, with the status of each run.
- Session summary with median, min and max (cold run excluded from the median), chart per server and model, CSV export.
- English and Italian interface; servers, defaults, prompts and texts in editable TOML files.
- TokenRace logo and mascot.
- Form to share results in GitHub Discussions.
