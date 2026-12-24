"""Find moving positions (x, y, z floats) in RAM snapshots from drive.py --dump."""
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--limit", type=int, default=60)
    args = parser.parse_args()
    import numpy as np  # only this tool needs it, and only on the developer's computer
    files = sorted(args.folder.glob("ram_*.bin"))
    data = np.stack([np.fromfile(f, "<f4") for f in files])
    with np.errstate(all="ignore"):
        sane = (np.isfinite(data) & (np.abs(data) < 1e6)).all(0)
        x, y, z = data[:, :-2], data[:, 1:-1], data[:, 2:]
        ok = sane[:-2] & sane[1:-1] & sane[2:]
        ok &= (np.ptp(x, 0) + np.ptp(z, 0) > 1) & (np.ptp(y, 0) < 0.5 * (np.ptp(x, 0) + np.ptp(z, 0)))
        index = np.flatnonzero(ok)
        step = np.sqrt(np.diff(x[:, index], axis=0) ** 2 + np.diff(z[:, index], axis=0) ** 2)
        ratio = step[1:] / step[:-1]
        smooth = (step > 1e-3).all(0) & (ratio > 0.6).all(0) & (ratio < 1.7).all(0)
    print(len(files), "snapshots;", smooth.sum(), "smooth candidates")
    for column in np.flatnonzero(smooth)[:args.limit]:
        i = index[column]
        print(f"{4 * i:#010x} start {x[0, i]:.2f} {y[0, i]:.2f} {z[0, i]:.2f} end {x[-1, i]:.2f} {y[-1, i]:.2f} "
              f"{z[-1, i]:.2f} step {step[0, column]:.3f} {step[-1, column]:.3f}")


if __name__ == "__main__":
    main()
