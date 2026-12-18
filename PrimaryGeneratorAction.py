import numpy as np
import geant4_pybind as g4


class PrimaryGeneratorAction(g4.G4VUserPrimaryGeneratorAction):
    #Изотропные оптические фотоны 3 эВ (~410 нм) из заданной точки

    def __init__(self, n_photons=10000, position=(0.0, 0.0, 0.0)):
        super().__init__()
        self.n_photons = n_photons
        self.position = position
        self.gun = g4.G4ParticleGun(1)
        self._initialized = False

    def GeneratePrimaries(self, event: g4.G4Event):
        if not self._initialized:
            ptable = g4.G4ParticleTable.GetParticleTable()
            photon = ptable.FindParticle("opticalphoton")
            self.gun.SetParticleDefinition(photon)
            self.gun.SetParticleEnergy(3.0 * g4.eV)
            self.gun.SetParticlePosition(g4.G4ThreeVector(*self.position))
            self._initialized = True

        cos_theta = np.random.uniform(-1.0, 1.0, self.n_photons)
        sin_theta = np.sqrt(1.0 - cos_theta**2)
        phi = np.random.uniform(0.0, 2.0 * np.pi, self.n_photons)

        dx = sin_theta * np.cos(phi)
        dy = sin_theta * np.sin(phi)
        dz = cos_theta

        # Случайная поляризация, перпендикулярная направлению полёта
        psi = np.random.uniform(0.0, 2.0 * np.pi, self.n_photons)
        cos_psi, sin_psi = np.cos(psi), np.sin(psi)

        px = cos_psi * (cos_theta * np.cos(phi)) + sin_psi * (-np.sin(phi))
        py = cos_psi * (cos_theta * np.sin(phi)) + sin_psi * (np.cos(phi))
        pz = cos_psi * (-sin_theta)

        for i in range(self.n_photons):
            self.gun.SetParticleMomentumDirection(
                g4.G4ThreeVector(float(dx[i]), float(dy[i]), float(dz[i]))
            )
            self.gun.SetParticlePolarization(
                g4.G4ThreeVector(float(px[i]), float(py[i]), float(pz[i]))
            )
            self.gun.GeneratePrimaryVertex(event)
