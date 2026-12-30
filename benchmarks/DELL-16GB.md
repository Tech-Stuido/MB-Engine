# Dell 16 GB experimental results

User-reported terminal observations, December 30, 2026; not a standardized or independently reproduced benchmark. Intel Core i5-12500, 16 GB DDR5, SK hynix PC801 512 GB NVMe, Linux, CPU-only llama.cpp build b13837-46974534e.

| Model | Quantization | Observed generation tokens/s |
|---|---|---:|
| Qwen3.5 35B A3B | IQ3_XXS | 10.9–14.5 |
| Qwen4 35B A3B | Q4_K_M | 5.8–7.7 |
| GPT-OSS 120B | MXFP4 | 1.6–2.8 |

GPT-OSS generated a complete greeting at 1.7 t/s. A later configuration with mmap, no repacking, no warmup, six threads, 1024 context, 9 GiB soft and 10 GiB hard cgroup limits, and zero cgroup swap reported 2.8 t/s. One memory snapshot showed 8,927,604 KiB RSS, 184,160 KiB anonymous PSS, 8,741,411 KiB file PSS, zero process swap, and approximately 9 GiB cgroup memory.current. These are snapshots, not peak or sustained measurements. SSD reads and desktop lag were substantial during some runs. Earlier Qwen4 loads were killed by global OOM before disabling repacking and applying other changes. The latest 10/10 GiB profile is not yet measured. Do not infer that MB Engine invented mmap or that all models can run on this hardware. No GPU expert cache or custom prefetch algorithm has been implemented.
