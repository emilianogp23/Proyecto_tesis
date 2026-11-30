"""Parámetros de cada dron y de cada escenario (plan, paso 3).

Unidades SI y ángulos en radianes. Un valor en None está por calibrar o por
confirmar: el código que lo necesite debe fallar en vez de usar un supuesto.
"""
from dataclasses import dataclass
from math import pi, radians, tan
from pathlib import Path

import yaml

G = 9.81  # m/s²
WH = 3600.0  # J por Wh

_RAIZ = Path(__file__).resolve().parent.parent
CALIB_BEBOP = _RAIZ / 'bebop/control_bebop/config/bebop2_camera_calib.yaml'


@dataclass(frozen=True)
class Dron:
    nombre: str
    m: float                    # masa [kg]
    A: float                    # área total de los discos de las hélices [m²]
    rho: float                  # densidad del aire [kg/m³]
    CDS: float                  # arrastre parásito C_D·S [m²]
    eta: float                  # eficiencia (se calibra en el paso 7)
    P_av: float | None          # potencia de aviónica [W] (paso 7)
    E_nom: float                # energía nominal de la batería [J]
    theta_max: float | None     # inclinación máxima [rad]
    T_max: float | None         # empuje máximo [N]
    a_max: float                # aceleración máxima [m/s²]
    v_desc: float               # rapidez máxima de descenso [m/s]
    psi_dot_max: float | None   # rapidez máxima de giro [rad/s]


@dataclass(frozen=True)
class Camara:
    fx: float                   # [px]
    fy: float
    cx: float
    cy: float
    ancho: int                  # [px]
    alto: int
    inclinacion: float          # respecto a la horizontal, negativa hacia abajo [rad]
    t_exp: float | None         # tiempo de exposición [s]


@dataclass(frozen=True)
class Escenario:
    nombre: str
    xy_max: float               # geocerca: |x|, |y| ≤ xy_max [m]
    z_min: float                # [m]
    z_max: float
    c_o: tuple[float, float, float]   # centro del objeto [m]
    p_0: tuple[float, float, float]   # despegue [m]
    camara: Camara


def _disco(diametro):
    return pi * (diametro / 2) ** 2


BEBOP = Dron(
    nombre='bebop2',
    m=0.503,                    # modelo de Gazebo
    A=4 * _disco(0.15),         # hélices de 15 cm
    rho=1.0,                    # Salamanca, ~1,720 m s. n. m.
    CDS=0.01,                   # literatura, valor inicial
    eta=0.45,                   # inicial
    P_av=None,
    E_nom=30 * WH,              # ficha técnica, ~30 Wh
    theta_max=None,             # MaxTilt del firmware × max_cmd_xy (0.40); leer MaxTilt del Bebop
    T_max=2 * 0.503 * G,        # ≈ 2·m·g, sin confirmar
    a_max=1.0,
    v_desc=0.3,
    psi_dot_max=0.15,
)

MATRICE = Dron(
    nombre='matrice100',
    m=2.4,                      # con cámara, ficha técnica; el modelo de Gazebo pesa 1.6 kg
    A=4 * _disco(0.33),         # hélices de 13 in
    rho=1.0,
    CDS=0.06,
    eta=0.45,
    P_av=None,
    E_nom=100 * WH,             # batería TB47D
    theta_max=radians(35),
    T_max=None,
    a_max=2.0,
    v_desc=1.5,
    psi_dot_max=None,
)


def camara_bebop(ruta=CALIB_BEBOP, inclinacion=radians(-30), t_exp=None):
    """Intrínsecos de la calibración ChArUco; la inclinación es camera_tilt_deg de real_drone.yaml."""
    with open(ruta) as f:
        c = yaml.safe_load(f)
    k = c['camera_matrix']['data']
    return Camara(fx=k[0], fy=k[4], cx=k[2], cy=k[5],
                  ancho=c['image_width'], alto=c['image_height'],
                  inclinacion=inclinacion, t_exp=t_exp)


def _camara_zenmuse():
    """Cámara zenmuse_z3 del modelo de Gazebo: 640×480, campo horizontal de 1.047 rad, píxeles cuadrados."""
    f = 320 / tan(1.047 / 2)
    return Camara(fx=f, fy=f, cx=320.0, cy=240.0, ancho=640, alto=480,
                  inclinacion=0.0, t_exp=None)


# Límites = los de CommandGate (safety.py): arena_x_max y max_z menos el margen de 0.3 m
# donde empieza a frenar; z_min = min_z_outside_safe.
CORRAL = Escenario(
    nombre='corral',
    xy_max=2.0 - 0.3,
    z_min=1.0,
    z_max=2.0 - 0.3,
    c_o=(0.70, 0.0, 0.25),      # caja de 50×40×50 cm en (target_x, target_y); se mueve en el paso 5
    p_0=(0.0, 0.0, 0.0),
    camara=camara_bebop(),
)

EDIFICIO = Escenario(
    nombre='edificio',
    xy_max=35.0 - 0.3,          # matrice.yaml
    z_min=1.0,
    z_max=15.0 - 0.3,
    c_o=(-1.92, 10.0, 6.0),     # centro de la órbita de matrice.yaml a media altura del edificio
    p_0=(0.0, 0.0, 0.0),
    camara=_camara_zenmuse(),
)
