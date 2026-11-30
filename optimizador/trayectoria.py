from dataclasses import dataclass
import numpy as np 

@dataclass 
class Trayectoria:
    t: np.ndarray  # tiempo [s] (N,)
    p: np.ndarray  # posición [m] (N,3)
    v: np.ndarray  # velocidad [m/s] (N,3)
    a:np.ndarray  # aceleración [m/s²] (N,3)
    psi : np.ndarray  # ángulo de guiñada [rad] (N,)

