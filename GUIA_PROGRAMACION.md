# Guía de programación paso a paso (pensada para TDAH y Python desde cero)

Esta guía traduce todo `PLAN_IMPLEMENTACION.md` a **misiones cortas de 15 a 25 minutos**.
**No trae el código ya resuelto**: te dice qué piezas crear, qué entra, qué sale, qué herramienta de Python usar y cómo probar que sirve, para que tú escribas cada línea y la entiendas.

---

## Cómo usar esta guía sin saturarte

1. **Una sola casilla a la vez.** No leas todo el archivo hoy. Abre solo el paso donde vas.
2. **Temporizador de 20 minutos.** Trabaja una sola función, corre `pytest`, tacha la casilla `[x]`, descansa 5 minutos.
3. **Primero haz que funcione en chiquito, luego lo haces bonito.** Prueba con 1 punto o 2 números antes de usar 5,000 puntos.
4. **Si algo truena, no adivines:** lee la **última línea** del error (casi siempre dice qué pasó y en qué número de línea).
5. **Regla de oro del repositorio:** `optimizador/` es **Python puro, sin ROS**. Todo va en unidades **SI** (metros, segundos, newtons, watts, joules, radianes).

### Tus 4 comandos de todos los días

```bash
# 1. Ir a la raíz del proyecto
cd ~/ros2_ws/src/Proyecto_tesis

# 2. Correr solo las pruebas del archivo que estás programando
python3 -m pytest optimizador/tests/test_energia.py -v   # pon aquí el archivo de tu paso

# 3. Correr TODAS las pruebas del optimizador
python3 -m pytest optimizador/tests -q

# 4. Ver qué archivos cambiaste en git
git status -sb
```

---

## Bloque 0 — Kit mínimo de Python (lo único que necesitas para arrancar)

No tienes que saber todo Python. El 90 % de tu tesis usa solo **6 cosas**:

### 1. Imports desde la raíz del repo
Siempre ejecuta `python3 -m pytest` desde `~/ros2_ws/src/Proyecto_tesis`.
Por eso tus imports dentro de `optimizador/` SIEMPRE se escriben así:
```python
from optimizador.parametros import Dron, G
```
Nunca uses `from Proyecto_tesis import ...` (eso falla porque ya estás dentro de `Proyecto_tesis`).

### 2. `@dataclass` (cajas ordenadas para guardar datos)
Sirve para agrupar variables con nombre en vez de perderte con listas:
```python
from dataclasses import dataclass

@dataclass
class Punto:
    x: float
    y: float
```

### 3. Arreglos de NumPy y sus "formas" (`shape`)
Un punto 3D tiene forma `(3,)`.
Una trayectoria de `N` instantes tiene forma `(N, 3)` — es una tabla de `N` filas y 3 columnas (`x, y, z`).

**Los dos trucos que ya usaste en `empuje` (te van a ahorrar horas de bugs):**
- `np.linalg.norm(v)` → **1 solo número** que revuelve toda la tabla (mal si `v` es `(N, 3)`).
- `np.linalg.norm(v, axis=1)` → la norma **de cada fila** → forma `(N,)`, una lista «acostada».
- `r[:, None]` → **pone de pie** la lista: `(N,)` → `(N, 1)`. Así puedes multiplicar o dividir una tabla `(N, 3)` fila por fila: `r[:, None] * v`.

Ejemplo: con `v = [[3, 4, 0], [6, 8, 0]]`, `norm(v)` da `11.18`, `norm(v, axis=1)` da `[5, 10]`.

### 4. Funciones puras
Reciben datos por argumento y regresan un resultado con `return`. No dependen de variables globales escondidas. Son facilísimas de probar.

### 5. `pytest` (tu red de seguridad)
Cada archivo `optimizador/algo.py` lleva su gemelo `optimizador/tests/test_algo.py`.
Cada prueba empieza con `def test_...():` y usa `assert`:
```python
import pytest

def test_ejemplo():
    assert 2 + 2 == 4
    assert 0.1 + 0.2 == pytest.approx(0.3, rel=1e-6)  # para decimales
```

### 6. Preparar el entorno (una sola vez)
Antes de llegar al Paso 6 necesitarás `pycolmap` y `jmetalpy` en tu entorno virtual (`~/rob_env`):
```bash
pip install -r optimizador/requirements.txt
```
*(Si `pycolmap` con CUDA ya vive en `~/colmap_cuda_env`, decide si instalas `jmetalpy` ahí o `pycolmap` CPU en `~/rob_env` para las pruebas.)*

---

## Mapa general de los módulos que vas a escribir

```text
[OE1 — Formulación física y problema]  (Meta: 18 dic)
  Paso 4  → optimizador/energia.py        (¿cuánta energía cuesta una ruta?)
  Paso 5  → medir corral + sacar n_reg    (datos reales del laboratorio)
  Paso 6  → optimizador/modelo_previo.py  (leer COLMAP y ponerlo en metros)
  Paso 7  → optimizador/calibracion.py    (ajustar eta y P_av con vuelos reales)
  Paso 8  → optimizador/observacion.py    (¿qué ve cada foto y con qué precisión?)
  Paso 9  → optimizador/candidatas.py     (¿dónde conviene tomar fotos nuevas?)
  Paso 10 → optimizador/trayectoria.py    (agregar: decisiones x → ruta suave; la clase ya existe)
  Paso 11 → optimizador/evaluar.py        (juntar 3 objetivos + 11 restricciones)

[OE2 — Algoritmos multiobjetivo]       (Enero – Febrero)
  Paso 12 → optimizador/problema_jmetal.py (conectar evaluate con jMetalPy + NSGA-II)
  Paso 13 → optimizador/experimentos.py    (agregar MOEA/D, MOPSO y búsqueda al azar)
  Paso 14 → optimizador/experimentos.py    (20–30 semillas, HV, IGD+, Wilcoxon, elegir x*)

[OE3 — Simulación y seguimiento]       (Febrero – Marzo)
  Paso 15 → optimizador/exportar.py + bebop/control_bebop (que el dron siga un JSON)
  Paso 16 → ciclo completo del Matrice 100 en Gazebo

[OE4 — Validación real y ablación]     (Marzo – Abril)
  Paso 17 → script de validación predicho vs medido (vuelos reales + celular)
  Paso 18 → experimento de ablación (energía física vs distancia)
```

---

## Bloque 1 — Cerrar OE1 (Pasos 4 al 11)

---

### Paso 4 — `optimizador/energia.py` (Modelo físico de energía)

- 🎯 **Objetivo:** Dado un `Dron` y una `Trayectoria`, calcular cuánta potencia (W) usa en cada instante y cuánta energía total (J) gasta el vuelo.
- 🧠 **Python que usas aquí:** `np.linalg.norm(..., axis=1)`, `[:, None]`, `np.sum(..., axis=1)`, `np.sqrt`, `trapezoid` de `scipy.integrate`, un bucle `for` para Newton-Raphson y `pytest.approx` en las pruebas.
- 🔁 **Ritmo de trabajo:** cada micro-misión es **una función + su prueba**. Escribe la función, escribe su prueba en `optimizador/tests/test_energia.py`, corre `python3 -m pytest optimizador/tests -v`, y solo cuando pase tachas la casilla y sigues.

#### Micro-misiones

- [x] **4.0 — La tabla `Trayectoria` (`optimizador/trayectoria.py`):**
  - Es el «idioma común» de todos los módulos (plan, §2): `energia` lee `t, v, a`; `observacion` lee `p, psi`; `evaluar` lee todo. Así nunca pasas cinco arreglos sueltos que se pueden revolver.
  - Columnas: `t (N,)` [s], `p (N, 3)` [m], `v (N, 3)` [m/s], `a (N, 3)` [m/s²], `psi (N,)` [rad], muestreadas cada `dt = 0.05 s`.
  - [ ] Detalle de estilo pendiente: `a:np.ndarray` → `a: np.ndarray` y `psi :` → `psi:`.
  - En el Paso 10 **no se vuelve a crear**: se agregan funciones debajo de la clase (ver Paso 10).

- [x] **4.1 — `empuje(dron, v, a)`:**
  - *Entra:* `dron`, `v` y `a` de forma `(N, 3)` (`tray.v`, `tray.a`).
  - *Hace:* `F = m·(a + g·e_z) + ½·rho·CDS·‖v‖·v` (con `axis=1` y `[:, None]`), luego `T = ‖F‖` por fila y `n = F / T[:, None]`.
  - *Sale:* `T (N,)` y `n (N, 3)`.
  - *Prueba hecha:* `test_empuje_hover` → `T ≈ m·g = 4.934 N` y `n = [0, 0, 1]`.

- [x] **4.2 — `velocidad_inducida(dron, T, v_perp, v_par, n_iter=30)`:**
  - *Idea física:* el aire que las hélices empujan hacia abajo. En hover vale `v_h`; si el dron avanza o sube, entra aire «nuevo» y hace falta menos.
  - *Hace:*
    1. `v_h = sqrt(T / (2·rho·A))`.
    2. Empieza con `v_i = v_h` (copia).
    3. Repite `n_iter` veces:
       - `s = sqrt(v_par² + (v_perp + v_i)²)`
       - `f = v_i − v_h² / s`
       - `df = 1 + v_h²·(v_perp + v_i) / s³`
       - `v_i = v_i − f / df`
  - *Sale:* `v_i`, misma forma que `T`.
  - *Prueba:* en hover (`v_perp = v_par = 0`) da `v_i = v_h ≈ 5.908 m/s` en el Bebop; y con `v_par = 2`, `v_perp = 0.3`, el residuo `|v_i − v_h²/s|` es `< 1e-9`.

- [x] **4.3 — `potencia(dron, v, a, P_av=None)`:**
  - *Entra:* `dron`, `v`, `a` `(N, 3)` y un `P_av` opcional. Si `P_av` es `None` usa `dron.P_av`; si ese también es `None`, lanza `ValueError` (no inventar números, como dice `parametros.py`).
  - *Hace:*
    1. `T, n = empuje(dron, v, a)`.
    2. `v_perp = np.sum(v * n, axis=1)` (cuánto de `v` va en la dirección del empuje).
    3. `v_par = np.linalg.norm(v - v_perp[:, None] * n, axis=1)` (lo que sobra, de lado).
    4. `v_i = velocidad_inducida(dron, T, v_perp, v_par)`.
    5. `P = P_av + T·(v_i + v_perp) / eta`.
  - *Sale:* `P (N,)` en watts.
  - *Pruebas (con `P_av=0`):*
    - Bebop en hover: `P ≈ 64.8 W` (la potencia ideal `T·v_i` es `≈ 29.2 W`).
    - Subir a 0.3 m/s cuesta más que bajar a 0.3 m/s (≈ 66.5 W contra 63.2 W).
    - A 0.3 m/s, acelerar 0.5 m/s² cuesta más que ir constante (≈ 64.95 W contra 64.74 W).
    - Matrice en vuelo recto nivelado de 0 a 15 m/s: el mínimo cae entre 6 y 11 m/s (≈ 8.8 m/s) y es menor que en hover.
    - Sin `P_av` y con `dron.P_av = None`: `pytest.raises(ValueError)`.

- [x] **4.4 — `energia(dron, tray, P_av=None)`:**
  - *Hace:* `P = potencia(dron, tray.v, tray.a, P_av)` e integra contra `tray.t` con la regla del trapecio (`trapezoid(P, tray.t)`, de `scipy.integrate`; `np.trapz` desaparece en numpy 2).
  - *Sale:* `E` en joules (un `float`).
  - *Prueba:* 10 s de hover del Bebop con `P_av=0` → `E ≈ 648 J`.

- [x] **4.5 — `potencia_polinomial(dron, v, a, P_av=None)`:**
  - *Hace:* la aproximación de baja velocidad del plan (Paso 4) con `c0..c5`.
  - *Prueba:* en el Bebop, para `‖v‖ ≤ 0.5 m/s`, coincide con `potencia()` con error `< 5 %` (esperado ≈ 2 %).

- [x] **4.6 — `energia_distancia(tray, k=1.0)`:**
  - *Hace:* suma las distancias entre puntos consecutivos (`np.diff(tray.p, axis=0)`, norma con `axis=1`) y multiplica por `k`. Es para la ablación del Paso 18.
  - *Prueba:* una recta de 2 m con `k = 3` da `6`.

- [ ] 🛑 **Cierre del Paso 4:** `python3 -m pytest optimizador/tests -v` todo en verde y marcar `[x]` Paso 4 en `PLAN_IMPLEMENTACION.md`.

---

### Paso 5 — Preparar el corral y sacar el primer `n_reg`

- 🎯 **Objetivo:** Dejar coordenadas definitivas de caja y despegue, y medir cuántos puntos 3D mínimos necesitó COLMAP para registrar una imagen en tu vuelo real del 30 oct.
- 🧠 **Python que usas aquí:** abrir una reconstrucción con `pycolmap.Reconstruction(ruta)` y recorrer `rec.images.values()`.

#### Micro-misiones
- [ ] **5.1 (Físico en laboratorio):** mover la caja al centro del corral, medir su posición y el despegue nuevo, anotarlos en `bebop/control_bebop/config/real_drone.yaml` y en `CORRAL` dentro de `optimizador/parametros.py`.
- [ ] **5.2 (Script rápido, sin volar):** en un script corto (usando `~/colmap_cuda_env/bin/python3` o el entorno con `pycolmap`), carga `/home/emiliano/ros2_ws/src/control_bebop/reconstrucciones/vuelo_20261030_103040/sparse/0`.
  - Por cada imagen registrada, cuenta cuántos puntos 2D tienen `point3D_id` válido (`img.num_points3D()`).
  - Imprime el mínimo, la mediana y el máximo → ese mínimo te da tu primer valor real de `n_reg`.
- [ ] **5.3:** anota `n_reg` en `optimizador/parametros.py` (con comentario de dónde salió) y marca `[x]` Paso 5 en `PLAN_IMPLEMENTACION.md`.

---

### Paso 6 — `optimizador/modelo_previo.py` (Leer COLMAP y ponerlo en metros)

- 🎯 **Objetivo:** Convertir la reconstrucción del primer vuelo (que viene en escala arbitraria de COLMAP) en un `ModeloPrevio` en metros, alineado al corral, con normales y mapa de vóxeles.
- 🧠 **Python que usas aquí:** `pycolmap`, `np.linalg.svd` (para Umeyama y PCA), `scipy.spatial.cKDTree` (para encontrar vecinos más cercanos de cada punto), `sqlite3` o `analisis_bag.py` (para leer poses del bag).

#### Micro-misiones
- [ ] **6.1 — Definir dataclasses `Cuadro`, `MapaVoxeles` y `ModeloPrevio`:**
  - `Cuadro`: `t: float`, `o: np.ndarray (3,)` (posición cámara en el mundo), `R: np.ndarray (3, 3)` (rotación mundo → cámara).
  - `MapaVoxeles`: `origen (3,)`, `tamano: float`, `grilla: np.ndarray` de enteros (`0=desconocido, 1=libre, 2=ocupado`).
  - `ModeloPrevio`: `puntos (P, 3)`, `normales (P, 3)`, `n_vistas (P,)`, `idx_firmes`, `cuadros`, `voxeles`, `info_previa` (puede iniciar en `None`, se llena en el Paso 8).
- [ ] **6.2 — `umeyama(origen, destino)`:**
  - *Entra:* dos nubes de puntos pareados `(K, 3)` (centros de cámara de COLMAP y posiciones del dron del bag en los mismos tiempos).
  - *Hace:* centra ambas nubes, saca la matriz de covarianza, aplica `np.linalg.svd` y calcula escala `s`, rotación `R (3, 3)` y traslación `t (3,)`.
  - *Sale:* `(s, R, t, error_rms)`.
  - *Tip:* haz primero la prueba sintética de `umeyama` antes de tocar COLMAP (si inventas `s, R, t` y aplicas `s*R@X + t`, tu función debe devolver exactamente los mismos con error `< 1e-6`).
- [ ] **6.3 — `submuestrear_voxeles(puntos, tamano)`:**
  - *Hace:* divide `puntos` entre `tamano`, toma `np.floor(...).astype(int)` y promedia los puntos que caen en la misma celda → baja de ~10,000 puntos a 2,000–5,000.
- [ ] **6.4 — `estimar_normales(puntos, centros_camara, k=15)`:**
  - *Hace:* con `cKDTree(puntos)`, para cada punto toma sus `k` vecinos, saca la covarianza `3×3`, y el eigenvector del eigenvalor más pequeño (`np.linalg.eigh`) es la normal. Luego voltea su signo si apunta en contra de la dirección media hacia las cámaras que lo ven.
- [ ] **6.5 — `construir_mapa_voxeles(puntos, cuadros, tamano)`:**
  - *Hace:* marca como **ocupado** cada celda que tenga puntos; luego traza rayos (puedes empezar muestreando pasos cortos a lo largo del segmento cámara→punto) y marca como **libre** las celdas atravesadas antes del punto; todo lo demás queda **desconocido**.
- [ ] **6.6 — `cargar_modelo_previo(...)`:** une 6.2 a 6.5 leyendo `sparse/0` con `pycolmap` y marca `idx_firmes` donde `n_vistas >= 3`.
- [ ] **6.7 — Pruebas en `optimizador/tests/test_modelo_previo.py`:**
  - Umeyama recupera similitud sintética (`< 1e-6`).
  - Normales de un plano horizontal apuntan hacia `+z`.
  - Con el vuelo del 30 oct, la caja queda en su sitio del corral (±5 cm) y se reporta el residuo.

---

### Paso 7 — `optimizador/calibracion.py` (Calibrar `eta` y `P_av`)

- 🎯 **Objetivo:** Ajustar `eta` (eficiencia) y `P_av` (potencia de aviónica) comparando lo que predice `energia.py` contra la batería medida en vuelos reales.
- 🧠 **Python que usas aquí:** `scipy.signal.savgol_filter` (para suavizar posiciones antes de derivar `v` y `a`), `np.gradient`, `scipy.optimize.least_squares` (mínimos cuadrados).

#### Micro-misiones
- [ ] **7.1 (Vuelo físico):** volar el Bebop grabando `/bebop/battery`: un hover de 3–5 min y rectas a 0.2, 0.35 y 0.5 m/s.
- [ ] **7.2 — `trayectoria_desde_bag(ruta_bag)`:**
  - *Hace:* lee `/bebop1/pose` (o `/vision/fused_pose`) y `/bebop/battery`, remuestrea a `dt = 0.05 s`, suaviza `p` con Savitzky-Golay y deriva `v = dp/dt`, `a = dv/dt`.
  - *Sale:* `(Trayectoria, energia_medida_J)`.
- [ ] **7.3 — `ajustar_energia(vuelos, dron)`:**
  - *Hace:* dado una lista de `(tray, E_medida)`, minimiza `sum((energia(dron_con_params, tray) - E_medida)**2)` variando `eta` y `P_av`.
  - *Ojo:* si solo tienes pocos vuelos o ruido de 1 %, fija `P_av` en un valor razonable documentado y ajusta solo `eta`.
- [ ] **7.4 — Calibración del Matrice:** función análoga leyendo el CSV del dataset de Rodrigues et al. (2021) (donde sí hay voltaje y corriente) → saca `eta` y `P_av` del Matrice.
- [ ] **7.5 — Pruebas (`test_calibracion.py`):** genera 4 trayectorias sintéticas con `eta=0.42, P_av=5.0`, pásalas a `ajustar_energia` y verifica que recupera ambos valores. Luego guarda los valores reales en `parametros.py`.

---

### Paso 8 — `optimizador/observacion.py` (Visibilidad, Fisher y Cobertura)

> ⚠️ **Este es el módulo más importante de rendimiento** porque el optimizador lo llamará decenas de miles de veces. Escríbelo primero claro y correcto con pruebas sintéticas; después mide cuánto tarda y vectoriza con NumPy.

- 🎯 **Objetivo:** Dado un `ModeloPrevio` y una lista de `Cuadro`s (las fotos de una trayectoria), calcular:
  - `f_P`: precisión (percentil 95 de la incertidumbre `σ_j`).
  - `f_C`: completitud (fracción de vóxeles objetivo bien cubiertos).
- 🧠 **Python que usas aquí:** multiplicación matricial con `@` (`R @ X`), máscaras booleanas en NumPy (`mask = (u >= 20) & (u <= W - 20)`), `np.linalg.inv` en lote sobre arreglos `(P, 3, 3)` y `np.trace(..., axis1=1, axis2=2)`.

#### Micro-misiones
- [ ] **8.1 — `proyectar(puntos, cuadro, camara)`:**
  - *Hace:* transforma `X_c = (puntos - cuadro.o) @ cuadro.R.T`. Calcula `u = fx * X/Z + cx`, `v = fy * Y/Z + cy`.
  - *Sale:* `(X_c, u, v)`.
- [ ] **8.2 — `rayo_libre(origen, destino, voxeles)` (Amanatides-Woo o muestreo rápido):**
  - *Hace:* revisa si el segmento desde la cámara hasta el punto atraviesa algún vóxel ocupado antes de llegar al destino.
  - *Tip TDAH:* hazlo primero con pasos fijos `tamano_voxel / 2` para probar todo el flujo; luego cámbialo a Amanatides-Woo si hace falta velocidad.
- [ ] **8.3 — `visibilidad_y_pesos(puntos, normales, cuadro, camara, voxeles, params)`:**
  - *Hace:* arma una máscara booleana `nu` con las 4 reglas: dentro de imagen con margen 20 px, `d_min <= d <= d_max`, `alpha <= alpha_max` y sin oclusión. Calcula `w = nu * cos(alpha)**gamma`.
  - *Sale:* `(nu, w)`.
- [ ] **8.4 — `informacion_cuadro(puntos, cuadro, camara, w, sigma_px)`:**
  - *Hace:* para los puntos visibles (`w > 0`), calcula el Jacobiano `H (2×3)` (fórmula en `PLAN_IMPLEMENTACION.md` línea 165) y `Lambda = (w / sigma_px**2) * (H.T @ H)` → arreglo `(P_vis, 3, 3)`.
- [ ] **8.5 — `calcular_precision(Lambda_total, eps=1e-4)`:**
  - *Hace:* suma `Lambda_0 + eps*I + sum_f Lambda_f`, invierte todas las matrices `3×3` de golpe con `np.linalg.inv(M)`, saca `sigma_j = np.sqrt(np.trace(Sigma, axis1=1, axis2=2))`, y devuelve `f_P = np.percentile(sigma_j, 95)`.
- [ ] **8.6 — `voxeles_objetivo(modelo, sigma_0, params)` y `calcular_cobertura(...)`:**
  - *Hace:* identifica vóxeles desconocidos vecinos de libres (frontera) + ocupados débiles. Un vóxel queda cubierto si lo ven `>= n_min` cuadros con `alpha <= alpha_max` y el ángulo máximo entre pares de rayos es `>= beta_min`. Devuelve `f_C = cubiertos / total`.
- [ ] **8.7 — Pruebas (`test_observacion.py`):**
  - Un punto visto por 2 cámaras a `90°` tiene `sigma` mucho menor que a `5°`.
  - Agregar más cámaras **nunca** aumenta `sigma_j`.
  - Medir tiempo de 1 evaluación con `time.perf_counter()` (meta: `< 0.2 s`).

---

### Paso 9 — `optimizador/candidatas.py` (Vistas NBV candidatas)

- 🎯 **Objetivo:** Proponer `M = 25` vistas candidatas útiles alrededor del objeto (de donde el optimizador elegirá cuáles visitar).
- 🧠 **Python que usas aquí:** `scipy.cluster.vq.kmeans2` (k-means ya incluido en SciPy), ordenamiento con `np.argsort`.

#### Micro-misiones
- [ ] **9.1 — `dataclass VistaCandidata`:** `punto_objetivo (3,)` (`X*_m`), `direccion (3,)` (`d_m` unitario desde el dron hacia el punto), `ganancia: float` (`G_m`).
- [ ] **9.2 — Agrupar zonas débiles:** junta vóxeles objetivo y puntos con mayor `σ_j`; agrúpalos con `kmeans2` usando `[x, y, z, nx, ny, nz]`.
- [ ] **9.3 — Muestrear poses por región:** para cada grupo, prueba varias distancias en `[d_min, d_max]` y pequeñas variaciones de ángulo alrededor de la normal. Descarta cualquier pose que viole geocerca, `d_safe` u oclusión.
- [ ] **9.4 — Puntuar ganancia `G_m`:** cuenta vóxeles objetivo nuevos que vería esa pose + reducción aproximada de `sum(sigma_j)`.
- [ ] **9.5 — Supresión de no-máximos (NMS):** ordena de mayor a menor ganancia y quédate con `M = 25` exigiendo separación angular mínima entre candidatas.
- [ ] **9.6 — Pruebas (`test_candidatas.py`) + gráfica 3D:** verifica que todas respetan geocerca y `d_safe`, y dibuja las 25 flechas alrededor de la caja con `matplotlib`.

---

### Paso 10 — `optimizador/trayectoria.py` (Decodificar `x` → ruta suave)

- ⚠️ **`trayectoria.py` ya existe** desde el Paso 4.0 con la clase `Trayectoria`. Aquí **no la borres ni la cambies**: agrega las funciones nuevas debajo. Todas devuelven una `Trayectoria` con `dt = 0.05 s`, así `energia()` y `observacion` las leen sin cambios.
- 🎯 **Objetivo:** Tomar el vector de decisión `x` (52 números) y producir una `Trayectoria` suave de mínimo jerk más la lista de `Cuadro`s a `r_c` fps, y además las 2 líneas base (`espiral_estandar` y `nbv_voraz`).
- 🧠 **Python que usas aquí:** resolver un sistema lineal `3×3` con `np.linalg.solve` (para los coeficientes del polinomio de grado 5), `np.unwrap` (para interpolar ángulos `yaw` por el camino corto).

#### Micro-misiones
- [ ] **10.1 — `tramo_minimo_jerk(p0, v0, a0, p1, v1, a1, T, dt=0.05)`:**
  - *Hace:* un polinomio de grado 5 `p(t) = c0 + c1*t + c2*t² + c3*t³ + c4*t⁴ + c5*t⁵` tiene `c0=p0`, `c1=v0`, `c2=a0/2`, y `c3, c4, c5` salen de resolver un sistema `3×3` en `t = T`. Evalúa `p, v, a` cada `dt`.
  - *Tip:* pruébalo primero en 1D (solo eje X); luego aplícalo a los 3 ejes a la vez.
- [ ] **10.2 — `rodear_objeto(q_a, q_b, c_o, r_seguro)`:**
  - *Hace:* revisa si la recta entre `q_a` y `q_b` pasa a menos de `r_seguro` de `c_o`. Si sí, inserta un punto intermedio sobre el cilindro/esfera segura.
- [ ] **10.3 — `decodificar(x, candidatas, escenario, dron)`:**
  - *Hace:*
    1. Separa `kappa = x[:M]`, `rho = x[M:2*M]`, `v_c = x[-2]`, `lam = x[-1]`.
    2. Elige activas `kappa > 0.5` y ordénalas de menor a mayor `kappa`.
    3. Calcula cada vista `q_m = X*_m - rho_m * d_m` y `psi_m = atan2(d_m[1], d_m[0])`.
    4. Construye la secuencia `p_0 → q_(1) → ... → q_(K) → p_0`, inserta rodeos si hace falta, une con `tramo_minimo_jerk` (velocidad en cada vista = `lam * v_c`), interpola `yaw` suave respetando `psi_dot_max`.
  - *Sale:* `Trayectoria`.
- [ ] **10.4 — `muestrear_cuadros(tray, camara, r_c)`:** toma muestras cada `1 / r_c` segundos y arma la lista de `Cuadro` (posición + rotación mundo→cámara considerando `yaw` e inclinación de cámara).
- [ ] **10.5 — Líneas base:**
  - `espiral_estandar(escenario, vueltas, ...)` → `x_std`.
  - `nbv_voraz(candidatas, k, escenario, dron)` → toma las `k` de mayor ganancia y las ordena por vecino más cercano desde `p_0` → `x_nbv`.
- [ ] **10.6 — Pruebas (`test_trayectoria.py`):**
  - La ruta pasa exactamente por cada `q_m`.
  - Velocidad en cada vista = `lam * v_c`.
  - `v` y `a` son continuas entre tramos.
  - Si todos los `kappa <= 0.5`, regresa ruta trivial `p_0` sin vistas.

---

### Paso 11 — `optimizador/evaluar.py` (Objetivos + 11 restricciones — Cierra OE1)

- 🎯 **Objetivo:** Una sola función `evaluate(x, contexto) -> (F, G)` que dice qué tan buena es una ruta (`F` de 3 números) y qué restricciones viola (`G` de 11 números, factible cuando todos `<= 0`).
- 🧠 **Python que usas aquí:** `dataclass Contexto` (agrupa `dron`, `escenario`, `modelo`, `candidatas`, `E_ref`, `f_P0`, `modo_energia`), funciones cortas (una por restricción para que sea facilísimo depurar).

#### Micro-misiones
- [ ] **11.1 — Escribir 1 función pequeña por cada restricción (`g1` a `g11`):**
  - `g1`: geocerca XY y `[z_min, z_max]`.
  - `g2`: distancia mínima `d_safe` a vóxeles ocupados.
  - `g3`: inclinación `arccos(n_hat · e_z) <= theta_max`.
  - `g4`: empuje `max(T) <= T_max`.
  - `g5`: descenso `max(-v_z) <= v_desc`.
  - `g6`: suavidad `max(||a||) <= a_max` y `max(|psi_dot|) <= psi_dot_max`.
  - `g7`: desenfoque por movimiento `<= b_max`.
  - `g8`: traslape entre cuadros consecutivos `>= o_min`.
  - `g9`: registrabilidad (`>= n_reg` puntos firmes en cada ventana de `W` segundos).
  - `g10`: localizabilidad (`L_plat` con ArUco del mapa para Bebop; GPS para Matrice; hueco `<= t_gap`).
  - `g11`: reserva de batería `f_E <= (SoC_0 - SoC_res)/100 * E_nom`.
- [ ] **11.2 — `violacion_total(G, escalas)`:** `CV = sum(max(0, g_k) / s_k)`.
- [ ] **11.3 — `evaluate(x, contexto)`:**
  - Decodifica `x` → `tray` + `cuadros`.
  - Calcula `f_E` (físico o `energia_distancia` según bandera del contexto), `f_P` y `f_C`.
  - Devuelve `F = (f_E / E_ref, f_P / f_P0, -f_C)` y `G = (g1, ..., g11)`.
- [ ] **11.4 — Pruebas (`test_evaluar.py`):**
  - Evaluar `x_std` y `x_nbv` y comprobar que dan números sensatos.
  - Verificar que una ruta que se sale de la geocerca dispara `g1 > 0`.
  - Medir tiempo por llamada (objetivo `< 0.2 s`).

---

## Bloque 2 — Algoritmos multiobjetivo y estadística (OE2, Pasos 12–14)

---

### Paso 12 — `optimizador/problema_jmetal.py` (Envolver para jMetalPy + NSGA-II)

- 🎯 **Objetivo:** Conectar tu `evaluate()` con `jMetalPy` para que NSGA-II optimice las 52 variables.
- 🧠 **Python que usas aquí:** herencia de clases (`class ProblemaEscaneo(FloatProblem):`) y sobreescribir el método `evaluate(self, solution)`.

#### Micro-misiones
- [ ] **12.1:** Crear `ProblemaEscaneo(FloatProblem)` indicando `number_of_variables = 2*M + 2`, `number_of_objectives = 3`, `number_of_constraints = 11`, y los límites `lower_bound` / `upper_bound` de cada dron.
- [ ] **12.2:** Dentro de `evaluate(self, solution)`, recortar variables al rango, llamar a tu `evaluate(x, contexto)` y asignar `solution.objectives` y `solution.constraints` (ojo con el signo que espera jMetalPy: en jMetalPy el convenio de restricciones suele ser `>= 0` factible o `<= 0` factible — **verifícalo con una prueba unitaria de 5 líneas antes de correr 20,000 evaluaciones**).
- [ ] **12.3:** Crear función de **siembra inicial** (NBV voraz de 5, 10 y 15 vistas con `lam=0` y `lam=1`, resto al azar).
- [ ] **12.4:** Correr NSGA-II en una prueba corta (ej. 500 evaluaciones), guardar el frente en JSON/CSV y graficarlo en 3D.

---

### Pasos 13 y 14 — `optimizador/experimentos.py` (Comparación y estadística)

- 🎯 **Objetivo:** Correr NSGA-II, MOEA/D, MOPSO (SMPSO u OMOPSO de jMetalPy) y búsqueda aleatoria con el mismo presupuesto y 20–30 semillas, y compararlos formalmente.
- 🧠 **Python que usas aquí:** `random.seed` / `np.random.default_rng(semilla)`, `scipy.stats.wilcoxon`, `json`/`csv` para guardar resultados sin perder corridas largas.

#### Micro-misiones
- [ ] **13.1:** Interfaz común `correr_algoritmo(nombre, problema, presupuesto, semilla)` que acepte `'nsga2'`, `'moead'`, `'smpso'` (o `'omopso'`), `'random'`.
- [ ] **13.2:** Guardar cada corrida en disco apenas termina (así si se va la luz no pierdes horas de cómputo).
- [ ] **14.1:** Calcular **HV** con referencia `(1.1, 1.1, 1.1)` sobre `(f_E/E_ref, f_P/f_P0, 1 - f_C)` e **IGD+** contra el frente combinado `Z`.
- [ ] **14.2:** Prueba de **Wilcoxon** al 5 % por pares + tiempo de cómputo por algoritmo.
- [ ] **14.3:** Función `elegir_x_estrella(frente, x_std)` (mínima energía entre las que igualan o superan a `x_std` en precisión y completitud; si ninguna, punto rodilla).
- [ ] **14.4:** Script para generar tablas y gráficas de frentes para la tesis.

---

## Bloque 3 — Llevar la ruta al dron y al Matrice (OE3, Pasos 15–16)

---

### Paso 15 — `optimizador/exportar.py` + modo ruta en `bebop/control_bebop`

- 🎯 **Objetivo:** Exportar la trayectoria óptima a un JSON a 10 Hz y hacer que `trajectory_planner` pueda seguir ese archivo (no solo una órbita).
- 🧠 **Python que usas aquí:** `json.dump` / `json.load`, interpolación lineal con `np.interp`, parámetros de ROS 2 (`declare_parameter`).

#### Micro-misiones
- [ ] **15.1 — `optimizador/exportar.py`:** remuestrea `Trayectoria` a 10 Hz y guarda un JSON con lista de `{"t", "x", "y", "z", "yaw"}` (más metadatos del escenario).
- [ ] **15.2 — Extender `bebop/control_bebop/control_bebop/trajectory_controller.py`:**
  - Agregar parámetro `trajectory_file` (vacío = sigue haciendo órbita como hoy, sin romper nada).
  - Si trae ruta JSON: fase `goto_start` al primer punto, `settling`, luego avanzar por los puntos de la ruta publicando `/goal` y `/goal_vel`, frenando el avance si el dron se atrasa (mismo `_gate` que ya existe) y publicando `/trajectory_done` al terminar.
- [ ] **15.3 — Ajustes pequeños pendientes en `bebop/control_bebop/` (para que los hagas tú cuando toques este paquete):**
  - En `bebop/control_bebop/control_bebop/paths.py` (`_search_src`): omitir carpetas que contengan un archivo `COLCON_IGNORE`.
  - En `bebop/control_bebop/config/real_drone.yaml`: alinear `circle_speed` (`0.25`) con `max_yaw_rate` (`0.10`) y decidir si el límite real del Bebop es `0.10` o `0.15 rad/s` (para que coincida con `BEBOP.psi_dot_max` en `parametros.py`).
- [ ] **15.4 — Probar sin hardware:** primero en `preview_trajectory.launch.py`, luego en Gazebo (`main_flight.launch.py` / `sim_flight_humble.launch.py`) y medir error de seguimiento.

---

### Paso 16 — Ciclo completo del Matrice 100 en Gazebo

- 🎯 **Objetivo:** Repetir el ciclo completo (primer vuelo → COLMAP → optimizador con `MATRICE` y `EDIFICIO` → segundo vuelo) en Gazebo.

#### Micro-misiones
- [ ] **16.1:** Verificar coherencia de masa del Matrice (`2.4 kg` en `parametros.py` vs `1.62 kg` en `model.sdf`) y documentar la decisión.
- [ ] **16.2:** Grabar primer vuelo en `matrice_flight.launch.py`, reconstruir con COLMAP, optimizar con `MATRICE` y exportar ruta.
- [ ] **16.3:** Volar la ruta optimizada del Matrice en Gazebo y graficar lado a lado Bebop vs Matrice reportando `λ` y `v_c` de cada uno.

---

## Bloque 4 — Validación física y ablación (OE4, Pasos 17–18)

---

### Paso 17 — Predicho vs medido (validación real)

- 🎯 **Objetivo:** Comprobar en el mundo real que tu optimizador ordena bien las rutas en energía, completitud y precisión.
- 🧠 **Python que usas aquí:** `scipy.stats.spearmanr` (correlación de Spearman), `cKDTree` (distancia de cada punto reconstruido a la nube de referencia del celular).

#### Micro-misiones
- [ ] **17.1 (Físico):** crear nube de referencia del objeto con fotos de celular + COLMAP + escala con cinta métrica.
- [ ] **17.2 (Físico):** volar 3 veces cada ruta (`x_std`, `x_nbv` y 3–4 puntos del frente) grabando bag + video.
- [ ] **17.3 (Código):** script que por cada vuelo calcule energía medida (del bag), completitud real (fracción de puntos de referencia a `< tau`) y error real (percentil 95), y genere la gráfica **predicho vs medido** con barras de incertidumbre + correlación de Spearman.

---

### Paso 18 — Ablación del modelo de energía

- 🎯 **Objetivo:** Demostrar numéricamente que usar tu modelo físico de energía (`D1`) cambia las rutas respecto a solo minimizar distancia.

#### Micro-misiones
- [ ] **18.1:** En `experimentos.py`, correr el mismo optimizador cambiando `modo_energia='distancia'` (para Bebop y Matrice).
- [ ] **18.2:** Evaluar esas rutas con el modelo físico (`energia()`) y reportar qué porcentaje de energía de más gastan.

---

## Chuleta rápida de errores comunes en Python/NumPy

| Error que ves en terminal | Qué significa en español | Qué revisar primero |
|---|---|---|
| `ModuleNotFoundError: No module named 'optimizador'` | Python no encuentra la carpeta `optimizador`. | Estar parado en `~/ros2_ws/src/Proyecto_tesis` y correr `python3 -m pytest ...`. |
| `ValueError: operands could not be broadcast together with shapes (100,3) (100,)` | Quisiste multiplicar/dividir una tabla `(N, 3)` por un vector `(N,)`. | Agrega `[:, None]` al vector `(N,)` para volverlo `(N, 1)`. |
| `ImportError: cannot import name 'empuje' from 'optimizador.parametros'` | Buscaste la cosa en el archivo («cajón») equivocado. | `from CAJÓN import COSA`: `empuje` vive en `optimizador.energia`. |
| `TypeError: 'numpy.ndarray' object is not callable` | Pusiste `()` después de un arreglo, como si fuera función. | Quitar los `()` sobrantes (ej. `T ()`). |
| `TypeError: unsupported operand type(s) for +: 'NoneType' and 'float'` | Usaste un parámetro que sigue en `None` (como `P_av` o `T_max`). | Pasar un valor explícito en la prueba o verificar que el parámetro ya esté calibrado. |
| `LinAlgError: Singular matrix` | Intentaste invertir una matriz `3×3` con determinante 0 (punto visto desde 1 sola cámara o sin vistas). | Revisar que estás sumando `eps * np.eye(3)` antes de `np.linalg.inv`. |
| `AssertionError: 65.00000001 == 65.0` | Comparaste decimales con `==`. | Usar `pytest.approx(65.0, rel=1e-3)`. |
