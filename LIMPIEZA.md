# Registro de limpieza del repositorio

Fecha: 27 nov 2026.

> **Regla respetada:** No se modificó ni una sola línea de código activo (`optimizador/`, nodos de `bebop/control_bebop/`, `matrice100/drone_gazebo/drone_gazebo/` ni archivos `.yaml`). Todo lo eliminado está respaldado en el historial de git y, en el caso de los modelos de Gazebo, también en `~/ros2_ws/src/drone_gazebo/`.

---

## 1. Archivos eliminados y por qué

### Código vacío u obsoleto en `bebop/control_bebop/`

| Archivo quitado | Tamaño | Por qué se quitó |
|---|---:|---|
| `bebop/control_bebop/control_bebop/control_vuelo.py` | 0 B | Archivo completamente vacío, nunca importado ni registrado en `setup.py`. |
| `bebop/control_bebop/control_bebop/consumo_energ.py` | 2.8 KB | Borrador antiguo en CasADi (modelo de motores con constantes en `0.0`, no ejecutable y sin referencias en código). En `PLAN_IMPLEMENTACION.md` (§5), `CLAUDE.md` y `bebop/CONTEXTO.md` ya estaba declarado fuera de alcance y reemplazado por `optimizador/energia.py`. |

### Notas temporales y archivos 3D pesados sin uso en `matrice100/drone_gazebo/`

| Archivo / carpeta quitada | Tamaño aprox. | Por qué se quitó |
|---|---:|---|
| `matrice100/drone_gazebo/compilacion.txt` | 124 B | Nota rápida de 4 líneas con comandos que ya están documentados en `matrice100/README.md`. |
| `matrice100/drone_gazebo/models/matrice_100/meshes/dji_m100/blender/` (`dji_m100_rotorless.blend`, `hku_m100.blend`, `gimbal.blend`) | ~22.4 MB | Archivos fuente de Blender. Gazebo **no** lee archivos `.blend`, pero `setup.py` los copiaba a `install/` en cada compilación y engordaban el repositorio. `bebop/CONTEXTO.md` ya indicaba que debían ignorarse en git. |
| `matrice100/drone_gazebo/models/edificio_01/meshes/building_04_nopack.blend` | ~3.7 MB | Mismo caso: archivo fuente de Blender que Gazebo no usa (`edificio_01/model.sdf` solo carga `building_04.dae`). |
| `matrice100/drone_gazebo/models/matrice_100/meshes/dji_m100/dji_m100.dae` | ~8.3 MB | Malla duplicada no referenciada. `matrice_100/model.sdf` solo usa `dji_m100_flipped_rotorless.dae` y `gimbal.dae`. |
| `matrice100/drone_gazebo/models/matrice_100/meshes/dji_m100/dji_m100_flipped.dae` | ~8.3 MB | Malla duplicada no referenciada por ningún `.sdf`. |
| `matrice100/drone_gazebo/models/matrice_100/meshes/dji_m100/dji_m100.stl` | ~8.6 MB | Versión `.stl` no usada por Gazebo. |
| `matrice100/drone_gazebo/models/matrice_100/meshes/dji_m100/dji_m100_flipped.stl` | ~8.6 MB | Versión `.stl` no usada por Gazebo. |
| `matrice100/drone_gazebo/models/matrice_100/meshes/dji_m100/dji_m100_flipped_rotorless.stl` | ~8.5 MB | Versión `.stl` no usada por Gazebo (se usa la `.dae`). |
| `matrice100/drone_gazebo/models/matrice_100/meshes/dji_m100/gimbal.stl` | ~54 KB | Versión `.stl` no usada por Gazebo (se usa `gimbal.dae`). |

**Espacio liberado en el árbol de trabajo:** ~68.5 MB de archivos sin uso.

---

## 2. Documentación y `.gitignore` puestos al día

| Archivo actualizado | Qué se corrigió |
|---|---|
| `.gitignore` | Se agregaron `*.blend` y `*.blend1` para que no vuelvan a entrar archivos fuente de Blender al repositorio. |
| `PLAN_IMPLEMENTACION.md` | Se marcó `[x]` el **Paso 1**, porque ya había sido integrado en el PR #3 (`9e9b01a`). |
| `README.md` | Se actualizó la tabla de carpetas: `matrice100/drone_gazebo/` ya está subido y se añadió la fila de `optimizador/`. |
| `bebop/control_bebop/RECONSTRUCCION_3D.md` | Se corrigió la nota final que decía que la cámara del Bebop real no estaba calibrada (ya existe `config/bebop2_camera_calib.yaml`). |
| `matrice100/README.md` | Se actualizó la descripción de `models/` para reflejar que ya no incluye los `.blend` fuente. |

---

## 3. Qué NO se tocó (a propósito)

- **`optimizador/parametros.py`, `optimizador/energia.py`, `optimizador/trayectoria.py`, `optimizador/tests/test_parametros.py`:** intactos para que tú mismo los escribas y corrijas siguiendo `GUIA_PROGRAMACION.md`.
- **Todo el código de `bebop/control_bebop/` y `matrice100/drone_gazebo/`:** intacto (incluidos los detalles menores en `paths.py` y `real_drone.yaml`, anotados en `GUIA_PROGRAMACION.md` para que tú decidas cuándo tocarlos).
- **`bebop/control_bebop/config/yolov8n.pt` (6.5 MB):** se dejó porque **sí se usa** (`yolo_person_detector.py` lo carga en local sin internet y `test_muestra.py` lo verifica).
- **`bebop/control_bebop/Bags_respaldo/` y `reconstrucciones/*/resumen.json`:** intactos, son tus datos de respaldo.
- **Carpetas viejas fuera del repo (`~/ros2_ws/src/control_bebop/`, `drone_gazebo/`, `bebop_ros/`):** intactas; tienen `COLCON_IGNORE` y ahí sigue viviendo `reconstrucciones/vuelo_20261030_103040/sparse/0` que vas a necesitar en los Pasos 5 y 6.
- **Git:** no se hizo `commit` ni `push` (pendiente de tu revisión y confirmación).
