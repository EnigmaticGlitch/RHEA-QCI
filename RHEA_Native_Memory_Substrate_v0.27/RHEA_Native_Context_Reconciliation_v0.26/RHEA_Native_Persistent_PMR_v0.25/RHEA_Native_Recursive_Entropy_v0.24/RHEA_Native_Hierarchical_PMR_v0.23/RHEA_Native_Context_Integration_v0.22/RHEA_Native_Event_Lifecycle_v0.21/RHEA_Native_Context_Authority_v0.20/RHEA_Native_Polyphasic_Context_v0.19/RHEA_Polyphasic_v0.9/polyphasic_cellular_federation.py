import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.colors import hsv_to_rgb
from scipy.ndimage import label
from collections import defaultdict
import csv
import time
import os

# =========================
# Configuration
# =========================
N = 120
dt = 0.04
steps_per_frame = 3

# Polyphasic parameters (UNCHANGED)
a, b, c = 1.2, 1.0, 0.9
epsilon = 0.04
eta = 0.15
lambda_S = 0.08
alpha_T = 0.25
gamma_T = 0.35
lambda_T = 0.05
T_star = 0.6

# Federation
phase_tol = 0.45
trust_min = 0.45
federation_strength = 0.10

# Regime thresholds (visualization only)
DELTA_SMALL = 0.15
ENTROPY_HIGH = 0.9
TRUST_HIGH = 0.65
OSC_THRESH = 0.12

np.random.seed(2)

# =========================
# Logging
# =========================
LOG_DIR = r"C:\Users\south\source\repos\S-Cybernetics\Logs"
os.makedirs(LOG_DIR, exist_ok=True)

log_path = os.path.join(LOG_DIR, f"polyphasic_log_{int(time.time())}.csv")
log_file = open(log_path, "w", newline="")
log_writer = csv.DictWriter(
    log_file,
    fieldnames=[
        "frame",
        "mean_entropy",
        "mean_trust",
        "regime_chaotic",
        "regime_integrator",
        "regime_resonator",
        "regime_bistable",
        "regime_coherent",
    ],
)
log_writer.writeheader()

# =========================
# State Initialization
# =========================
Psi = 0.3 * np.random.randn(N, N)
Phi = np.zeros((N, N))
S = np.abs(0.2 * np.random.randn(N, N))
T = 0.5 + 0.05 * np.random.randn(N, N)

# =========================
# Utilities
# =========================
def laplacian(X):
    return (
        np.roll(X, 1, 0) + np.roll(X, -1, 0)
        + np.roll(X, 1, 1) + np.roll(X, -1, 1)
        - 4 * X
    )

# =========================
# Cluster Detection
# =========================
def detect_clusters(phase, trust):
    mask = trust > trust_min
    labels, n = label(mask)

    clusters = {}
    for k in range(1, n + 1):
        idx = np.where(labels == k)
        if len(idx[0]) < 20:
            continue
        ph = phase[idx]
        clusters[k] = {
            "cells": idx,
            "mean_phase": np.angle(np.mean(np.exp(1j * ph))),
            "mean_trust": np.mean(trust[idx]),
            "size": len(idx[0]),
        }
    return clusters

def apply_federation(Psi, clusters):
    for c in clusters.values():
        influence = federation_strength * c["mean_trust"] * np.cos(c["mean_phase"])
        Psi[c["cells"]] += influence

# =========================
# Regime Classification
# =========================
CHAOTIC, INTEGRATOR, RESONATOR, BISTABLE, COHERENT = range(5)

REGIME_HUES = {
    CHAOTIC:    0.00,  # red
    INTEGRATOR: 0.55,  # cyan
    RESONATOR:  0.83,  # magenta
    BISTABLE:   0.15,  # yellow
    COHERENT:   0.33,  # green
}

def classify_regime(Psi, Phi, S, T):
    Delta = Psi - Phi
    osc = np.abs(laplacian(Psi))

    regime = np.zeros(Psi.shape, dtype=np.int8)

    regime[S > ENTROPY_HIGH] = CHAOTIC
    regime[(np.abs(Delta) < DELTA_SMALL) & (osc < OSC_THRESH)] = INTEGRATOR
    regime[osc >= OSC_THRESH] = RESONATOR
    regime[(np.abs(Delta) >= DELTA_SMALL) & (S < 0.5)] = BISTABLE
    regime[(T > TRUST_HIGH) & (osc < OSC_THRESH * 0.6)] = COHERENT

    return regime

# =========================
# Simulation Step (UNCHANGED)
# =========================
def step():
    global Psi, Phi, S, T

    Delta = Psi - Phi

    S_dot = eta * np.abs(laplacian(Psi)) - lambda_S * S
    S += dt * S_dot
    S = np.clip(S, 0, 2.0)

    T_dot = alpha_T * (0.4 - np.abs(Delta)) - gamma_T * S - lambda_T * (T - T_star)
    T += dt * T_dot
    T = np.clip(T, 0, 1)

    Psi_dot = a * Psi - b * Psi**3 - c * Phi
    Psi_dot += 0.35 * laplacian(Psi)
    Psi_dot += 0.15 * np.tanh(S)
    Psi += dt * Psi_dot

    Phi += dt * epsilon * (Psi - Phi)

    phase = np.arctan2(Psi, Phi + 1e-6)
    clusters = detect_clusters(phase, T)
    apply_federation(Psi, clusters)

# =========================
# Visualization
# =========================
fig, ax = plt.subplots(figsize=(7, 7))
ax.set_axis_off()

img = ax.imshow(np.zeros((N, N, 3)), interpolation="nearest")

# Static legend (no warnings)
import matplotlib.patches as mpatches
legend_items = [
    mpatches.Patch(color="red",     label="Chaotic"),
    mpatches.Patch(color="cyan",    label="Integrator"),
    mpatches.Patch(color="magenta", label="Resonator"),
    mpatches.Patch(color="yellow",  label="Bistable"),
    mpatches.Patch(color="green",   label="Coherent"),
]
ax.legend(handles=legend_items, loc="upper right", fontsize=8, framealpha=0.85)

# =========================
# Animation Update
# =========================
def update(frame):
    for _ in range(steps_per_frame):
        step()

    regime = classify_regime(Psi, Phi, S, T)

    hue = np.vectorize(REGIME_HUES.get)(regime)
    saturation = np.clip(S / 1.2, 0.2, 1.0)
    value = np.clip(T, 0.25, 1.0)

    hsv = np.zeros((N, N, 3))
    hsv[..., 0] = hue
    hsv[..., 1] = saturation
    hsv[..., 2] = value

    rgb = hsv_to_rgb(hsv)
    img.set_data(rgb)

    if frame % 10 == 0:
        log_writer.writerow({
            "frame": frame,
            "mean_entropy": float(S.mean()),
            "mean_trust": float(T.mean()),
            "regime_chaotic": int(np.sum(regime == CHAOTIC)),
            "regime_integrator": int(np.sum(regime == INTEGRATOR)),
            "regime_resonator": int(np.sum(regime == RESONATOR)),
            "regime_bistable": int(np.sum(regime == BISTABLE)),
            "regime_coherent": int(np.sum(regime == COHERENT)),
        })
        log_file.flush()

    return [img]

ani = FuncAnimation(
    fig,
    update,
    interval=40,
    blit=True,
    cache_frame_data=False
)

plt.show()
log_file.close()