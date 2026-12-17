# RHEA-QCI adaptive INT8 replication kit

The controller tries time-major and channel-major quantization groups for each layer's keys and values, selecting lower squared reconstruction error before it sees any question. The layout marker uses a scale sign bit. The time baseline, fixed channel-major keys and planned policy receive the same number of codes and scales. The generic decoder reconstructs dense tensors. Logical payload excludes model weights and runtime allocations. Accuracy counts the expected token only when it ranks first in the full vocabulary.

## Independent run

Use Linux (or WSL2), Python 3.12 and a fresh virtual environment. The recorded run used Python 3.12.16, torch 2.5.1+cpu, transformers 4.46.3, two threads and AVX512-capable CPU. For a CPU replay:

    python -m pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cpu
    python -m pip install transformers==4.46.3
    mkdir -p model
    for f in model.safetensors config.json tokenizer.json; do
        curl -fL -o "model/$f" "https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct/resolve/12fd25f77366fa6b3b4b768ec3050bf629380bac/$f" || exit 1
    done
    bash reproduce.sh model my-replay
    python compare_replay.py my-replay

The shell runner checks model hashes, checks the codec, generates fresh predictions and writes a paired analysis. Keep recorded/ as the supplied reference. To inspect the archived results without model weights, run (cd recorded && python ../layout_analysis.py). Use Python with assertions enabled. CUDA runs select GPU if the installed Torch build supports it. Floating-point outcomes can vary by backend. Compare predictions, targets, document lengths and payloads separately from absolute timing. A replay on the fixed seeds tests reproducibility. New seeds or retrieval tasks test generalization and should be reported separately.

The original discovery cohort used 32 documents with seeds beginning at 824000. See PROTOCOL.md for the fresh cohort and primary criterion. Both use the same model and prompt family. The comparison concerns representation search; it does not implement every RHEA-UCM mechanism. No external party has executed this package as part of this study.
