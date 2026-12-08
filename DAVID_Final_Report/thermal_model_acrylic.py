"""
D.A.V.I.D thermal model, acrylic mounting board (MTE 481, Group 29).

Each powered solenoid has three lumped nodes (winding w, plunger p, frame f).
The frame is bolted to a laser-cut acrylic (PMMA) board, modelled as a 2-D grid
of 5 mm cells. Equations: Appendix B, Section B.10 of the report.

Case (a): board only, no heat path to the rail (design case, conservative).
Case (b): board with a conductive path to the aluminum rail along one long
          edge (sensitivity case only).

Run:  python thermal_model_acrylic.py        (writes figures and results.json)
"""
import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# ---------------- inputs (Table B7) ----------------
V, R0, ALPHA = 24.0, 60.0, 0.00393
CW, CP, CF = 10.7, 11.5, 20.7                 # J/K
RWF, RWP, RPF, RPA = 5.0, 20.0, 15.0, 100.0   # K/W
RBODY = 28.9                                  # K/W frame to air
H_FS = 1000.0                                 # W/m2K frame to board
FRAME_W, FRAME_L = 0.020, 0.039               # m (along keyboard, across)
RFS = 1.0 / (H_FS * FRAME_W * FRAME_L)        # 1.28 K/W
H_AIR = 4.6                                   # W/m2K each face
# acrylic (PMMA), typical values
K_P, RHO_P, C_P_, T_P = 0.19, 1190.0, 1470.0, 0.005
BOARD_L, BOARD_W = 0.450, 0.167
DX = 0.005
NX, NY = int(round(BOARD_L / DX)), int(round(BOARD_W / DX))  # 90 x 33
PITCH = 0.014                                 # key pitch, m
N_KEYS = 30
TLIM_PLUNGER, TLIM_WINDING = 45.0, 100.0
# rail path (case b): first 4 cell rows (20 mm) along y = 0 edge, contact 500 W/m2K
H_RAIL, RAIL_ROWS = 500.0, 4

CELL_C = RHO_P * C_P_ * T_P * DX * DX         # J/K per cell
G_LAT = K_P * T_P                             # W/K between neighbours (square cells)
G_AIR = 2 * H_AIR * DX * DX                   # W/K per cell, both faces
FX, FY = int(round(FRAME_W / DX)), int(round(FRAME_L / DX))   # 4 x 8 cells


def key_position(i):
    """Centre (x, y) in m of key i: two staggered rows at the key pitch."""
    x0 = (BOARD_L - (N_KEYS - 1) * PITCH) / 2
    y = 0.036 if i % 2 == 0 else 0.1305   # row centres from drawing DAVID-001
    return x0 + i * PITCH, y


def frame_cells(i):
    cx, cy = key_position(i)
    ix0 = int(round((cx - FRAME_W / 2) / DX))
    iy0 = int(round((cy - FRAME_L / 2) / DX))
    return slice(ix0, ix0 + FX), slice(iy0, iy0 + FY)


class Model:
    def __init__(self, keys, t_air=25.0, rail=False, dt=0.05):
        self.keys, self.ta, self.rail, self.dt = list(keys), t_air, rail, dt
        n = len(self.keys)
        self.sl = [frame_cells(k) for k in self.keys]
        self.tw = np.full(n, t_air)
        self.tp = np.full(n, t_air)
        self.tf = np.full(n, t_air)
        self.pl = np.full((NX, NY), t_air)
        self.g_fs_cell = 1.0 / (RFS * FX * FY)
        # explicit-stability check
        assert dt < 0.5 * CELL_C / (4 * G_LAT + G_AIR + self.g_fs_cell + H_RAIL * DX * DX)

    def step(self, on):
        """on: boolean array, one entry for each key."""
        dt, ta = self.dt, self.ta
        tw, tp, tf, pl = self.tw, self.tp, self.tf, self.pl
        p = np.where(on, V * V / (R0 * (1 + ALPHA * (tw - 25.0))), 0.0)
        # plate temperature seen by each frame, and heat from frame into plate
        q_fs = np.zeros(len(tf))
        plate_in = np.zeros_like(pl)
        for j, (sx, sy) in enumerate(self.sl):
            flow = self.g_fs_cell * (tf[j] - pl[sx, sy])
            q_fs[j] = flow.sum()
            plate_in[sx, sy] += flow
        dtw = (p - (tw - tf) / RWF - (tw - tp) / RWP) / CW
        dtp = ((tw - tp) / RWP - (tp - tf) / RPF - (tp - ta) / RPA) / CP
        dtf = ((tw - tf) / RWF + (tp - tf) / RPF - q_fs - (tf - ta) / RBODY) / CF
        # plate: 5-point Laplacian, insulated edges (case a)
        lap = np.zeros_like(pl)
        lap[1:, :] += pl[:-1, :] - pl[1:, :]
        lap[:-1, :] += pl[1:, :] - pl[:-1, :]
        lap[:, 1:] += pl[:, :-1] - pl[:, 1:]
        lap[:, :-1] += pl[:, 1:] - pl[:, :-1]
        dpl = (G_LAT * lap + plate_in - G_AIR * (pl - ta))
        if self.rail:
            dpl[:, :RAIL_ROWS] -= H_RAIL * DX * DX * (pl[:, :RAIL_ROWS] - ta)
        self.tw += dtw * dt
        self.tp += dtp * dt
        self.tf += dtf * dt
        self.pl += dpl / CELL_C * dt
        return p.sum()

    def plate_max(self):
        return self.pl.max()


def eight_adjacent():
    mid = N_KEYS // 2
    return list(range(mid - 4, mid + 4))


def run_hold(t_air=25.0, rail=False, hold=120.0, total=720.0, dt=0.05, n_on=8):
    keys = eight_adjacent()
    m = Model(keys, t_air, rail, dt)
    n = int(total / dt)
    ts, tw, tp, tpl, tf = [], [], [], [], []
    t_p45 = t_w100 = None
    snapshot = None
    for s in range(n):
        t = s * dt
        on = np.full(len(keys), t < hold)
        m.step(on)
        if s % 20 == 0:
            ts.append(t / 60)
            tw.append(m.tw.max()); tp.append(m.tp.max())
            tf.append(m.tf.max()); tpl.append(m.plate_max())
        if t_p45 is None and m.tp.max() >= TLIM_PLUNGER and t < hold + 1:
            t_p45 = t
        if t_w100 is None and m.tw.max() >= TLIM_WINDING and t < hold + 1:
            t_w100 = t
        if snapshot is None and t >= hold:
            snapshot = m.pl.copy()
    return dict(t=np.array(ts), w=np.array(tw), p=np.array(tp), f=np.array(tf),
                plate=np.array(tpl), peak_p=max(tp), peak_w=max(tw),
                t_p45=t_p45, t_w100=t_w100, snapshot=snapshot, keys=keys)


def time_to_limits(t_air, rail=False, dt=0.05, tmax=3600.0):
    """Hold 8 adjacent keys on until the plunger reaches 45 C and the winding 100 C."""
    keys = eight_adjacent()
    m = Model(keys, t_air, rail, dt)
    on = np.ones(len(keys), bool)
    tp45 = tw100 = None
    for s in range(int(tmax / dt)):
        m.step(on)
        t = (s + 1) * dt
        if tp45 is None and m.tp.max() >= TLIM_PLUNGER:
            tp45 = t
        if tw100 is None and m.tw.max() >= TLIM_WINDING:
            tw100 = t
        if tp45 and tw100:
            break
    return tp45, tw100


# ---------------- limiter ----------------
class Limiter:
    """Per-key on-time budget plus whole-piano budget."""

    def __init__(self, n, t_max, t_resume, r_rec, n_avg, n_max, p_coil=9.6):
        self.tmax, self.tres, self.r = t_max, t_resume, r_rec
        self.b = np.full(n, float(t_max))
        self.locked = np.zeros(n, bool)
        self.smax = n_max * t_max
        self.s = float(self.smax)
        self.navg, self.nmax = n_avg, n_max

    def step(self, want, dt):
        allow = want & ~self.locked
        # whole piano budget
        if self.s <= 0:
            allow[:] = False
        # cap: at most n_max on at once (keep keys that were on longest budget first)
        if allow.sum() > self.nmax:
            idx = np.flatnonzero(allow)
            keep = idx[np.argsort(-self.b[idx])[: self.nmax]]
            a2 = np.zeros_like(allow); a2[keep] = True; allow = a2
        self.b = np.where(allow, self.b - dt, np.minimum(self.tmax, self.b + self.r * dt))
        self.locked |= self.b <= 0
        self.locked &= ~(self.b >= self.tres)
        n_on = allow.sum()
        self.s = min(self.smax, self.s - n_on * dt + self.navg * dt)
        return allow


def run_limited(t_max, r_rec, t_air=30.0, hours=2.0, rail=False, dt=0.05, record=True):
    keys = eight_adjacent()
    m = Model(keys, t_air, rail, dt)
    lim = Limiter(len(keys), t_max, t_max / 2, r_rec, 20.0 / 9.6, 8)
    want = np.ones(len(keys), bool)
    n = int(hours * 3600 / dt)
    ts, tw, tp, tf, tpl = [], [], [], [], []
    peak_p = peak_w = 0.0
    for s in range(n):
        on = lim.step(want, dt)
        m.step(on)
        peak_p = max(peak_p, m.tp.max()); peak_w = max(peak_w, m.tw.max())
        if record and s % 40 == 0:
            ts.append(s * dt / 60)
            tw.append(m.tw.max()); tp.append(m.tp.max())
            tf.append(m.tf.max()); tpl.append(m.plate_max())
    return dict(t=np.array(ts), w=np.array(tw), p=np.array(tp), f=np.array(tf),
                plate=np.array(tpl), peak_p=peak_p, peak_w=peak_w)


def typical_piece_share(t_max, r_rec, n_avg=20.0 / 9.6, seed=1, minutes=30, dt=0.01):
    """Share of requested on-time that a typical piece gets (limiter logic only).

    4 notes per second over 88 keys, pitches clustered around the middle of the
    keyboard (normal, sd 12 keys). 85 % short notes (0.15 s), 15 % held notes
    (1 s). Estimate; the real piece will differ.
    """
    rng = np.random.default_rng(seed)
    n_keys = 88
    lim = Limiter(n_keys, t_max, t_max / 2, r_rec, n_avg, 8)
    steps = int(minutes * 60 / dt)
    end = np.zeros(n_keys)
    requested = granted = 0.0
    next_note = 0.0
    for s in range(steps):
        t = s * dt
        while next_note <= t:
            k = int(np.clip(rng.normal(44, 12), 0, n_keys - 1))
            d = 0.15 if rng.random() < 0.85 else 1.0
            end[k] = max(end[k], next_note + d)
            next_note += rng.exponential(0.25)
        want = end > t
        allow = lim.step(want, dt)
        requested += want.sum() * dt
        granted += (allow & want).sum() * dt
    return granted / requested


# ---------------- figures ----------------
def style(ax):
    ax.grid(True, color="0.9")
    ax.set_ylabel("°C")


def fig_hold(res, path):
    fig, ax = plt.subplots(figsize=(7.2, 3.2), dpi=200)
    ax.axvspan(0, 2, color="0.94")
    ax.plot(res["t"], res["w"], color="#d62728", lw=2, label="winding")
    ax.plot(res["t"], res["p"], color="#9467bd", lw=2, label="plunger")
    ax.plot(res["t"], res["plate"], color="#1f77b4", lw=1.2, label="board (hottest cell)")
    ax.axhline(100, color="red", ls=":", lw=1)
    ax.axhline(45, color="k", ls="--", lw=1)
    ax.set_xlim(0, 12); ax.set_ylim(20, 110)
    ax.set_xlabel("Time (min); shaded: 8 adjacent keys held at 24 V")
    style(ax); ax.legend(loc="upper right", fontsize=7)
    fig.tight_layout(); fig.savefig(path); plt.close(fig)


def fig_map(snap, keys, path):
    fig, ax = plt.subplots(figsize=(7.2, 3.2), dpi=200)
    ext = [0, BOARD_L * 1000, 0, BOARD_W * 1000]
    im = ax.imshow(snap.T, origin="lower", extent=ext, cmap="inferno", aspect="equal")
    for i in range(N_KEYS):
        cx, cy = key_position(i)
        c = "cyan" if i in keys else "white"
        ax.add_patch(Rectangle(((cx - FRAME_W / 2) * 1000, (cy - FRAME_L / 2) * 1000),
                               FRAME_W * 1000, FRAME_L * 1000, fill=False,
                               ec=c, lw=1.0 if i in keys else 0.4))
    ax.set_xlabel("Along the keyboard (mm)"); ax.set_ylabel("Across (mm)")
    ax.set_title("Acrylic board at the end of the 2-min hold (8 adjacent keys, cyan)", fontsize=9)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02); cb.set_label("Board (°C)")
    fig.tight_layout(); fig.savefig(path); plt.close(fig)


def fig_limiter(res, t_max, r_rec, path, hours=1.0):
    fig, ax = plt.subplots(figsize=(7.2, 3.0), dpi=200)
    sel = res["t"] <= hours * 60
    ax.plot(res["t"][sel], res["w"][sel], color="#d62728", lw=1, label="winding")
    ax.plot(res["t"][sel], res["p"][sel], color="#9467bd", lw=2, label="plunger")
    ax.plot(res["t"][sel], res["f"][sel], color="#ff7f0e", lw=1.6, label="frame")
    ax.plot(res["t"][sel], res["plate"][sel], color="#1f77b4", lw=2, label="board")
    ax.axhline(100, color="red", ls=":", lw=1); ax.axhline(45, color="k", ls="--", lw=1)
    ax.set_xlim(0, hours * 60); ax.set_ylim(25, 110)
    ax.set_xlabel("Time (min)")
    ax.set_title(f"0.4 A coil with its limiter (T_MAX {t_max:g} s, R_RECOVER {r_rec:g}), "
                 "8 adjacent keys asked to stay on, air 30 °C", fontsize=8)
    style(ax); ax.legend(loc="upper right", ncol=4, fontsize=7)
    fig.tight_layout(); fig.savefig(path); plt.close(fig)


def main(out="figures"):
    os.makedirs(out, exist_ok=True)
    R = {}
    R["R_fs"] = RFS
    for name, rail in (("a", False), ("b", True)):
        h = run_hold(25.0, rail)
        t45, t100 = time_to_limits(25.0, rail)
        R[name] = dict(peak_p=h["peak_p"], peak_w=h["peak_w"], t_p45_s=t45, t_w100_s=t100,
                       plate_max_end=float(h["snapshot"].max()))
        if name == "a":
            fig_hold(h, os.path.join(out, "A16_thermal_hold_acrylic.png"))
            fig_map(h["snapshot"], h["keys"], os.path.join(out, "A17_board_temperature_map_acrylic.png"))
    # limiter sizing: 8 adjacent keys, 30 C air, case (a)
    t45_30, t100_30 = time_to_limits(30.0, False)
    R["t_p45_30C_s"], R["t_w100_30C_s"] = t45_30, t100_30
    shortest = min(t45_30, t100_30)
    t_rule = float(int(0.8 * shortest // 5 * 5))      # 80 % rule, rounded down to 5 s
    R["T_MAX_rule"] = t_rule
    # The plunger keeps heating after the coil turns off, so the 80 % rule can still
    # overshoot 45 C. Lower T_MAX in 5 s steps until the first burst passes (R = 0.01).
    t_max = t_rule
    R["rule_check_peak_p"] = None
    while t_max > 20:
        pk = run_limited(t_max, 0.01, record=False, dt=0.1)["peak_p"]
        if R["rule_check_peak_p"] is None:
            R["rule_check_peak_p"] = pk
        if pk < TLIM_PLUNGER:
            break
        t_max -= 5.0
    R["T_MAX"], R["T_RESUME"] = t_max, t_max / 2
    # R_RECOVER: largest value (step 0.01) for which 2 h stays under 45 C at the plunger
    chosen = None
    trials = {}
    for r in [x / 100 for x in range(30, 0, -1)]:
        res = run_limited(t_max, r, record=False, dt=0.1)
        trials[r] = (res["peak_p"], res["peak_w"])
        if res["peak_p"] < TLIM_PLUNGER:
            chosen = r
            break
    R["trials"] = {str(k): v for k, v in trials.items()}
    R["R_RECOVER"] = chosen
    if chosen is None:
        chosen = 0.01
    fin = run_limited(t_max, chosen, record=True, dt=0.05)
    R["limiter_peak_p"], R["limiter_peak_w"] = fin["peak_p"], fin["peak_w"]
    R["duty"] = chosen / (1 + chosen)
    R["refill_s"] = (t_max / 2) / chosen
    R["N_AVG"] = 20.0 / 9.6
    R["S_MAX"] = 8 * t_max
    R["limiter_peak_p_rail"] = run_limited(t_max, chosen, rail=True, record=False, dt=0.1)["peak_p"]
    R["typical_share"] = typical_piece_share(t_max, chosen)
    # without limiter, 8 keys for 30 minutes
    h30 = run_hold(25.0, False, hold=1800, total=1800, dt=0.1)
    R["no_limiter_30min_plunger"] = h30["peak_p"]
    fig_limiter(fin, t_max, chosen, os.path.join(out, "A18_thermal_limiter_acrylic.png"))
    with open("thermal_results.json", "w") as f:
        json.dump(R, f, indent=2, default=float)
    print(json.dumps(R, indent=2, default=float))


if __name__ == "__main__":
    main()
