import os
import glob
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# CONFIG
# ============================================================
LOG_DIR = r"C:\Users\south\source\repos\S-Cybernetics\Logs"

# If you want to hardpoint a file, set CSV_PATH to it.
CSV_PATH = None  # e.g. r"C:\Users\south\source\repos\S-Cybernetics\Logs\polyphasic_log_1767540263.csv"

# ROM / regime knobs (tune as needed)
DT_FRAME = 1.0          # "one CSV row == one frame step" (coarse time)
EPS = 1e-9

# ============================================================
# LOAD LATEST CSV
# ============================================================
def load_latest_csv(log_dir: str, explicit_path: str = None) -> pd.DataFrame:
    if explicit_path and os.path.exists(explicit_path):
        path = explicit_path
    else:
        candidates = sorted(glob.glob(os.path.join(log_dir, "polyphasic_log_*.csv")))
        if not candidates:
            raise FileNotFoundError(f"No polyphasic_log_*.csv found in: {log_dir}")
        path = candidates[-1]

    df = pd.read_csv(path)
    df = df.sort_values("frame").reset_index(drop=True)

    # If duplicates (same frame logged multiple times), keep last
    df = df.drop_duplicates(subset=["frame"], keep="last").reset_index(drop=True)

    print(f"[INFO] Loaded: {path}")
    print(f"[INFO] Rows: {len(df)}  Frames: {df['frame'].nunique()}")
    return df, path

# ============================================================
# BASIC METRICS + REGIME FRACTIONS
# ============================================================
REGIME_COLS = [
    "regime_chaotic",
    "regime_integrator",
    "regime_resonator",
    "regime_bistable",
    "regime_coherent",
]

def add_regime_features(df: pd.DataFrame) -> pd.DataFrame:
    counts = df[REGIME_COLS].copy()
    total = counts.sum(axis=1).replace(0, np.nan)
    fracs = counts.div(total, axis=0).fillna(0.0)
    fracs.columns = [c.replace("regime_", "") + "_frac" for c in fracs.columns]

    df = df.copy()
    for c in fracs.columns:
        df[c] = fracs[c]

    df["dominant_regime"] = counts.idxmax(axis=1).str.replace("regime_", "", regex=False)

    # Stability proxy: higher trust and lower entropy is "more stable"
    df["stability_proxy"] = df["mean_trust"] / (df["mean_entropy"] + 0.05)

    # Change rates
    df["d_entropy"] = df["mean_entropy"].diff().fillna(0.0)
    df["d_trust"] = df["mean_trust"].diff().fillna(0.0)

    # "Regime churn" proxy: how fast the regime distribution changes
    frac_cols = [c for c in df.columns if c.endswith("_frac")]
    df["regime_churn_L1"] = df[frac_cols].diff().abs().sum(axis=1).fillna(0.0)

    return df

# ============================================================
# FORMAL REGIME TRANSITIONS (MATH)
# ============================================================
"""
Your lattice model is (per cell) effectively a fast-slow cubic system:

Psi_dot = a*Psi - b*Psi^3 - c*Phi + coupling + forcing(S)
Phi_dot = epsilon*(Psi - Phi)

For local regime typing, two tests are mechanically useful:

(1) Nullcline cubic shape (bistability potential):
    The Psi-nullcline as function of Psi is cubic; when parameters place the system on the S-shaped region,
    local bistability/hysteresis becomes possible.

(2) Linear stability around local fixed point (Psi*, Phi*):
    Jacobian J = [[∂Psi_dot/∂Psi, ∂Psi_dot/∂Phi],
                  [∂Phi_dot/∂Psi, ∂Phi_dot/∂Phi]]

    For the simplified fast-slow core (ignoring spatial coupling for classification):
      ∂Psi_dot/∂Psi = a - 3b*Psi*^2
      ∂Psi_dot/∂Phi = -c
      ∂Phi_dot/∂Psi = epsilon
      ∂Phi_dot/∂Phi = -epsilon

    Hopf-like boundary proxy:
      trace(J) = 0 and det(J) > 0  (with changing sign of trace)
    Saddle-node proxy:
      det(J) = 0  (rare in this simplified 2D form unless coupling/forcing changes effective derivatives)

In aggregate CSV we don’t have Psi*,Phi* distributions; so we compute *coarse proxies*:
  - "bistable dominance" ~ high bistable_frac
  - "resonator dominance" ~ high resonator_frac
  - "chaotic dominance" ~ high churn + high entropy
These are observables; the true mathematical boundary tests require per-cell or per-cluster Psi,Phi stats.
"""

# ============================================================
# REDUCED-ORDER MODELS (ROMs)
# ============================================================
def fit_mean_field_rom(df: pd.DataFrame):
    """
    Mean-field ROM treats the global averages as a 2D fast-slow system:
      x = mean(Psi), y = mean(Phi)
    But CSV doesn't contain mean(Psi) or mean(Phi), only mean_entropy, mean_trust, regime counts.
    So we build an empirical ROM on observed variables:

      E_{t+1} = E_t + dt*(k1*churn + k2*|dE| - k3*E + k4)
      T_{t+1} = T_t + dt*(m1*(T*) - m2*E - m3*|dT| + m4)

    Fit via least squares using df columns.
    """
    E = df["mean_entropy"].values
    T = df["mean_trust"].values
    churn = df["regime_churn_L1"].values
    dE = df["d_entropy"].values
    dT = df["d_trust"].values

    # Build regression for dE and dT
    # dE ≈ k1*churn + k2*|dE| + k3*E + k4
    # dT ≈ m1*(1) + m2*T + m3*E + m4*|dT|
    X_E = np.column_stack([churn, np.abs(dE), E, np.ones_like(E)])
    y_E = dE
    k, *_ = np.linalg.lstsq(X_E, y_E, rcond=None)

    X_T = np.column_stack([T, E, np.abs(dT), np.ones_like(T)])
    y_T = dT
    m, *_ = np.linalg.lstsq(X_T, y_T, rcond=None)

    return k, m

def simulate_mean_field_rom(E0, T0, k, m, steps=300, dt=1.0):
    """
    ROM simulation: predicts E(t),T(t) from a minimalist closure.
    """
    E = np.zeros(steps); T = np.zeros(steps)
    E[0] = E0; T[0] = T0
    prev_dE = 0.0
    prev_dT = 0.0

    # In ROM we need a churn surrogate; set it as function of E and T
    # (higher entropy + lower trust -> more churn)
    for t in range(1, steps):
        churn = np.clip(0.25*E[t-1] + 0.35*(1 - T[t-1]), 0.0, 2.0)

        dE = (k[0]*churn + k[1]*abs(prev_dE) + k[2]*E[t-1] + k[3]) * dt
        dT = (m[0]*T[t-1] + m[1]*E[t-1] + m[2]*abs(prev_dT) + m[3]) * dt

        E[t] = np.clip(E[t-1] + dE, 0.0, 3.0)
        T[t] = np.clip(T[t-1] + dT, 0.0, 1.0)

        prev_dE = dE
        prev_dT = dT

    return E, T

def build_cluster_agent_rom(df: pd.DataFrame, K=3):
    """
    Federated-cluster ROM:
      - Treat K macro-clusters (agents) whose weights come from regime fractions.
      - Each agent has (E_k, T_k) and coupling across agents.
    This is a *mechanical* stand-in for real cluster logging:
      later you replace weights with actual tracked cluster identities.
    """
    frac_cols = ["chaotic_frac", "integrator_frac", "resonator_frac", "bistable_frac", "coherent_frac"]
    # If some of these are missing due to earlier logging, fallback safely
    present = [c for c in frac_cols if c in df.columns]
    W = df[present].values  # [time, regimes_present]
    # compress regimes into K groups by simple projection
    # K=3 default:
    #   Agent0 = "stable" (coherent + integrator)
    #   Agent1 = "oscillatory" (resonator + bistable)
    #   Agent2 = "chaotic" (chaotic)
    def weight_map(row):
        # row is regimes_present order
        r = {name: row[i] for i, name in enumerate(present)}
        stable = r.get("coherent_frac", 0.0) + r.get("integrator_frac", 0.0)
        osc = r.get("resonator_frac", 0.0) + r.get("bistable_frac", 0.0)
        cha = r.get("chaotic_frac", 0.0)
        vec = np.array([stable, osc, cha], dtype=float)
        s = vec.sum() + EPS
        return vec / s

    weights = np.vstack([weight_map(W[t]) for t in range(W.shape[0])])

    # Initialize agents around observed global mean with spread
    E0 = df["mean_entropy"].iloc[0]
    T0 = df["mean_trust"].iloc[0]
    Ek = np.array([E0*0.7, E0*1.0, E0*1.3], dtype=float)
    Tk = np.array([min(1.0, T0*1.2), T0, max(0.0, T0*0.8)], dtype=float)

    # Coupling: trust voting + entropy diffusion
    # Ek <- Ek + sum_j C_E[k,j]*(Ej-Ek)
    # Tk <- Tk + sum_j C_T[k,j]*(Tj-Tk)
    C_E = np.array([
        [0.0, 0.03, 0.01],
        [0.03, 0.0, 0.02],
        [0.01, 0.02, 0.0],
    ])
    C_T = np.array([
        [0.0, 0.05, 0.02],
        [0.05, 0.0, 0.04],
        [0.02, 0.04, 0.0],
    ])

    # Local dynamics (simple but interpretable)
    # stable agent damps E and raises T; chaotic agent inflates E and drops T; osc sits in between
    params = {
        "stable":  {"kE": -0.08, "kT": +0.05},
        "osc":     {"kE": +0.02, "kT": -0.01},
        "chaotic": {"kE": +0.08, "kT": -0.05},
    }
    return weights, Ek, Tk, C_E, C_T, params

def simulate_cluster_agent_rom(weights, Ek, Tk, C_E, C_T, params, steps, dt=1.0):
    Ek_hist = np.zeros((steps, 3))
    Tk_hist = np.zeros((steps, 3))

    # Unpack
    kE = np.array([params["stable"]["kE"], params["osc"]["kE"], params["chaotic"]["kE"]])
    kT = np.array([params["stable"]["kT"], params["osc"]["kT"], params["chaotic"]["kT"]])

    for t in range(steps):
        Ek_hist[t] = Ek
        Tk_hist[t] = Tk

        # coupling (diffusive)
        dE_c = (C_E @ Ek - (C_E.sum(axis=1) * Ek))
        dT_c = (C_T @ Tk - (C_T.sum(axis=1) * Tk))

        # intrinsic drift
        Ek = Ek + dt*(kE + dE_c)
        Tk = Tk + dt*(kT + dT_c)

        Ek = np.clip(Ek, 0.0, 3.0)
        Tk = np.clip(Tk, 0.0, 1.0)

    # Global predicted from time-varying weights
    E_pred = (Ek_hist * weights[:steps]).sum(axis=1)
    T_pred = (Tk_hist * weights[:steps]).sum(axis=1)
    return Ek_hist, Tk_hist, E_pred, T_pred

# ============================================================
# PLOTTING
# ============================================================
def plot_csv(df: pd.DataFrame, out_prefix: str):
    frames = df["frame"].values
    E = df["mean_entropy"].values
    T = df["mean_trust"].values

    # --- Plot 1: Entropy + Trust ---
    plt.figure(figsize=(10, 4))
    plt.plot(frames, E, label="Mean Entropy")
    plt.plot(frames, T, label="Mean Trust")
    plt.title("Polyphasic Lattice — Global Observables")
    plt.xlabel("Frame")
    plt.ylabel("Value")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_prefix + "_entropy_trust.png", dpi=160)
    plt.close()

    # --- Plot 2: Regime Fractions ---
    frac_cols = [c for c in df.columns if c.endswith("_frac")]
    plt.figure(figsize=(10, 5))
    for c in frac_cols:
        plt.plot(frames, df[c].values, label=c.replace("_frac", ""))
    plt.title("Regime Fractions Over Time")
    plt.xlabel("Frame")
    plt.ylabel("Fraction")
    plt.legend(ncol=3, fontsize=8)
    plt.tight_layout()
    plt.savefig(out_prefix + "_regime_fracs.png", dpi=160)
    plt.close()

    # --- Plot 3: Churn + Stability Proxy ---
    plt.figure(figsize=(10, 4))
    plt.plot(frames, df["regime_churn_L1"].values, label="Regime Churn (L1)")
    plt.plot(frames, df["stability_proxy"].values, label="Stability Proxy = T/(E+0.05)")
    plt.title("Churn vs Stability")
    plt.xlabel("Frame")
    plt.ylabel("Proxy")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_prefix + "_churn_stability.png", dpi=160)
    plt.close()

def print_quantitative_summary(df: pd.DataFrame):
    E = df["mean_entropy"].values
    T = df["mean_trust"].values

    corr = np.corrcoef(E, T)[0, 1]
    print("\n=== Quantitative Summary ===")
    print(f"Frames: {len(df)}")
    print(f"Mean Entropy: {E.mean():.4f}  (min {E.min():.4f}, max {E.max():.4f})")
    print(f"Mean Trust:   {T.mean():.4f}  (min {T.min():.4f}, max {T.max():.4f})")
    print(f"Corr(E, T):   {corr:.4f}  (negative expected if trust suppresses entropy)")

    frac_cols = [c for c in df.columns if c.endswith("_frac")]
    if frac_cols:
        avg_fracs = df[frac_cols].mean().sort_values(ascending=False)
        print("\nAverage Regime Fractions:")
        for k, v in avg_fracs.items():
            print(f"  {k.replace('_frac',''):>10s}: {v:.3f}")

    print(f"\nMean regime churn (L1): {df['regime_churn_L1'].mean():.4f}")
    print(f"Max  regime churn (L1): {df['regime_churn_L1'].max():.4f}")
    print(f"Mean stability proxy:   {df['stability_proxy'].mean():.4f}")

# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    df, path = load_latest_csv(LOG_DIR, CSV_PATH)
    df = add_regime_features(df)

    base = os.path.splitext(os.path.basename(path))[0]
    out_prefix = os.path.join(LOG_DIR, base)

    plot_csv(df, out_prefix)
    print_quantitative_summary(df)

    # -------------------------
    # MEAN-FIELD ROM FIT + SIM
    # -------------------------
    k, m = fit_mean_field_rom(df)
    print("\n=== Mean-field ROM Fit ===")
    print("dE ≈ k1*churn + k2*|dE| + k3*E + k4")
    print("k =", k)
    print("dT ≈ m1*T + m2*E + m3*|dT| + m4")
    print("m =", m)

    steps = len(df)
    E0 = df["mean_entropy"].iloc[0]
    T0 = df["mean_trust"].iloc[0]
    E_rom, T_rom = simulate_mean_field_rom(E0, T0, k, m, steps=steps, dt=DT_FRAME)

    # Plot ROM vs observed
    frames = df["frame"].values
    plt.figure(figsize=(10, 4))
    plt.plot(frames, df["mean_entropy"].values, label="Observed Entropy")
    plt.plot(frames, E_rom, label="ROM Entropy")
    plt.title("Mean-field ROM vs Observed — Entropy")
    plt.xlabel("Frame")
    plt.ylabel("Entropy")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_prefix + "_rom_entropy.png", dpi=160)
    plt.close()

    plt.figure(figsize=(10, 4))
    plt.plot(frames, df["mean_trust"].values, label="Observed Trust")
    plt.plot(frames, T_rom, label="ROM Trust")
    plt.title("Mean-field ROM vs Observed — Trust")
    plt.xlabel("Frame")
    plt.ylabel("Trust")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_prefix + "_rom_trust.png", dpi=160)
    plt.close()

    # -------------------------
    # CLUSTER-AGENT ROM
    # -------------------------
    weights, Ek, Tk, C_E, C_T, params = build_cluster_agent_rom(df, K=3)
    Ek_hist, Tk_hist, E_pred, T_pred = simulate_cluster_agent_rom(
        weights=weights,
        Ek=Ek,
        Tk=Tk,
        C_E=C_E,
        C_T=C_T,
        params=params,
        steps=len(df),
        dt=DT_FRAME,
    )

    plt.figure(figsize=(10, 4))
    plt.plot(frames, df["mean_entropy"].values, label="Observed Entropy")
    plt.plot(frames, E_pred, label="Cluster-ROM Entropy Pred")
    plt.title("Cluster-Agent ROM vs Observed — Entropy")
    plt.xlabel("Frame")
    plt.ylabel("Entropy")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_prefix + "_cluster_rom_entropy.png", dpi=160)
    plt.close()

    plt.figure(figsize=(10, 4))
    plt.plot(frames, df["mean_trust"].values, label="Observed Trust")
    plt.plot(frames, T_pred, label="Cluster-ROM Trust Pred")
    plt.title("Cluster-Agent ROM vs Observed — Trust")
    plt.xlabel("Frame")
    plt.ylabel("Trust")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_prefix + "_cluster_rom_trust.png", dpi=160)
    plt.close()

    # Also plot agent trajectories
    plt.figure(figsize=(10, 4))
    plt.plot(frames, Ek_hist[:, 0], label="E_stable")
    plt.plot(frames, Ek_hist[:, 1], label="E_osc")
    plt.plot(frames, Ek_hist[:, 2], label="E_chaotic")
    plt.title("Cluster-Agent ROM — Entropy States per Agent")
    plt.xlabel("Frame")
    plt.ylabel("Entropy")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_prefix + "_cluster_agents_entropy.png", dpi=160)
    plt.close()

    plt.figure(figsize=(10, 4))
    plt.plot(frames, Tk_hist[:, 0], label="T_stable")
    plt.plot(frames, Tk_hist[:, 1], label="T_osc")
    plt.plot(frames, Tk_hist[:, 2], label="T_chaotic")
    plt.title("Cluster-Agent ROM — Trust States per Agent")
    plt.xlabel("Frame")
    plt.ylabel("Trust")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_prefix + "_cluster_agents_trust.png", dpi=160)
    plt.close()

    print("\n[OK] Saved plots into Logs folder with prefix:")
    print("     ", out_prefix + "_*.png")

    print("\n=== Mechanical Next Wiring (when you add cluster logging) ===")
    print("1) Log per-cluster mean(Psi), mean(Phi), mean(S), mean(T), size each frame.")
    print("2) Replace 'weights' with true cluster weights (size-normalized).")
    print("3) Replace agent intrinsic drift (kE,kT) with regression from real cluster time-series.")
    print("4) Then you can compute Jacobian-based Hopf proxies per cluster using Psi*,Phi*.")
