# M1 local validation · provisioning boundary

Neither the restricted check nor the read-only host check found a listening local service. The host check also found no matching Ollama process, CLI on PATH, standard app/CLI installation, default manifest directory or indexed app/installer. An arbitrary unindexed custom installation cannot be excluded. The machine has an M3 with 8 CPU and 10 GPU cores (prior hardware inventory), macOS 27.2, 8 GiB physical RAM confirmed from the host, and 275 GiB available disk. vm_stat showed 4,896 free 16-KiB pages (76.5 MiB), 87,748 inactive pages and 381 speculative pages. Free pages do not determine available inference capacity. No model memory pressure was measured.

The official macOS install normally places the app in /Applications and may request a CLI link. That destination is outside the permitted writable project directories. The applicant directed a stop when installation needs outside access or interaction. No installer was launched or model pulled. The next local step is to install the official macOS app; the CLI inside the app can be used without a global CLI symlink. [Official download](https://ollama.com/download/mac) · [Install guide](https://docs.ollama.com/macos)

**Pending live profile.** The official qwen3:4b registry entry lists Q4_K_M. On resumption verify actual local digest and quantization; serve only on loopback, with OLLAMA_NO_CLOUD=1 and OLLAMA_NUM_PARALLEL=1. Use a separately versioned live request with num_ctx=4096, temperature=0, structured JSON and think=false if supported. The scripted receipt used a different planned context (2048); do not run the old adapter defaults unchanged or overwrite those receipts. Keep the typed schema intact. [Registry](https://ollama.com/library/qwen3:4b) · [Cloud control](https://docs.ollama.com/faq)

| Validation | Outcome |
|---|---|
| Scripted data inventory | 4 families × 2 siblings, 24 branch traces; all previously recorded checksums match. |
| Regression | 14 passed, 0 failed in 0.052 s, including 4 isolated shifted fixtures. |
| Real inputs attempted | 0 of 8. No smoke request or inference call was made. |
| Real proposals | 0 valid, 0 invalid; parse rate undefined. No real-model scheduling/task trace exists. |
| Live runtime, digest, tokens, cache replay, latency and Stage B estimate | Unavailable. Offline test time is separate. |
| Gate | M1 open. Human sign-off pending; M2 stays on hold. |

## Diagnostic commands

From the project root, read the approved specifications, prior review, test output and scripted JSON. The installation and capacity probes were:

```sh
pwd
command -v ollama
ls -ld /Applications/Ollama.app "$HOME/Applications/Ollama.app" /usr/local/bin/ollama /opt/homebrew/bin/ollama /opt/homebrew/Cellar/ollama "$HOME/.ollama/models/manifests"
printenv OLLAMA_HOST OLLAMA_MODELS
mdfind 'kMDItemFSName == "*ollama*"cd' | head -40
pgrep -ifl ollama
lsof -nP -iTCP:11434 -sTCP:LISTEN
curl --noproxy '*' -sS --connect-timeout 3 http://127.0.0.1:11434/api/version
df -h .
sysctl -n hw.memsize
vm_stat | head -7
ls -ld /Applications
test -w /Applications && echo applications-writable
sw_vers
```

Restricted process and sysctl access was insufficient. Repeated on the host read-only:

```sh
command -v ollama
pgrep -ix ollama
lsof -nP -iTCP:11434 -sTCP:LISTEN
ls -ld /Applications/Ollama.app "$HOME/Applications/Ollama.app" /opt/homebrew/bin/ollama /usr/local/bin/ollama "$HOME/.ollama/models/manifests"
mdfind 'kMDItemFSName == "Ollama.app"c || kMDItemFSName == "Ollama.dmg"c'
sysctl -n hw.memsize
curl --noproxy '*' -sS --connect-timeout 3 http://127.0.0.1:11434/api/version
```

Ran the full existing regression suite with PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:experiments/pilot python3 -m unittest discover -s tests/evaluation -p 'test*.py' -v. A separate Python check recomputed all SHA-256 values in input-hashes.json and counted family IDs and branches from the enrollment manifest. No scientific inputs changed.
