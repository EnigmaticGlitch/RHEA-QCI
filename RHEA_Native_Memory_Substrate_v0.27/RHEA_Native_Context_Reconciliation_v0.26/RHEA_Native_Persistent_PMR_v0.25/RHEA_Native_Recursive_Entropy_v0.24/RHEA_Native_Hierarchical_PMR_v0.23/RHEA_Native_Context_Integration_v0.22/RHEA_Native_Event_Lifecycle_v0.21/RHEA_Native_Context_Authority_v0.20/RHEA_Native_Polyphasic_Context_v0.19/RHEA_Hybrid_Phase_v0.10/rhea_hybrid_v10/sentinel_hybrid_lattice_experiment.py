# -*- coding: utf-8 -*-
# ╔══════════════════════════════════════════════════════════════════════════════════════╗
# ⌬ ZADEIAN-RHEA Sentinel v5.0 — Hybrid Lattice Experiment (Entropy→Perception, Trust→Sentinel)
# ⌬ File: sentinel_hybrid_lattice_experiment.py
# ⌬ Drop into Sentinel ROOT: C:\Users\south\Documents\Theories\RHEA-UCM_v5.0-3
# ╚══════════════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import time
import math
import csv
import json
import logging
from datetime import datetime

import numpy as np

# Optional Torch (CUDA acceleration for lattice math only; falls back cleanly)
try:
    import torch
except Exception:
    torch = None

# ──────────────────────────────────────────────────────────────────────────────
# Sentinel-native imports (DO NOT EDIT SENTINEL FILES)
# ──────────────────────────────────────────────────────────────────────────────
from rhea_ucm.utils.core.system_relativity import get_latest_system_constants
from rhea_ucm.utils.core.quantum_memory_fabric import QuantumMemoryFabric
from rhea_ucm.utils.core.recursive_behavior_engine import RecursiveBehaviorEngine

# ──────────────────────────────────────────────────────────────────────────────
# Paths
# ──────────────────────────────────────────────────────────────────────────────
if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DEFAULT_LOGS_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(DEFAULT_LOGS_DIR, exist_ok=True)

# ──────────────────────────────────────────────────────────────────────────────
# Logging
# ──────────────────────────────────────────────────────────────────────────────
def setup_logger(log_dir: str) -> logging.Logger:
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, "sentinel_hybrid_lattice_experiment.log")

    logger = logging.getLogger("sentinel_hybrid_lattice")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    fmt = logging.Formatter("%(asctime)s :: [%(levelname)s] %(message)s", "%H:%M:%S")

    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    logger.addHandler(sh)

    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    return logger

# ──────────────────────────────────────────────────────────────────────────────
# Utilities
# ──────────────────────────────────────────────────────────────────────────────
def laplacian_np(X: np.ndarray) -> np.ndarray:
    return (
        np.roll(X, 1, 0) + np.roll(X, -1, 0) +
        np.roll(X, 1, 1) + np.roll(X, -1, 1) -
        4.0 * X
    )

def laplacian_torch(X: "torch.Tensor") -> "torch.Tensor":
    return (
        torch.roll(X, 1, 0) + torch.roll(X, -1, 0) +
        torch.roll(X, 1, 1) + torch.roll(X, -1, 1) -
        4.0 * X
    )

def shannon_entropy_from_hist(x_flat: np.ndarray, bins: int = 64) -> float:
    hist = np.histogram(x_flat, bins=bins, density=True)[0]
    hist = hist[hist > 0]
    return float(-np.sum(hist * np.log(hist + 1e-12)))

def safe_clip(x, lo, hi):
    return np.minimum(np.maximum(x, lo), hi)

# ──────────────────────────────────────────────────────────────────────────────
# Hybrid Experiment
# ──────────────────────────────────────────────────────────────────────────────
class SentinelHybridLatticeExperiment:
    """
    Lattice evolves Ψ, Φ, S.
    Sentinel governs Trust via RecursiveBehaviorEngine.
    Entropy drives perception injection; Trust feeds back as a stabilizing gain field.
    """

    def __init__(
        self,
        N: int = 120,
        dt: float = 0.04,
        frames: int = 250,
        steps_per_frame: int = 3,
        seed: int = 2,
        outdir: str = DEFAULT_LOGS_DIR,
        use_torch: bool = True,
        device: str = "auto",
    ):
        self.N = int(N)
        self.dt = float(dt)
        self.frames = int(frames)
        self.steps_per_frame = int(steps_per_frame)
        self.seed = int(seed)
        self.outdir = outdir
        os.makedirs(self.outdir, exist_ok=True)

        # Polyphasic dynamics params (kept stable; trust acts as a gain, not a rewrite)
        self.a, self.b, self.c = 1.2, 1.0, 0.9
        self.epsilon = 0.04
        self.eta = 0.15
        self.lambda_S = 0.08

        # Trust feedback mapping (Sentinel trust → lattice stabilization)
        self.trust_gain = 0.35        # how strongly trust counteracts entropy forcing
        self.diffusion_gain = 0.35    # base diffusion
        self.entropy_inject = 0.15    # base entropy forcing term

        # RNG init
        np.random.seed(self.seed)

        # State
        self.Psi_np = 0.3 * np.random.randn(self.N, self.N).astype(np.float32)
        self.Phi_np = np.zeros((self.N, self.N), dtype=np.float32)
        self.S_np = np.abs(0.2 * np.random.randn(self.N, self.N)).astype(np.float32)

        # Sentinel components (IMPORTANT: match true signatures)
        self.memory = QuantumMemoryFabric()                 # <-- no label kwarg
        self.behavior = RecursiveBehaviorEngine()           # <-- only maxlen optional

        # Runtime relativity constants
        self.constants = get_latest_system_constants()

        # Torch handling
        self.torch_ok = False
        self.device = "cpu"
        if use_torch and torch is not None:
            if device == "auto":
                self.device = "cuda" if torch.cuda.is_available() else "cpu"
            else:
                self.device = device
            try:
                self.Psi = torch.tensor(self.Psi_np, device=self.device)
                self.Phi = torch.tensor(self.Phi_np, device=self.device)
                self.S = torch.tensor(self.S_np, device=self.device)
                self.torch_ok = True
            except Exception:
                self.torch_ok = False
                self.device = "cpu"

        self.run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.csv_path = os.path.join(self.outdir, f"sentinel_hybrid_lattice_{self.run_id}.csv")
        self.meta_path = os.path.join(self.outdir, f"sentinel_hybrid_lattice_{self.run_id}.json")

    def lattice_step(self, trust_scalar: float):
        """
        One lattice integration step.
        Trust scalar (Sentinel) feeds back by attenuating entropy injection and strengthening diffusion.
        """
        dt = self.dt
        trust_scalar = float(safe_clip(trust_scalar, 0.0, 1.0))
        trust_stabilizer = 1.0 + self.trust_gain * trust_scalar

        if self.torch_ok:
            # Delta
            Delta = self.Psi - self.Phi

            # Entropy forcing with trust attenuation
            S_dot = self.eta * torch.abs(laplacian_torch(self.Psi)) - self.lambda_S * self.S
            self.S = self.S + dt * S_dot
            self.S = torch.clamp(self.S, 0.0, 2.0)

            # Fast perceptual phase
            Psi_dot = self.a * self.Psi - self.b * (self.Psi ** 3) - self.c * self.Phi
            Psi_dot = Psi_dot + (self.diffusion_gain * trust_stabilizer) * laplacian_torch(self.Psi)
            Psi_dot = Psi_dot + (self.entropy_inject / trust_stabilizer) * torch.tanh(self.S)
            self.Psi = self.Psi + dt * Psi_dot

            # Slow recovery
            self.Phi = self.Phi + dt * self.epsilon * (self.Psi - self.Phi)

        else:
            Psi = self.Psi_np
            Phi = self.Phi_np
            S = self.S_np

            Delta = Psi - Phi

            S_dot = self.eta * np.abs(laplacian_np(Psi)) - self.lambda_S * S
            S = S + dt * S_dot
            S = safe_clip(S, 0.0, 2.0)

            Psi_dot = self.a * Psi - self.b * (Psi ** 3) - self.c * Phi
            Psi_dot = Psi_dot + (self.diffusion_gain * trust_stabilizer) * laplacian_np(Psi)
            Psi_dot = Psi_dot + (self.entropy_inject / trust_stabilizer) * np.tanh(S)
            Psi = Psi + dt * Psi_dot

            Phi = Phi + dt * self.epsilon * (Psi - Phi)

            self.Psi_np, self.Phi_np, self.S_np = Psi, Phi, S

    def observe_means(self):
        """Return scalar perception summaries for Sentinel injection."""
        if self.torch_ok:
            Psi = self.Psi.detach().float().cpu().numpy()
            Phi = self.Phi.detach().float().cpu().numpy()
            S = self.S.detach().float().cpu().numpy()
        else:
            Psi, Phi, S = self.Psi_np, self.Phi_np, self.S_np

        psi_mean = float(np.mean(Psi))
        phi_mean = float(np.mean(Phi))

        # Entropy measured over Ψ distribution (information-theoretic operational entropy)
        ent = shannon_entropy_from_hist(Psi.flatten(), bins=64)

        # A second entropy proxy that captures spatial volatility (optional but useful)
        grad_proxy = float(np.mean(np.abs(laplacian_np(Psi))))

        return psi_mean, phi_mean, ent, grad_proxy

    def sentinel_inject(self, psi_mean: float, phi_mean: float):
        """
        Inject scalar signals into Sentinel behavior engine.
        Returns trust, drift, feedback using Sentinel’s own internal computation.
        """
        self.behavior.inject_signal(psi_mean, phi_mean)
        trust_vec = self.behavior.get_trust_vector()
        drift_vec = self.behavior.get_entropy_drift()
        fb_vec = self.behavior.get_energy_feedback()

        trust = float(trust_vec[-1]) if trust_vec else 0.5
        drift = float(drift_vec[-1]) if drift_vec else 0.0
        fb = float(fb_vec[-1]) if fb_vec else 0.0
        return trust, drift, fb

    def secure_store_snapshot(self, frame: int, psi_mean: float, phi_mean: float, ent: float, trust: float):
        """
        Store a compact state snapshot into QuantumMemoryFabric.
        Uses QMF.encrypt_in_use(payload: bytes) -> (ciphertext, ref_key)
        """
        payload = {
            "frame": int(frame),
            "psi_mean": float(psi_mean),
            "phi_mean": float(phi_mean),
            "entropy": float(ent),
            "trust": float(trust),
            "ts": time.time(),
        }
        blob = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        try:
            ciphertext, ref_key = self.memory.encrypt_in_use(blob)
            # We do NOT assume anything else about QMF storage internals.
            # We just keep a local handle for auditability.
            return True, len(ciphertext), len(ref_key)
        except Exception:
            return False, 0, 0

    def write_meta(self):
        meta = {
            "run_id": self.run_id,
            "N": self.N,
            "dt": self.dt,
            "frames": self.frames,
            "steps_per_frame": self.steps_per_frame,
            "seed": self.seed,
            "torch_ok": self.torch_ok,
            "device": self.device,
            "system_constants": self.constants,
        }
        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)

    def run(self, logger: logging.Logger):
        logger.info("[🧠] (HYBRID) Initializing Sentinel Hybrid Lattice Experiment")
        logger.info(f"[⚙️] Torch: {'ON' if self.torch_ok else 'OFF'}  Device: {self.device}")
        logger.info(f"[🗂️] CSV: {self.csv_path}")
        self.write_meta()

        headers = [
            "frame",
            "t_seconds",
            "psi_mean",
            "phi_mean",
            "entropy_shannon",
            "entropy_grad_proxy",
            "sentinel_trust",
            "sentinel_entropy_drift",
            "sentinel_energy_feedback",
            "qmf_store_ok",
            "qmf_cipher_len",
            "qmf_refkey_len",
        ]

        t0 = time.perf_counter()
        with open(self.csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(headers)

            trust = 0.5  # bootstrap
            for frame in range(self.frames):
                # inner integration
                for _ in range(self.steps_per_frame):
                    self.lattice_step(trust)

                psi_mean, phi_mean, ent, grad_proxy = self.observe_means()

                # Sentinel governs trust (from lattice perception summary)
                trust, drift, fb = self.sentinel_inject(psi_mean, phi_mean)

                # QMF snapshot
                ok, clen, rlen = self.secure_store_snapshot(frame, psi_mean, phi_mean, ent, trust)

                t_now = time.perf_counter() - t0
                w.writerow([frame, f"{t_now:.6f}", psi_mean, phi_mean, ent, grad_proxy, trust, drift, fb, int(ok), clen, rlen])

                if frame % max(1, self.frames // 10) == 0:
                    logger.info(f"[FRAME {frame:04d}] S={ent:.4f}  ∇S~={grad_proxy:.4f}  T={trust:.4f}  ΔS={drift:.4f}  ε={fb:.4f}")

        logger.info("[OK] Run complete.")
        logger.info(f"[OK] Saved meta: {self.meta_path}")
        logger.info(f"[OK] Saved csv:  {self.csv_path}")

# ──────────────────────────────────────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────────────────────────────────────
def parse_args(argv):
    # ultra-light parsing (no argparse dependency)
    args = {
        "N": 120,
        "dt": 0.04,
        "frames": 250,
        "steps_per_frame": 3,
        "seed": 2,
        "outdir": DEFAULT_LOGS_DIR,
        "use_torch": True,
        "device": "auto",
    }
    i = 1
    while i < len(argv):
        k = argv[i].strip()
        v = argv[i + 1] if i + 1 < len(argv) else None
        if k == "--N":
            args["N"] = int(v)
        elif k == "--dt":
            args["dt"] = float(v)
        elif k == "--frames":
            args["frames"] = int(v)
        elif k == "--steps":
            args["steps_per_frame"] = int(v)
        elif k == "--seed":
            args["seed"] = int(v)
        elif k == "--outdir":
            args["outdir"] = str(v)
        elif k == "--no-torch":
            args["use_torch"] = False
        elif k == "--device":
            args["device"] = str(v)
        i += 2
    return args

if __name__ == "__main__":
    cfg = parse_args(sys.argv)
    log = setup_logger(cfg["outdir"])

    exp = SentinelHybridLatticeExperiment(
        N=cfg["N"],
        dt=cfg["dt"],
        frames=cfg["frames"],
        steps_per_frame=cfg["steps_per_frame"],
        seed=cfg["seed"],
        outdir=cfg["outdir"],
        use_torch=cfg["use_torch"],
        device=cfg["device"],
    )
    exp.run(log)