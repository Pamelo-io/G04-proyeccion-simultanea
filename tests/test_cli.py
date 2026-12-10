"""Pruebas de la interfaz y de la generación de la matriz y las figuras (en carpeta temporal)."""

import shutil

import pytest

from g04_simul import figuras, matriz, run
from g04_simul.contrato import DATA, OUT, ROOT


def test_run_una_arquitectura(tmp_path, capsys):
    out = tmp_path / "g.json"
    run.main(["run", "--arch", "galvo", "--face", str(DATA / "face_synthetic_sample_binary.ply"),
              "--out", str(out)])  # fmt: skip
    assert out.exists() and "tangencial" in capsys.readouterr().out


def test_demo(tmp_path):
    run.main(["demo", "--out", str(tmp_path)])
    assert len(list(tmp_path.glob("proj_sim_*.json"))) == 3


def test_falta_arch():
    with pytest.raises(SystemExit):
        run.main(["run"])


def test_arquitectura_desconocida():
    with pytest.raises(ValueError):
        run.simulate("otra", {}, {}, None, None, 42)


def test_matriz_y_figuras(tmp_path, monkeypatch):
    shutil.copytree(DATA, tmp_path / "data")
    monkeypatch.setattr(matriz, "ROOT", tmp_path)
    monkeypatch.setattr(matriz, "write_json", lambda *a, **k: None)
    resultado = matriz.main()
    assert set(resultado["scores"]) == {"fixed_lasers", "doe", "galvo"}
    monkeypatch.setattr(figuras, "FIG", tmp_path / "figures")
    monkeypatch.setattr(figuras, "ROOT", ROOT)
    assert (OUT / "decision_G04.json").exists()
    figuras.main()
    assert len(list((tmp_path / "figures").glob("G04_fig*.png"))) == 6


def test_run_all(monkeypatch, tmp_path):
    escritos = []
    monkeypatch.setattr(run, "write_json", lambda d, p: escritos.append(p) or p)
    monkeypatch.setattr(run, "OUT", tmp_path)
    monkeypatch.setattr(matriz, "main", lambda: None)
    monkeypatch.setattr(figuras, "main", lambda: None)
    from g04_simul import doe

    monkeypatch.setattr(doe, "write_sweep_csv", lambda rows: None)
    monkeypatch.setattr(doe, "sweep_orders", lambda *a: [])
    run.main(["all"])
    assert len(escritos) >= 2
