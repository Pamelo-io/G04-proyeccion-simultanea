"""Criterio de aceptación de la ficha G04: salida idéntica en dos corridas con la misma semilla,
usando la interfaz obligatoria (python -m g04_simul run)."""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _run(arch: str, out: Path, seed: int = 42) -> bytes:
    cmd = [sys.executable, "-m", "g04_simul", "run", "--arch", arch,
           "--pattern", str(ROOT / "data" / "pattern_sample.json"),
           "--face", str(ROOT / "data" / "face_synthetic_sample.ply"),
           "--pose", str(ROOT / "data" / "device_pose_sample.json"),
           "--out", str(out), "--seed", str(seed)]  # fmt: skip
    env = {**__import__("os").environ, "PYTHONPATH": str(ROOT / "src")}
    subprocess.run(cmd, check=True, env=env, capture_output=True)
    return out.read_bytes()


@pytest.mark.parametrize("arch", ["fixed_lasers", "doe", "galvo"])
def test_dos_corridas_identicas(arch, tmp_path):
    assert _run(arch, tmp_path / "a.json") == _run(arch, tmp_path / "b.json")
