"""Load S-Box tables from the repository's canonical data directory."""
import json
from pathlib import Path

import numpy as np
from evaluation.sbox import SBox

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def resolve_path(path):
    """Resolve project data paths regardless of the current working directory.

    Absolute and existing external paths remain supported. Bare filenames can
    resolve to a unique classical or selected S-Box.
    """
    path = Path(path)
    if path.is_absolute():
        return path
    if path.parts and path.parts[0] == "data":
        return ROOT / path
    if len(path.parts) == 1:
        candidates = [DATA / "clasics" / path,
                      *sorted((DATA / "selected_sboxes").glob("*/" + path.name)),
                      DATA / "legacy" / path]
        found = [p for p in candidates if p.is_file()]
        if len(found) > 1:
            raise ValueError(f"Ambiguous S-Box filename: {path}; use an explicit path")
        if found:
            return found[0]
    if path.is_file():
        return path.resolve()
    return ROOT / path


def load(path):
    """Read a single S-Box JSON (not a run log or literature catalog)."""
    p = resolve_path(path)
    with p.open(encoding="utf-8") as f:
        data = json.load(f)
    for field in ("input_size", "output_size", "table"):
        if data.get(field) is None:
            raise ValueError(f"{p}: missing {field}")
    n, m, table = data["input_size"], data["output_size"], data["table"]
    if len(table) != 1 << n:
        raise ValueError(f"{p}: table length must match input size")
    values = [int(v, 0) if isinstance(v, str) else int(v) for v in table]
    if any(v < 0 or v >= (1 << m) for v in values):
        raise ValueError(f"{p}: table values must be in [0, 2**{m})")
    return SBox(n, m, np.array(values, dtype=np.uint64), data["name"])
