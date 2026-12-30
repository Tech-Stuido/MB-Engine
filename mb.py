#!/usr/bin/env python3
"""MB Engine: a small Linux launcher for llama.cpp."""
import argparse
import os
import pathlib
import shutil
import subprocess
import sys

VERSION = "0.2.0-dev"
MODELS = {
    "gpt-oss": "ggml-org/gpt-oss-120b-GGUF:MXFP4",
    "qwen4": "ggml-org/Qwen4-35B-A3B-GGUF:Q4_K_M",
    "qwen35b": "bartowski/Qwen_Qwen3.5-35B-A3B-GGUF:IQ3_XXS",
    "qwen80b": "bartowski/Qwen_Qwen3-Next-80B-A3B-Instruct-GGUF:Q4_K_M",
}

def memory():
    return dict((line.split(":")[0], int(line.split()[1]))
                for line in pathlib.Path("/proc/meminfo").read_text().splitlines() if ":" in line and len(line.split()) >= 2)

def engine():
    path = os.environ.get("MB_LLAMA_CLI") or shutil.which("mb-engine") or shutil.which("llama-cli") or str(
        pathlib.Path.home() / "llama.cpp/build/bin/llama-cli")
    if not os.access(path, os.X_OK):
        raise RuntimeError("Set MB_LLAMA_CLI to an executable llama-cli path.")
    return path

def command(args, mem, executable):
    # Cgroup accounting includes file cache; the cap is not an anonymous-RAM cap.
    hard = min(args.ram_max, max(0, round(mem["MemTotal"] / 1048576) - 4))
    if hard < 2:
        raise RuntimeError("Insufficient RAM for this profile.")
    high = min(args.ram_high, hard)
    if high < 1:
        raise RuntimeError("Invalid soft memory limit.")
    cmd = ["systemd-run", "--user", "--scope",
           "-p", f"MemoryHigh={high}G", "-p", f"MemoryMax={hard}G",
           "-p", "MemorySwapMax=0", executable,
           "-hf", MODELS[args.model], "--load-mode", "mmap",
           "--no-repack", "--no-warmup", "--no-mmproj",
           "--n-gpu-layers", "0", "--threads", str(min(args.threads, os.cpu_count() or 1)),
           "--threads-batch", str(min(args.threads, os.cpu_count() or 1)),
           "--ctx-size", str(args.context), "--batch-size", "32",
           "--ubatch-size", "16", "--cache-ram", "0",
           "-n", str(args.tokens), "-p", args.prompt]
    if args.model == "gpt-oss":
        cmd.extend(["--reasoning-budget", str(args.reasoning_budget)])
    else:
        cmd.extend(["--reasoning", "off"])
    if args.model == "qwen4":
        cmd.append("--lazy-mode")
        cmd.append("on")
    if not args.download:
        cmd.append("--offline")
    return cmd

def main():
    p = argparse.ArgumentParser(prog="mb", description="MB Engine (Linux preview)")
    s = p.add_subparsers(dest="action", required=True)
    for name in ("version", "hardware", "status", "list"):
        s.add_parser(name)
    r = s.add_parser("run")
    r.add_argument("model", choices=MODELS)
    r.add_argument("--download", action="store_true", help="Allow model downloads")
    r.add_argument("--prompt", default="Hello, introduce yourself.")
    r.add_argument("--context", type=int, default=512, choices=[512,1024,2048,4096,8192])
    r.add_argument("--tokens", type=int, default=256, choices=[128,256,512,1024,2048,4096])
    r.add_argument("--ram-max", type=int, choices=range(2,11), default=10, help="Hard GiB limit, additionally capped by detected RAM")
    r.add_argument("--ram-high", type=int, choices=range(1,11), default=8, help="Soft GiB limit")
    r.add_argument("--threads", type=int, choices=range(1,65), default=6)
    r.add_argument("--reasoning-budget", type=int, choices=[-1,0,128,512,1024], default=0, help="GPT-OSS reasoning budget; backend support required")
    r.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    try:
        if a.action == "version":
            print(VERSION)
        elif a.action in ("hardware", "status"):
            m = memory()
            print(f"CPU threads: {os.cpu_count()}")
            for k in ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree"):
                print(f"{k}: {m[k]/1048576:.2f} GiB")
            print(f"Home free disk: {shutil.disk_usage(pathlib.Path.home()).free/2**30:.2f} GiB")
        elif a.action == "list":
            return subprocess.call([engine(), "--cache-list"])
        else:
            cmd = command(a, memory(), engine())
            if a.dry_run:
                import shlex
                print(shlex.join(cmd))
            else:
                return subprocess.call(cmd)
        return 0
    except (OSError, RuntimeError, KeyError) as exc:
        print(f"mb: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130

if __name__ == "__main__":
    sys.exit(main())
