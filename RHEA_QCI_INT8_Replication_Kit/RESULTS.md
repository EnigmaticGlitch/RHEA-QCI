# Fresh-cohort result

The frozen planner scored 119/192, time-major INT8 115/192, fixed channel-major keys 119/192, FP32 116/192. All three compressed methods averaged 4,403,580 bytes and matched on every input. Versus time-major the planner gained four answers in four distinct documents, losing zero. The paired gain was 2.08 percentage points (prespecified document bootstrap interval 0.52–4.17 pp). A secondary two-sided exact sign test on the four discordant documents gives 2/16 = 0.125. Sparse changes make the inference method-sensitive.

The planner gained one answer and lost one versus fixed channel-major keys, tying on top-1. Their mean target losses were 1.092 and 1.113 respectively. Time-major loss was 1.128. Median CPU packing was 18.8 ms for the planner, 11.2 for fixed and 10.6 for time-major. Median read times were 124.3, 126.9 and 118.0 ms respectively. The original discovery and fresh cohort used the same synthetic generator and different seeds; the new run independently samples prompts, not labs or models.

During verification the initial analysis script was found to retain a discovery-cohort length in its bootstrap loop. The delivered script uses all 64 documents, asserts the aggregate agrees with all 192 question differences, and regenerates the accompanying summary. Prediction counts and source model outputs were unaffected.
