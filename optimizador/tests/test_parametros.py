from math import pi
import numpy as np 

import pytest

from optimizador.parametros import (BEBOP, CORRAL, EDIFICIO, G, MATRICE, WH,
                                    camara_bebop)


def test_intrinsecos_bebop_de_la_calibracion():
    c = camara_bebop()
    assert (c.ancho, c.alto) == (856, 480)
    assert c.fx == pytest.approx(530.42, abs=0.01)
    assert c.cy == pytest.approx(239.13, abs=0.01)


def test_campo_de_vista_zenmuse():
    c = EDIFICIO.camara
    assert c.fx == pytest.approx(554.3, abs=0.1)


@pytest.mark.parametrize('dron', [BEBOP, MATRICE])
def test_unidades_si(dron):
    assert dron.E_nom > 10 * WH          # en joules, no en Wh
    assert dron.A < 1.0
    if dron.theta_max is not None:
        assert dron.theta_max < pi / 2   # en radianes
    if dron.T_max is not None:
        assert dron.T_max > dron.m * G   # puede sostenerse


@pytest.mark.parametrize('esc', [CORRAL, EDIFICIO])
def test_escenario_coherente(esc):
    assert esc.z_min < esc.z_max
    for p in (esc.c_o, esc.p_0):
        assert abs(p[0]) <= esc.xy_max and abs(p[1]) <= esc.xy_max

