# MB-Engine.cpp

Run bigger AI models on smaller computers.

An experimental Linux launcher for llama.cpp with memory-mapped model weights and systemd memory limits. MIT licensed. See THIRD_PARTY_NOTICES.md.

## Requirements

Python 3, Linux with a functioning systemd user manager and cgroup memory controller, and an existing llama-cli build supporting the selected flags. The initial configuration was inspired by a local llama.cpp build at revision 46974534e. MB Engine does not install or modify that build.

## Install

```sh
git clone https://github.com/Tech-Stuido/MB-Engine.git
cd MB-Engine
mkdir -p ~/.local/bin
install -m 755 mb.py ~/.local/bin/mb
export PATH="$HOME/.local/bin:$PATH"
```

The launcher checks MB_LLAMA_CLI, then mb-engine on PATH, then llama-cli on PATH or at ~/llama.cpp/build/bin/llama-cli. For a relocated shared-library build, point MB_LLAMA_CLI to your mb-engine wrapper that sets LD_LIBRARY_PATH correctly.

```sh
mb version
mb hardware
mb status
mb list
mb run qwen4 --dry-run
mb run qwen4
mb run qwen35b
mb run qwen80b --download
mb run gpt-oss --ram-high 9 --ram-max 10 --threads 6 --context 1024 --tokens 1024
mb run gpt-oss --ram-high 10 --ram-max 10 --dry-run
```

Downloads are opt-in. Default runs use the existing local cache. Only run one large model at a time. Exit with /exit or Ctrl+C.

## Memory profile

CPU-only, mmap, no weight repacking, no warmup, text-only, 512-token context by default. The hard limit is at most 10 GiB and reserves approximately 4 GiB of detected RAM; the default soft limit is 8 GiB, configurable up to the hard limit. The process cgroup is configured with zero swap allowance. These limits include charged file cache and can cause throttling or termination. They do not guarantee desktop responsiveness or model compatibility.

## Status

Development preview, not a validated release. Three underlying llama.cpp model configurations have generated text on a 16 GB Dell, including GPT-OSS 120B. See benchmarks/DELL-16GB.md for user-reported observations. This updated launcher has not yet been tested on that machine. The equal soft/hard 10 GiB profile is experimental. Reasoning-budget support depends on the backend; zero does not guarantee no internal reasoning. The 80B profile is experimental. GPU acceleration, Windows/macOS, automated benchmarks, and voice integration are not implemented. Model weights are not bundled.
