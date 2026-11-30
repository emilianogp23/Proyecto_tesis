import dataclasses

import numpy as np
import pytest
from optimizador.parametros import BEBOP, G, MATRICE
from optimizador.trayectoria import Trayectoria
from optimizador.energia import (empuje, energia, energia_distancia, potencia,
                                 potencia_polinomial, velocidad_inducida)


def test_empuje_hover():
    T, n = empuje(BEBOP, np.zeros((10, 3)), np.zeros((10, 3)))
    assert T == pytest.approx(BEBOP.m * G)
    assert all(abs(n[:, 2] - 1) < 1e-6)


def test_velocidad_inducida_hover():
    T, _ = empuje(BEBOP, np.zeros((10, 3)), np.zeros((10, 3)))
    v_i = velocidad_inducida(BEBOP, T, np.zeros(10), np.zeros(10))
    assert v_i == pytest.approx(5.908, abs=0.001)


def test_newton_converge():
    # Avanzando de 0 a 15 m/s y subiendo o bajando hasta 0.3 m/s.
    v_par, v_perp = np.meshgrid(np.linspace(0, 15, 31), np.linspace(-0.3, 0.3, 7))
    v_par, v_perp = v_par.ravel(), v_perp.ravel()
    T = np.full(v_par.shape, BEBOP.m * G)
    v_i = velocidad_inducida(BEBOP, T, v_perp, v_par)
    v_h = np.sqrt(T / (2 * BEBOP.rho * BEBOP.A))
    residuo = v_i - v_h**2 / np.sqrt(v_par**2 + (v_perp + v_i)**2)
    assert np.all(np.abs(residuo) < 1e-9)


def test_avanzar_baja_velocidad_inducida():
    T = np.full(2, BEBOP.m * G)
    v_i = velocidad_inducida(BEBOP, T, np.zeros(2), np.array([0.0, 4.0]))
    assert v_i == pytest.approx([5.908, 5.273], abs=0.001)


def test_potencia_hover_bebop():
    P = potencia(BEBOP, np.zeros((5, 3)), np.zeros((5, 3)), P_av=0.0)
    assert P == pytest.approx(64.78, abs=0.01)  # plan: ≈ 65 W eléctrica, ≈ 29 W ideal


def test_subir_cuesta_mas_que_bajar():
    v = np.array([[0, 0, 0.3], [0, 0, -0.3]])
    P_sube, P_baja = potencia(BEBOP, v, np.zeros((2, 3)), P_av=0.0)
    assert P_sube > P_baja


def test_acelerar_cuesta_mas_que_ir_constante():
    v = np.array([[0.3, 0, 0], [0.3, 0, 0]])
    a = np.array([[0, 0, 0], [0.5, 0, 0]])
    P_constante, P_acelera = potencia(BEBOP, v, a, P_av=0.0)
    assert P_acelera > P_constante


def test_matrice_minimo_de_potencia_en_vuelo_recto():
    rapidez = np.linspace(0, 15, 151)
    v = np.zeros((151, 3))
    v[:, 0] = rapidez
    P = potencia(MATRICE, v, np.zeros((151, 3)), P_av=0.0)
    assert 6 <= rapidez[P.argmin()] <= 11
    assert P.min() < P[0]  # P[0] es hover


def test_potencia_usa_P_av_del_dron():
    dron = dataclasses.replace(BEBOP, P_av=5.0)
    P = potencia(dron, np.zeros((2, 3)), np.zeros((2, 3)))
    assert P == pytest.approx(64.78 + 5.0, abs=0.01)


def test_potencia_sin_P_av_truena():
    assert BEBOP.P_av is None  # cuando se calibre (paso 7), cambiar esta prueba
    with pytest.raises(ValueError):
        potencia(BEBOP, np.zeros((2, 3)), np.zeros((2, 3)))


def _hover(duracion, dt=0.05):
    t = np.arange(0, duracion + 1e-9, dt)
    ceros = np.zeros((len(t), 3))
    return Trayectoria(t=t, p=ceros, v=ceros, a=ceros, psi=np.zeros(len(t)))


def test_energia_hover_10_s():
    assert energia(BEBOP, _hover(10), P_av=0.0) == pytest.approx(647.8, abs=0.1)


def test_energia_no_depende_del_dt():
    assert energia(BEBOP, _hover(10, dt=0.5), P_av=0.0) == pytest.approx(
        energia(BEBOP, _hover(10, dt=0.05), P_av=0.0))


def test_bateria_del_bebop_dura_lo_razonable_en_hover():
    minutos = BEBOP.E_nom / energia(BEBOP, _hover(1), P_av=0.0) / 60
    assert 20 < minutos < 35  # ficha técnica: ~25 min de vuelo


def test_polinomio_coincide_a_baja_velocidad():
    # 2000 estados al azar del Bebop: ‖v‖ ≤ 0.5 m/s y ‖a‖ ≤ a_max.
    rng = np.random.default_rng(0)
    v = rng.normal(size=(2000, 3))
    v *= 0.5 * rng.random((2000, 1)) / np.linalg.norm(v, axis=1)[:, None]
    a = rng.normal(size=(2000, 3))
    a *= BEBOP.a_max * rng.random((2000, 1)) / np.linalg.norm(a, axis=1)[:, None]
    P = potencia(BEBOP, v, a, P_av=0.0)
    P_poli = potencia_polinomial(BEBOP, v, a, P_av=0.0)
    assert np.max(np.abs(P_poli - P) / P) < 0.05


def test_energia_distancia_recta():
    t = np.linspace(0, 4, 81)
    p = np.zeros((81, 3))
    p[:, 0] = 0.5 * t  # 2 m en x
    tray = Trayectoria(t=t, p=p, v=np.zeros((81, 3)), a=np.zeros((81, 3)), psi=np.zeros(81))
    assert energia_distancia(tray, k=3) == pytest.approx(6.0)


def test_hover_gasta_aunque_no_recorra():
    # Lo que el modelo ingenuo no ve (paso 18): 0 m recorridos, pero sí hay gasto.
    tray = _hover(10)
    assert energia_distancia(tray) == 0
    assert energia(BEBOP, tray, P_av=0.0) > 600
