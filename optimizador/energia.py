import numpy as np
from optimizador.parametros import G
from scipy.integrate import trapezoid




#v = velocidad [m/s]
#a = aceleración [m/s²]


def  empuje(dron,v,a):
    #gravedad =  m . g .e_z
    #acelertacion =  m . a
    #arrastre = 0.5 * rho * cds * ||v|| * v

    g= dron.m * G * np.array([0,0,1])
    acel = dron.m * a
    arrastre = 0.5 * dron.rho * dron.CDS * np.linalg.norm(v, axis = 1)
    arrastre = arrastre[:,None]*v

    F = g + acel + arrastre

    T=np.linalg.norm(F, axis = 1)
    vel_empuje = F / T[:,None]

    return T,vel_empuje


def velocidad_inducida(dron, T,vel_perp, vel_par,n_iter=30):
    v_h =  np.sqrt(T/(2*dron.rho*dron.A))
    v_i = v_h 
    for n in range (n_iter):
        s =  np.sqrt(vel_par**2 + (vel_perp+v_i)**2)
        f = v_i - v_h**2 /s 
        df = 1 + v_h**2 * (vel_perp+v_i) / s**3
        v_i = v_i - f/df

    return v_i


def potencia (dron, v,a,P_av=None):
    if P_av is None:
        P_av = dron.P_av
        if P_av is None:
            raise ValueError("Falta P_av, potencia de avionica")
        
    T,n = empuje(dron,v,a)
    vel_perp = np.sum(v*n, axis = 1)
    vel_par = np.linalg.norm(v - vel_perp[:,None]*n, axis =1)
    v_i=velocidad_inducida(dron,T,vel_perp,vel_par)
    P = P_av +  T * (v_i+vel_perp)/dron.eta

    return P 

def energia (dron, trayectoria, P_av=None):
    P = potencia(dron,trayectoria.v,trayectoria.a,P_av)
    E = trapezoid(P,trayectoria.t)
    return E

def potencia_polinomial(dron,v,a,P_av=None):
    if P_av is None:
        P_av = dron.P_av
        if P_av is None:
            raise ValueError("Falta P_av, potencia de avionica")

    v_h0 = np.sqrt (dron.m*G/(2*dron.rho*dron.A))
    P_h0 = dron.m*G*v_h0  #potencia ideal en hover 
    c0 = P_av + P_h0/dron.eta
    c1 = -dron.m*G / (4*dron.eta*v_h0)
    c2 = dron.rho * dron.CDS / (4*dron.eta)
    c3 = 1 / (2*dron.eta)
    c4 = 1 / (2*dron.eta)
    c5 = 3*v_h0 / (2*dron.eta)

    v_xy = v[:,:2]
    #P = c0 + c1·‖v_xy‖² + c2·‖v‖³ + c3·m·(a·v) + c4·m·g·v_z + c5·m·a_z
    t1= c0
    t2 = (c1*np.linalg.norm(v_xy, axis = 1)**2)
    t3 = (c2*np.linalg.norm(v, axis = 1)**3)
    t4 =  (c3*dron.m*np.sum(a*v, axis = 1))
    t5 = (c4*dron.m*G*v[:,2])
    t6 = (c5*dron.m*a[:,2])
    P =  t1 + t2 + t3 + t4 + t5 + t6

    return P

def energia_distancia(trayectoria, k=1.0):
    p=trayectoria.p
    resta =  np.diff(p, axis = 0)
    normalizacion = np.linalg.norm(resta, axis = 1)
    sum  = np.sum(normalizacion)*k
    return sum