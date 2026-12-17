#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from dataclasses import dataclass, asdict
from itertools import product
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

# ──────────────────────────────────────────────────────────────────────────────
# Optional deps
# ──────────────────────────────────────────────────────────────────────────────

TORCH_AVAILABLE = False
torch = None
try:
    import torch  # type: ignore
    TORCH_AVAILABLE = True
except Exception:
    TORCH_AVAILABLE = False
    torch = None

MATPLOTLIB_AVAILABLE = False
try:
    import matplotlib.pyplot as plt  # type: ignore
    MATPLOTLIB_AVAILABLE = True
except Exception:
    MATPLOTLIB_AVAILABLE = False


# ──────────────────────────────────────────────────────────────────────────────
# Data structures
# ──────────────────────────────────────────────────────────────────────────────

@dataclass
class BackendInfo:
    name: str
    device: str
    torch_available: bool
    cuda_available: bool
    avx2_available: bool
    details: Dict[str, Any]


@dataclass
class EquationModel:
    agent_name: str
    basis_terms: List[str]
    coeffs_dE: np.ndarray
    coeffs_dT: np.ndarray
    equilibrium_entropy: float
    equilibrium_trust: float
    r2_dE: float
    r2_dT: float
    rmse_dE: float
    rmse_dT: float


@dataclass
class AnchorPoint:
    E_anchor: float
    T_anchor: float


@dataclass
class TriggerStats:
    trigger_mode: str
    triggered_count: int
    triggered_fraction: float
    avg_trigger_score: float
    trigger_threshold: float


@dataclass
class ContractionStats:
    pre_mean_radius: float
    post_mean_radius: float
    mean_contraction_ratio: float
    median_contraction_ratio: float
    max_contraction_ratio: float
    contraction_fraction: float
    strict_contraction_fraction: float


@dataclass
class EnergyStats:
    energy_name: str
    pre_mean_energy: float
    post_mean_energy: float
    mean_delta_energy: float
    median_delta_energy: float
    decrease_fraction: float


@dataclass
class HybridRegimeReport:
    regime_name: str
    control_values: Dict[str, float]
    anchor: AnchorPoint
    sample_count: int
    drift_steps: int
    dt: float
    trigger: TriggerStats
    contraction: ContractionStats
    energy: EnergyStats
    notes: List[str]


# ──────────────────────────────────────────────────────────────────────────────
# Backend detection
# ──────────────────────────────────────────────────────────────────────────────

def detect_avx2() -> bool:
    try:
        from numpy.core._multiarray_umath import __cpu_features__  # type: ignore
        return bool(__cpu_features__.get("AVX2", False))
    except Exception:
        return False


def select_backend(prefer_torch: bool = True) -> BackendInfo:
    avx2 = detect_avx2()
    details: Dict[str, Any] = {
        "python": sys.version.split()[0],
        "numpy": np.__version__,
    }

    if TORCH_AVAILABLE and prefer_torch:
        details["torch"] = getattr(torch, "__version__", "unknown")
        if torch.cuda.is_available():
            try:
                dev_name = torch.cuda.get_device_name(0)
            except Exception:
                dev_name = "cuda:0"
            details["cuda_device_name"] = dev_name
            return BackendInfo(
                name="torch_cuda",
                device="cuda",
                torch_available=True,
                cuda_available=True,
                avx2_available=avx2,
                details=details,
            )

        try:
            cpu_cap = torch.backends.cpu.get_cpu_capability()  # type: ignore
        except Exception:
            cpu_cap = "unknown"
        details["torch_cpu_capability"] = cpu_cap
        return BackendInfo(
            name="torch_cpu",
            device="cpu",
            torch_available=True,
            cuda_available=False,
            avx2_available=avx2,
            details=details,
        )

    return BackendInfo(
        name="numpy_cpu",
        device="cpu",
        torch_available=TORCH_AVAILABLE,
        cuda_available=False,
        avx2_available=avx2,
        details=details,
    )


# ──────────────────────────────────────────────────────────────────────────────
# Array abstraction
# ──────────────────────────────────────────────────────────────────────────────

class ArrayOps:
    def __init__(self, backend: BackendInfo):
        self.backend = backend
        self.use_torch = backend.name in ("torch_cuda", "torch_cpu") and TORCH_AVAILABLE

    def array(self, x: np.ndarray):
        if self.use_torch:
            return torch.as_tensor(x, dtype=torch.float64, device=self.backend.device)
        return np.asarray(x, dtype=np.float64)

    def to_numpy(self, x):
        if self.use_torch:
            return x.detach().cpu().numpy()
        return np.asarray(x)

    def stack(self, xs: List[Any], axis=0):
        if self.use_torch:
            return torch.stack(xs, dim=axis)
        return np.stack(xs, axis=axis)


# ──────────────────────────────────────────────────────────────────────────────
# IO helpers
# ──────────────────────────────────────────────────────────────────────────────

def load_equation_summary(path: Path, agent_name: str) -> EquationModel:
    with path.open("r", encoding="utf-8") as f:
        obj = json.load(f)

    models = obj.get("models", {})
    if agent_name not in models:
        raise KeyError(f"Agent '{agent_name}' not found in summary file.")

    m = models[agent_name]
    return EquationModel(
        agent_name=m["agent_name"],
        basis_terms=list(m["basis_terms"]),
        coeffs_dE=np.asarray(m["coeffs_dE"], dtype=np.float64),
        coeffs_dT=np.asarray(m["coeffs_dT"], dtype=np.float64),
        equilibrium_entropy=float(m["equilibrium_entropy"]),
        equilibrium_trust=float(m["equilibrium_trust"]),
        r2_dE=float(m["r2_dE"]),
        r2_dT=float(m["r2_dT"]),
        rmse_dE=float(m["rmse_dE"]),
        rmse_dT=float(m["rmse_dT"]),
    )


def save_csv(path: Path, columns: Dict[str, np.ndarray]) -> None:
    keys = list(columns.keys())
    n = len(next(iter(columns.values()))) if columns else 0
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(keys)
        for i in range(n):
            writer.writerow([columns[k][i] for k in keys])


# ──────────────────────────────────────────────────────────────────────────────
# Model evaluation
# ──────────────────────────────────────────────────────────────────────────────

def evaluate_equation_model(
    model: EquationModel,
    e: np.ndarray,
    t: np.ndarray,
    reward: float,
    reseal: float,
    ambiguity: float,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Basis order:
        1, e, t, e^2, e*t, t^2, reward, reseal, ambiguity
    """
    basis = np.column_stack([
        np.ones_like(e),
        e,
        t,
        e ** 2,
        e * t,
        t ** 2,
        np.full_like(e, reward),
        np.full_like(e, reseal),
        np.full_like(e, ambiguity),
    ])
    dE = basis @ model.coeffs_dE
    dT = basis @ model.coeffs_dT
    return dE, dT


def analytical_jacobian_from_model(
    model: EquationModel,
    e0: float,
    t0: float,
) -> np.ndarray:
    a = model.coeffs_dE
    b = model.coeffs_dT

    dE_de = a[1] + 2.0 * a[3] * e0 + a[4] * t0
    dE_dt = a[2] + a[4] * e0 + 2.0 * a[5] * t0

    dT_de = b[1] + 2.0 * b[3] * e0 + b[4] * t0
    dT_dt = b[2] + b[4] * e0 + 2.0 * b[5] * t0

    return np.array([[dE_de, dE_dt], [dT_de, dT_dt]], dtype=np.float64)


# ──────────────────────────────────────────────────────────────────────────────
# Geometry / energy / grid
# ──────────────────────────────────────────────────────────────────────────────

def generate_local_grid(
    E_star: float,
    T_star: float,
    radius_E: float,
    radius_T: float,
    grid_n: int,
) -> Tuple[np.ndarray, np.ndarray]:
    E_vals = np.linspace(E_star - radius_E, E_star + radius_E, grid_n)
    T_vals = np.linspace(T_star - radius_T, T_star + radius_T, grid_n)
    EE, TT = np.meshgrid(E_vals, T_vals, indexing="xy")
    return EE.ravel(), TT.ravel()


def radius_from_anchor(E: np.ndarray, T: np.ndarray, E0: float, T0: float) -> np.ndarray:
    return np.sqrt((E - E0) ** 2 + (T - T0) ** 2)


def weighted_energy(
    E: np.ndarray,
    T: np.ndarray,
    E0: float,
    T0: float,
    wE: float,
    wT: float,
) -> np.ndarray:
    return wE * (E - E0) ** 2 + wT * (T - T0) ** 2


# ──────────────────────────────────────────────────────────────────────────────
# Drift / trigger / reset
# ──────────────────────────────────────────────────────────────────────────────

def simulate_drift_steps(
    model: EquationModel,
    E: np.ndarray,
    T: np.ndarray,
    E_anchor: float,
    T_anchor: float,
    reward: float,
    reseal: float,
    ambiguity: float,
    dt: float,
    drift_steps: int,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Explicit Euler drift simulation.
    Keeps evaluation in anchor coordinates because the fitted model is anchored there.
    """
    E_cur = E.copy()
    T_cur = T.copy()

    dE_last = np.zeros_like(E_cur)
    dT_last = np.zeros_like(T_cur)

    for _ in range(drift_steps):
        e = E_cur - E_anchor
        t = T_cur - T_anchor
        dE_last, dT_last = evaluate_equation_model(
            model=model,
            e=e,
            t=t,
            reward=reward,
            reseal=reseal,
            ambiguity=ambiguity,
        )
        E_cur = E_cur + dt * dE_last
        T_cur = T_cur + dt * dT_last

    return E_cur, T_cur, dE_last, dT_last


def compute_trigger_score(
    E: np.ndarray,
    T: np.ndarray,
    E_anchor: float,
    T_anchor: float,
    dE: np.ndarray,
    dT: np.ndarray,
    trigger_mode: str,
    w_radius: float,
    w_flow: float,
) -> np.ndarray:
    r = radius_from_anchor(E, T, E_anchor, T_anchor)
    flow = np.sqrt(dE ** 2 + dT ** 2)

    if trigger_mode == "radius":
        return r
    if trigger_mode == "flow":
        return flow
    if trigger_mode == "hybrid_score":
        return w_radius * r + w_flow * flow

    raise ValueError(f"Unsupported trigger_mode: {trigger_mode}")


def apply_reseal_reset(
    E: np.ndarray,
    T: np.ndarray,
    trigger_mask: np.ndarray,
    E_anchor: float,
    T_anchor: float,
    reset_gain_E: float,
    reset_gain_T: float,
    cross_couple_ET: float,
    cross_couple_TE: float,
    trust_floor: Optional[float],
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Reset map:
      x+ = anchor + R (x - anchor)
    with optional cross coupling and trust floor.
    """
    E_post = E.copy()
    T_post = T.copy()

    e = E - E_anchor
    t = T - T_anchor

    e_post = reset_gain_E * e + cross_couple_ET * t
    t_post = cross_couple_TE * e + reset_gain_T * t

    E_post[trigger_mask] = E_anchor + e_post[trigger_mask]
    T_post[trigger_mask] = T_anchor + t_post[trigger_mask]

    if trust_floor is not None:
        T_post = np.maximum(T_post, trust_floor)

    return E_post, T_post


# ──────────────────────────────────────────────────────────────────────────────
# Core hybrid analysis
# ──────────────────────────────────────────────────────────────────────────────

def analyze_hybrid_regime(
    model: EquationModel,
    backend: BackendInfo,
    output_dir: Path,
    regime_name: str,
    controls: Dict[str, float],
    radius_E: float,
    radius_T: float,
    grid_n: int,
    dt: float,
    drift_steps: int,
    trigger_mode: str,
    trigger_threshold: float,
    trigger_w_radius: float,
    trigger_w_flow: float,
    reset_gain_E: float,
    reset_gain_T: float,
    cross_couple_ET: float,
    cross_couple_TE: float,
    trust_floor: Optional[float],
    energy_wE: float,
    energy_wT: float,
    export_local_basin_only: bool,
    basin_contraction_threshold: float,
    save_plots: bool,
) -> HybridRegimeReport:
    notes: List[str] = []

    E_anchor = float(model.equilibrium_entropy)
    T_anchor = float(model.equilibrium_trust)

    # Anchor-first grid
    E0, T0 = generate_local_grid(
        E_star=E_anchor,
        T_star=T_anchor,
        radius_E=radius_E,
        radius_T=radius_T,
        grid_n=grid_n,
    )

    # For hybrid interpretation, reseal is an event/regime label.
    # We do not treat it as a smooth root-search control here.
    reward = float(controls["reward"])
    reseal = float(controls["reseal"])
    ambiguity = float(controls["ambiguity"])

    E_drift, T_drift, dE_last, dT_last = simulate_drift_steps(
        model=model,
        E=E0,
        T=T0,
        E_anchor=E_anchor,
        T_anchor=T_anchor,
        reward=reward,
        reseal=reseal,
        ambiguity=ambiguity,
        dt=dt,
        drift_steps=drift_steps,
    )

    trigger_score = compute_trigger_score(
        E=E_drift,
        T=T_drift,
        E_anchor=E_anchor,
        T_anchor=T_anchor,
        dE=dE_last,
        dT=dT_last,
        trigger_mode=trigger_mode,
        w_radius=trigger_w_radius,
        w_flow=trigger_w_flow,
    )
    trigger_mask = trigger_score >= trigger_threshold

    E_post, T_post = apply_reseal_reset(
        E=E_drift,
        T=T_drift,
        trigger_mask=trigger_mask,
        E_anchor=E_anchor,
        T_anchor=T_anchor,
        reset_gain_E=reset_gain_E,
        reset_gain_T=reset_gain_T,
        cross_couple_ET=cross_couple_ET,
        cross_couple_TE=cross_couple_TE,
        trust_floor=trust_floor,
    )

    r_pre = radius_from_anchor(E_drift, T_drift, E_anchor, T_anchor)
    r_post = radius_from_anchor(E_post, T_post, E_anchor, T_anchor)

    eps = 1e-12
    ratio = r_post / np.maximum(r_pre, eps)

    energy_pre = weighted_energy(E_drift, T_drift, E_anchor, T_anchor, energy_wE, energy_wT)
    energy_post = weighted_energy(E_post, T_post, E_anchor, T_anchor, energy_wE, energy_wT)
    delta_energy = energy_post - energy_pre

    contraction_fraction = float(np.mean(r_post <= r_pre + 1e-12))
    strict_contraction_fraction = float(np.mean(r_post < r_pre - 1e-12))
    decrease_fraction = float(np.mean(delta_energy <= 0.0))

    # Local basin export mask
    if export_local_basin_only:
        basin_mask = ratio <= basin_contraction_threshold
    else:
        basin_mask = np.ones_like(ratio, dtype=bool)

    safe = regime_name.replace("|", "__").replace("=", "_").replace(" ", "_")

    diagnostics = {
        "E_init": E0,
        "T_init": T0,
        "E_drift": E_drift,
        "T_drift": T_drift,
        "E_post": E_post,
        "T_post": T_post,
        "r_pre": r_pre,
        "r_post": r_post,
        "contraction_ratio": ratio,
        "energy_pre": energy_pre,
        "energy_post": energy_post,
        "delta_energy": delta_energy,
        "trigger_score": trigger_score,
        "triggered": trigger_mask.astype(int),
        "in_local_basin": basin_mask.astype(int),
        "reward": np.full(len(E0), reward),
        "reseal": np.full(len(E0), reseal),
        "ambiguity": np.full(len(E0), ambiguity),
    }
    save_csv(output_dir / f"{safe}_hybrid_diagnostics.csv", diagnostics)
    save_csv(
        output_dir / f"{safe}_local_basin.csv",
        {k: v[basin_mask] for k, v in diagnostics.items()},
    )

    if save_plots and MATPLOTLIB_AVAILABLE:
        plt.figure(figsize=(8, 6))
        plt.scatter(E_drift, T_drift, s=8, alpha=0.25, label="pre-reseal")
        plt.scatter(E_post, T_post, s=8, alpha=0.25, label="post-reseal")
        plt.scatter([E_anchor], [T_anchor], s=80, marker="x", label="anchor")
        plt.xlabel("E")
        plt.ylabel("T")
        plt.title(f"Hybrid drift/reset state cloud - {regime_name}")
        plt.legend()
        plt.tight_layout()
        plt.savefig(output_dir / f"{safe}_hybrid_cloud.png", dpi=150)
        plt.close()

        plt.figure(figsize=(8, 6))
        plt.hist(ratio, bins=80, alpha=0.75)
        plt.axvline(1.0, linestyle="--")
        plt.xlabel("post/pre radius ratio")
        plt.ylabel("count")
        plt.title(f"Cycle contraction ratios - {regime_name}")
        plt.tight_layout()
        plt.savefig(output_dir / f"{safe}_contraction_hist.png", dpi=150)
        plt.close()

        plt.figure(figsize=(8, 6))
        plt.hist(delta_energy, bins=80, alpha=0.75)
        plt.axvline(0.0, linestyle="--")
        plt.xlabel("Δ energy")
        plt.ylabel("count")
        plt.title(f"Energy change after reseal - {regime_name}")
        plt.tight_layout()
        plt.savefig(output_dir / f"{safe}_delta_energy_hist.png", dpi=150)
        plt.close()

    if reseal >= 0.5:
        notes.append("Reseal treated as hybrid/event regime label, not as a smooth equilibrium knob.")
    else:
        notes.append("Non-reseal regime analyzed as drift field with conditional event trigger available.")

    notes.append(
        f"Anchor-first hybrid analysis around ({E_anchor:.6f}, {T_anchor:.6f})."
    )
    notes.append(
        f"Model fit quality: R2(dE)={model.r2_dE:.6f}, R2(dT)={model.r2_dT:.6f}, "
        f"RMSE(dE)={model.rmse_dE:.6f}, RMSE(dT)={model.rmse_dT:.6f}."
    )

    trigger_stats = TriggerStats(
        trigger_mode=trigger_mode,
        triggered_count=int(np.sum(trigger_mask)),
        triggered_fraction=float(np.mean(trigger_mask)),
        avg_trigger_score=float(np.mean(trigger_score)),
        trigger_threshold=float(trigger_threshold),
    )

    contraction_stats = ContractionStats(
        pre_mean_radius=float(np.mean(r_pre)),
        post_mean_radius=float(np.mean(r_post)),
        mean_contraction_ratio=float(np.mean(ratio)),
        median_contraction_ratio=float(np.median(ratio)),
        max_contraction_ratio=float(np.max(ratio)),
        contraction_fraction=contraction_fraction,
        strict_contraction_fraction=strict_contraction_fraction,
    )

    energy_stats = EnergyStats(
        energy_name="weighted_radius_energy",
        pre_mean_energy=float(np.mean(energy_pre)),
        post_mean_energy=float(np.mean(energy_post)),
        mean_delta_energy=float(np.mean(delta_energy)),
        median_delta_energy=float(np.median(delta_energy)),
        decrease_fraction=decrease_fraction,
    )

    return HybridRegimeReport(
        regime_name=regime_name,
        control_values=controls,
        anchor=AnchorPoint(E_anchor=E_anchor, T_anchor=T_anchor),
        sample_count=len(E0),
        drift_steps=drift_steps,
        dt=dt,
        trigger=trigger_stats,
        contraction=contraction_stats,
        energy=energy_stats,
        notes=notes,
    )


def analyze_summary_hybrid(
    summary_path: Path,
    agent: str,
    backend: BackendInfo,
    output_dir: Path,
    radius_E: float,
    radius_T: float,
    grid_n: int,
    dt: float,
    drift_steps: int,
    trigger_mode: str,
    trigger_threshold: float,
    trigger_w_radius: float,
    trigger_w_flow: float,
    reset_gain_E: float,
    reset_gain_T: float,
    cross_couple_ET: float,
    cross_couple_TE: float,
    trust_floor: Optional[float],
    energy_wE: float,
    energy_wT: float,
    export_local_basin_only: bool,
    basin_contraction_threshold: float,
    save_plots: bool,
    sweep_controls: bool,
    reward: float,
    reseal: float,
    ambiguity: float,
) -> List[HybridRegimeReport]:
    model = load_equation_summary(summary_path, agent)

    if sweep_controls:
        regimes = [
            {"reward": r, "reseal": rs, "ambiguity": a}
            for r, rs, a in product([0.0, 1.0], repeat=3)
        ]
    else:
        regimes = [{
            "reward": float(reward),
            "reseal": float(reseal),
            "ambiguity": float(ambiguity),
        }]

    reports: List[HybridRegimeReport] = []
    for controls in regimes:
        regime_name = (
            f"{agent}|reward={controls['reward']:.0f}"
            f"|reseal={controls['reseal']:.0f}"
            f"|ambiguity={controls['ambiguity']:.0f}"
        )

        rep = analyze_hybrid_regime(
            model=model,
            backend=backend,
            output_dir=output_dir,
            regime_name=regime_name,
            controls=controls,
            radius_E=radius_E,
            radius_T=radius_T,
            grid_n=grid_n,
            dt=dt,
            drift_steps=drift_steps,
            trigger_mode=trigger_mode,
            trigger_threshold=trigger_threshold,
            trigger_w_radius=trigger_w_radius,
            trigger_w_flow=trigger_w_flow,
            reset_gain_E=reset_gain_E,
            reset_gain_T=reset_gain_T,
            cross_couple_ET=cross_couple_ET,
            cross_couple_TE=cross_couple_TE,
            trust_floor=trust_floor,
            energy_wE=energy_wE,
            energy_wT=energy_wT,
            export_local_basin_only=export_local_basin_only,
            basin_contraction_threshold=basin_contraction_threshold,
            save_plots=save_plots,
        )
        reports.append(rep)

    return reports


# ──────────────────────────────────────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="RHEA Hybrid Reseal Stability Harness v1")

    p.add_argument("--summary-json", type=str, default=None, help="flow_field_estimator_v2_summary.json")
    p.add_argument(
        "--agent",
        type=str,
        default="persistent_rhea_agent",
        choices=["baseline_agent", "persistent_rhea_agent", "rhea_agent"],
    )
    p.add_argument("--output-dir", type=str, default=r"C:\Users\south\source\repos\Demos\Logs\RHEA_Hybrid_Reseal_Stability_Harness_v1")

    p.add_argument("--radius-E", type=float, default=0.20)
    p.add_argument("--radius-T", type=float, default=0.20)
    p.add_argument("--grid-n", type=int, default=81)

    p.add_argument("--dt", type=float, default=0.10)
    p.add_argument("--drift-steps", type=int, default=5)

    p.add_argument("--trigger-mode", type=str, default="hybrid_score", choices=["radius", "flow", "hybrid_score"])
    p.add_argument("--trigger-threshold", type=float, default=0.08)
    p.add_argument("--trigger-w-radius", type=float, default=1.0)
    p.add_argument("--trigger-w-flow", type=float, default=0.5)

    p.add_argument("--reset-gain-E", type=float, default=0.45)
    p.add_argument("--reset-gain-T", type=float, default=0.35)
    p.add_argument("--cross-couple-ET", type=float, default=0.00)
    p.add_argument("--cross-couple-TE", type=float, default=0.00)
    p.add_argument("--trust-floor", type=float, default=None)

    p.add_argument("--energy-wE", type=float, default=1.0)
    p.add_argument("--energy-wT", type=float, default=1.0)

    p.add_argument("--export-local-basin-only", action="store_true")
    p.add_argument("--basin-contraction-threshold", type=float, default=0.95)

    p.add_argument("--reward", type=float, default=0.0)
    p.add_argument("--reseal", type=float, default=0.0)
    p.add_argument("--ambiguity", type=float, default=0.0)
    p.add_argument("--sweep-controls", action="store_true")

    p.add_argument("--no-plots", action="store_true")
    p.add_argument("--prefer-numpy", action="store_true")

    return p.parse_args()


def main() -> None:
    args = parse_args()
    t0 = time.time()

    if args.summary_json is None:
        summary_path = Path(
            r"C:\Users\south\source\repos\Demos\Logs\RHEA_Adversarial_Cognitive_Harness_v3\flow_field_estimator_v2\flow_field_estimator_v2_summary.json"
        )
    else:
        summary_path = Path(args.summary_json)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    backend = select_backend(prefer_torch=not args.prefer_numpy)

    reports = analyze_summary_hybrid(
        summary_path=summary_path,
        agent=args.agent,
        backend=backend,
        output_dir=output_dir,
        radius_E=args.radius_E,
        radius_T=args.radius_T,
        grid_n=args.grid_n,
        dt=args.dt,
        drift_steps=args.drift_steps,
        trigger_mode=args.trigger_mode,
        trigger_threshold=args.trigger_threshold,
        trigger_w_radius=args.trigger_w_radius,
        trigger_w_flow=args.trigger_w_flow,
        reset_gain_E=args.reset_gain_E,
        reset_gain_T=args.reset_gain_T,
        cross_couple_ET=args.cross_couple_ET,
        cross_couple_TE=args.cross_couple_TE,
        trust_floor=args.trust_floor,
        energy_wE=args.energy_wE,
        energy_wT=args.energy_wT,
        export_local_basin_only=args.export_local_basin_only,
        basin_contraction_threshold=args.basin_contraction_threshold,
        save_plots=not args.no_plots,
        sweep_controls=args.sweep_controls,
        reward=args.reward,
        reseal=args.reseal,
        ambiguity=args.ambiguity,
    )

    summary = {
        "mode": "hybrid_reseal_stability",
        "backend": asdict(backend),
        "args": vars(args),
        "summary_path_used": str(summary_path),
        "report_count": len(reports),
        "reports": [asdict(r) for r in reports],
        "elapsed_sec": time.time() - t0,
    }

    with (output_dir / "summary_report.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("=" * 90)
    print("RHEA_Hybrid_Reseal_Stability_Harness_v1")
    print("=" * 90)
    print("Mode:                 hybrid_reseal_stability")
    print(f"Backend:              {backend.name}")
    print(f"Device:               {backend.device}")
    print(f"Torch available:      {backend.torch_available}")
    print(f"CUDA available:       {backend.cuda_available}")
    print(f"AVX2 available:       {backend.avx2_available}")
    print(f"Summary path used:    {summary_path}")
    print(f"Output dir:           {output_dir}")
    print("-" * 90)

    for rep in reports:
        print(f"[Regime] {rep.regime_name}")
        print(f"  controls:           {rep.control_values}")
        print(f"  anchor:             ({rep.anchor.E_anchor:.6f}, {rep.anchor.T_anchor:.6f})")
        print(f"  samples:            {rep.sample_count}")
        print(f"  dt / steps:         {rep.dt:.4f} / {rep.drift_steps}")
        print(f"  trigger mode:       {rep.trigger.trigger_mode}")
        print(f"  triggered frac:     {rep.trigger.triggered_fraction:.6f}")
        print(f"  trigger mean:       {rep.trigger.avg_trigger_score:.6f}")
        print(f"  pre mean radius:    {rep.contraction.pre_mean_radius:.6f}")
        print(f"  post mean radius:   {rep.contraction.post_mean_radius:.6f}")
        print(f"  mean ratio:         {rep.contraction.mean_contraction_ratio:.6f}")
        print(f"  median ratio:       {rep.contraction.median_contraction_ratio:.6f}")
        print(f"  contraction frac:   {rep.contraction.contraction_fraction:.6f}")
        print(f"  strict contract:    {rep.contraction.strict_contraction_fraction:.6f}")
        print(f"  mean Δenergy:       {rep.energy.mean_delta_energy:.6f}")
        print(f"  energy decrease:    {rep.energy.decrease_fraction:.6f}")
        if rep.notes:
            print(f"  notes:              {' | '.join(rep.notes)}")
        print("-" * 90)

    print(f"Elapsed: {time.time() - t0:.3f} sec")


if __name__ == "__main__":
    main()
