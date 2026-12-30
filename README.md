# MB Engine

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

Set MB_LLAMA_CLI to your executable if it is not on PATH or at ~/llama.cpp/build/bin/llama-cli.

```sh
mb version
mb hardware
mb status
mb list
mb run qwen4 --dry-run
mb run qwen4
mb run qwen35b
mb run qwen80b --download
```

Downloads are opt-in. Default runs use the existing local cache. Only run one large model at a time. Exit with /exit or Ctrl+C.

## Memory profile

CPU-only, mmap, no weight repacking, no warmup, text-only, 512-token context by default. The hard limit is at most 10 GiB and reserves approximately 4 GiB of detected RAM; the soft limit is at most 8 GiB. The process cgroup is configured with zero swap allowance. These limits include charged file cache and can cause throttling or termination. They do not guarantee desktop responsiveness or model compatibility.

## Status

Development preview, not a validated release. Two underlying llama.cpp configurations have generated text on a 16 GB Dell, but this launcher has not yet been tested on that machine. The 80B profile is experimental. GPU acceleration, Windows/macOS, automated benchmarks, and voice integration are not implemented. Model weights are not bundled.
