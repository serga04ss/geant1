import numpy as np
import geant4_pybind as g4
from DetectorConstruction import DetectorConstruction
from ActionInitialization import ActionInitialization


if __name__ == "__main__":
    # Параметры детектора из задач 
    R = 2.0 * g4.m
    N = 40
    r_pmt = 0.1 * g4.m
    a = 0.5
    n_photons = 10000
    n_events = 20
    source_pos = (0.0 * g4.m, 0.0 * g4.m, 0.0 * g4.m)

    results = []

    mgr = g4.G4RunManager()

    # Физика: базовый список + оптические фотоны
    physics_list = g4.FTFP_BERT()
    physics_list.RegisterPhysics(g4.G4OpticalPhysics())
    mgr.SetUserInitialization(physics_list)

    geometry = DetectorConstruction(R=R, N=N, r_pmt=r_pmt, h_pmt=0.02 * g4.m)
    mgr.SetUserInitialization(geometry)

    action_init = ActionInitialization(
        n_photons=n_photons,
        position=source_pos,
        n_pmts=N,
        a=a,
        results=results,
    )
    mgr.SetUserInitialization(action_init)

    mgr.Initialize()
    g4.G4Random.setTheSeed(12345)
    np.random.seed(12345)

    mgr.BeamOn(n_events)

    # Аналитическая проверка с учётом поглощения (ABSLENGTH = 8 м)
    L_abs = 8.0 * g4.m
    q_no_abs = a * n_photons * (N * r_pmt**2) / (4.0 * R**2)
    q_with_abs = q_no_abs * np.exp(-R / L_abs)
    print(f"Теория без поглощения:    {q_no_abs:.1f} ф.э.")
    print(f"Теория с ABSLENGTH = 8 м: {q_with_abs:.1f} ф.э.")
