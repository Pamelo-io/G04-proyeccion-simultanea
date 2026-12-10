"""Prueba del barrido de semillas."""

from g04_simul import semillas


def test_barrido_de_semillas(tmp_path):
    rows = semillas.main(3, tmp_path / "s.csv")
    assert [r["arquitectura"] for r in rows] == ["fixed_lasers", "doe", "galvo"]
    for r in rows:
        assert r["rmse_min_mm"] <= r["rmse_mediana_mm"] <= r["rmse_max_mm"]
    assert (tmp_path / "s.csv").exists()
