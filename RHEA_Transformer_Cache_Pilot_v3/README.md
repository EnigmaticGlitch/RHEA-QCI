# RHEA Transformer Cache Pilot v3

Twenty-four deterministic synthetic documents each contain three person–color associations amid neutral notes. Each document uses three distinct colors. The three names and question form are known to the experimenter. The model only processes document tokens before a cache policy commits its block choices. Each of the three questions then branches independently from the same retained document. The experiment directly measures a single answer token per branch across the entire vocabulary.

All 30 layers use the mixed FP32 and signed four-bit scheme from v2. Preserve floor(complete blocks / 4) eight-token blocks at full precision and preserve the partial tail. Each policy pays equal bytes. Fixed selection spaces protected blocks uniformly. Error ranks by the sum of relative mean squared key and value reconstruction errors. RHEA weights that sum by (2 − normalized key-energy entropy) divided by recursive trust, using the same formula as v2. Attention sums attention mass from the final six document tokens, averaged over heads and those six positions. The hybrid multiplies attention mass by RHEA risk. Full uses dense FP32 as the reference. The attention controls see no question tokens at selection time.

The retained tensors span all layers and persist across three questions. Read latency includes dense restoration and one model call on the question. Full precision has no restoration cost. The storage metric counts tensor payload and one logical block tag, excluding Python objects, allocator overhead, model weights, and read-time buffers. The experiment does not measure peak resident memory. Packing latency excludes document prefill and the cost of requesting attention outputs. Timings summarize one run. Confidence intervals resample whole documents, keeping their three questions together.

## Reproduce

Use Python with torch 2.5.1 and transformers 4.46.3. Verify local SmolLM2-135M-Instruct assets from HuggingFaceTB against weights.sha256. From this directory, with MODEL set to the directory containing those assets, run:

    for p in full fixed attention error rhea rhea_attention; do
        python run.py "$MODEL" "$p" > "$p.json" || exit 1
    done
    python analyze.py > summary.json

The runner selects CUDA when available and otherwise uses two PyTorch CPU threads. Source seeds, original token labels, predictions and per-question metrics are included. The inherited v2 module adds the error-only ranking for the ablation.
