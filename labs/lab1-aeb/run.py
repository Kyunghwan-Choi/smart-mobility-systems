"""Run an experiment and save the graph and the data. You do not need to edit this file.

  python run.py wall --speed 1 3 5             toward a wall at three speeds
  python run.py corridor --speed 3             along a hallway
  python run.py wall --speed 3 --label before  name the record
  python run.py wall --speed 3 --full          plot from the start, not only around braking
  python run.py --plot results/before_wall_3.csv results/after_wall_3.csv   before/after

Scenes: wall, corridor, near-wall, pillar, leaving-wall, wide-wall
Output: a printed summary, and CSV and PNG files in results/
"""
import argparse
import importlib.util
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
INK, MUTED, GRID = "#191919", "#666666", "#e1e0d9"
SPEED_COLORS = ("#8dbdf0", "#257de0", "#0f3f78", "#191919")   # slow -> fast
PAIR_COLORS = ("#257de0", "#f47230", "#191919", "#8a8a8a")     # before -> after


def load_brake(path):
    spec = importlib.util.spec_from_file_location("student_aeb", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.EmergencyBrake


def save_csv(path, log):
    np.savetxt(path, np.column_stack(list(log.values())), delimiter=",", fmt="%.4f",
               header=",".join(log), comments="")


def load_csv(path):
    data = np.genfromtxt(path, delimiter=",", names=True)
    return {name: np.atleast_1d(data[name]) for name in data.dtype.names}


def brake_index(log):
    return int(np.argmax(log["brake"])) if log["brake"].any() else None


def is_collision(log):
    return bool(log["gap_m"][-1] < 0.02)


def summarize(name, log):
    k = brake_index(log)
    end = "collision" if is_collision(log) else f"{log['gap_m'][-1]:.2f} m"
    if k is None:
        return f"{name:<14} no braking | gap at the end: {end}"
    return (f"{name:<14} braking starts at speed {log['speed_mps'][k]:.2f} m/s, gap {log['gap_m'][k]:.2f} m, "
            f"beam {log['beam_deg'][k]:+.0f} deg | distance after braking {log['x_m'][-1] - log['x_m'][k]:.2f} m | "
            f"gap after stopping: {end}")


def plot(runs, title, path, colors, threshold=None, full=False):
    """runs: list of (name, log). If every run braked, time zero is the start of braking."""
    aligned = not full and all(brake_index(log) is not None for _, log in runs)
    fig, axes = plt.subplots(3, 1, figsize=(8, 8.2), sharex=True, facecolor="#ffffff")
    panels = (("gap_m", "Front bumper to obstacle [m]"),
              ("speed_mps", "Speed [m/s]"),
              ("ttc_s", "Smallest time to collision [s]"))
    gap_max = 0.0
    for (name, log), color in zip(runs, colors):
        k = brake_index(log)
        t = log["time_s"] - (log["time_s"][k] if aligned else 0.0)
        shown = (t >= -0.6) & (t <= 1.0) if aligned else np.ones(len(t), bool)
        gap_max = max(gap_max, log["gap_m"][shown].max())
        for ax, (key, _) in zip(axes, panels):
            y = np.where(np.isfinite(log[key]), log[key], np.nan)
            ax.plot(t[shown], y[shown], color=color, lw=2, label=name)
            if k is not None:
                ax.plot(t[k], y[k], "o", color=color, ms=8, mec="#ffffff", mew=1.5, zorder=5)
            if is_collision(log) and key == "gap_m":
                ax.plot(t[-1], y[-1], "X", color=color, ms=11, mec="#ffffff", zorder=6, clip_on=False)
    for ax, (_, label) in zip(axes, panels):
        ax.set_title(label, loc="left", fontsize=11, color=INK)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.tick_params(colors=MUTED)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylim(min(0.0, -0.02 * gap_max), 1.06 * gap_max)
    axes[0].axhline(0.0, color=INK, lw=1.6)
    axes[1].set_ylim(bottom=0.0)
    axes[2].set_ylim(0.0, 2.0)
    if threshold is not None:
        axes[2].axhline(threshold, color=MUTED, lw=1.2, ls="--")
        axes[2].text(0.995, threshold + 0.04, f"threshold {threshold:g} s",
                     transform=axes[2].get_yaxis_transform(), ha="right", color=MUTED, fontsize=9)
    axes[2].set_xlabel("Time since braking started [s]" if aligned else "Time [s]", color=MUTED)
    marks = ["● brake"] if any(brake_index(g) is not None for _, g in runs) else []
    marks += ["X collision"] if any(is_collision(g) for _, g in runs) else []
    if len(runs) > 1:
        axes[1].legend(frameon=False, fontsize=10, loc="upper right")
    fig.suptitle(title + (f"   ({', '.join(marks)})" if marks else ""),
                 x=0.01, ha="left", fontsize=13, color=INK)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scene", nargs="?", default="wall")
    parser.add_argument("--speed", type=float, nargs="+", default=[3.0], help="target speeds [m/s], up to 4")
    parser.add_argument("--label", default="run", help="prefix for the saved files")
    parser.add_argument("--code", default=str(HERE / "aeb.py"), help="code file to run")
    parser.add_argument("--out", default=str(HERE / "results"))
    parser.add_argument("--plot", nargs="+", metavar="CSV", help="overlay saved records, up to 4")
    parser.add_argument("--full", action="store_true", help="plot from the start instead of around braking")
    args = parser.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    if args.plot:
        if len(args.plot) > 4:
            parser.error("A graph can show up to 4 records.")
        runs = [(pathlib.Path(p).stem, load_csv(p)) for p in args.plot]
        path = out / ("compare_" + "_".join(name for name, _ in runs) + ".png")
        plot(runs, "Comparison", path, PAIR_COLORS, full=args.full)
    else:
        import sim   # the simulator is not needed for --plot
        if args.scene not in sim.SCENES:
            parser.error("scene must be one of: " + ", ".join(sim.SCENES))
        if len(args.speed) > 4:
            parser.error("You can run up to 4 speeds at a time.")
        brake_class, runs, threshold = load_brake(args.code), [], None
        for speed in sorted(args.speed):
            brake = brake_class()
            threshold = getattr(brake, "threshold", None)
            log = sim.simulate(brake, args.scene, speed).log
            save_csv(out / f"{args.label}_{args.scene}_{speed:g}.csv", log)
            runs.append((f"{speed:g} m/s", log))
        path = out / f"{args.label}_{args.scene}_{'-'.join(f'{s:g}' for s in sorted(args.speed))}.png"
        colors = SPEED_COLORS if len(runs) > 1 else PAIR_COLORS
        plot(runs, sim.SCENES[args.scene].title, path, colors, threshold, args.full)
    for name, log in runs:
        print(summarize(name, log))
    print(f"Graph: {path}")


if __name__ == "__main__":
    main()
