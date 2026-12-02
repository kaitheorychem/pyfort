import numpy as np
import pytest

from fortlib import Chain, FortlibError


def test_energy_conserved():
    n = 50
    with Chain(n, k=2.0, dt=1e-3) as c:
        c.positions = np.sin(np.linspace(0, np.pi, n))
        e0 = c.energy
        c.run(10_000)
        assert c.energy == pytest.approx(e0, rel=1e-5)


def test_normal_mode_period():
    # 最低次モード x_j = sin(pi j/(n+1)) の角振動数 w = 2 sqrt(k) sin(pi/(2(n+1)))
    n, k, dt = 20, 1.0, 1e-3
    j = np.arange(1, n + 1)
    x0 = np.sin(np.pi * j / (n + 1))
    w = 2 * np.sqrt(k) * np.sin(np.pi / (2 * (n + 1)))
    period = 2 * np.pi / w
    with Chain(n, k=k, dt=dt) as c:
        c.positions = x0
        c.run(round(period / dt))
        np.testing.assert_allclose(c.positions, x0, atol=1e-3)


def test_positions_roundtrip_and_no_alias():
    c = Chain(5)
    x = np.arange(5.0)
    c.positions = x
    got = c.positions
    np.testing.assert_array_equal(got, x)
    got[:] = 0  # 返り値はコピーなので Fortran 側に影響しない
    np.testing.assert_array_equal(c.positions, x)


def test_errors():
    with pytest.raises(ValueError):
        Chain(1)
    c = Chain(5)
    with pytest.raises(ValueError):
        c.positions = np.zeros(4)
    with pytest.raises(FortlibError, match="nsteps"):
        c.run(-1)
    c.positions = np.ones(5)
    c_bad = Chain(5, dt=10.0)  # 不安定な dt
    c_bad.positions = np.ones(5)
    with pytest.raises(FortlibError, match="発散"):
        c_bad.run(1000)
    c.close()
    with pytest.raises(FortlibError, match="close"):
        c.run(1)


def test_int_list_input_accepted():
    c = Chain(3)
    c.positions = [1, 2, 3]  # list / int でも変換される
    np.testing.assert_array_equal(c.positions, [1.0, 2.0, 3.0])


def test_optional_args():
    # 全点の変位が 1 だと両端のバネだけが伸びるので energy = k
    for kwargs, expected in [({}, 1.0), ({"k": 3.0}, 3.0), ({"dt": 1e-3}, 1.0), ({"k": 0.5, "dt": 1e-3}, 0.5)]:
        c = Chain(5, **kwargs)
        c.positions = np.ones(5)
        assert c.energy == expected, kwargs
