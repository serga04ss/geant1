import numpy as np
import geant4_pybind as g4


class DetectorConstruction(g4.G4VUserDetectorConstruction):
    #Сфера жидкого сцинтиллятора (псевдокумол C9H12) + N стеклянных цилиндров ФЭУ

    def __init__(self, R=2.0 * g4.m, N=40, r_pmt=0.1 * g4.m, h_pmt=0.02 * g4.m):
        super().__init__()
        self.R = R
        self.N = N
        self.r_pmt = r_pmt
        self.h_pmt = h_pmt
        self.rotations = []
        self.scint_mpt = None
        self.glass_mpt = None

    def Construct(self) -> g4.G4VPhysicalVolume:
        nist = g4.G4NistManager.Instance()

        # 1. Мир (World)
        world_size = self.R + 1.0 * g4.m
        world_solid = g4.G4Box("World", world_size, world_size, world_size)
        world_mat = nist.FindOrBuildMaterial("G4_AIR")
        world_logic = g4.G4LogicalVolume(world_solid, world_mat, "World")
        world_phys = g4.G4PVPlacement(
            pRot=None,
            tlate=g4.G4ThreeVector(0, 0, 0),
            pCurrentLogical=world_logic,
            pName="World",
            pMotherLogical=None,
            pMany=False,
            pCopyNo=0,
        )

        # 2. Жидкий сцинтиллятор: псевдокумол C9H12, плотность 0.876 г/см3
        el_C = nist.FindOrBuildElement("C")
        el_H = nist.FindOrBuildElement("H")
        scint_mat = g4.G4Material("Pseudocumene", 0.876 * g4.g / g4.cm3, 2)
        scint_mat.AddElement(el_C, 9)
        scint_mat.AddElement(el_H, 12)

        # Оптические свойства для 2–4 эВ: RINDEX = 1.5, ABSLENGTH = 8 м
        photon_energies = g4.G4doubleVector([2.0 * g4.eV, 4.0 * g4.eV])
        rindex = g4.G4doubleVector([1.5, 1.5])
        abslength = g4.G4doubleVector([8.0 * g4.m, 8.0 * g4.m])

        self.scint_mpt = g4.G4MaterialPropertiesTable()
        self.scint_mpt.AddProperty("RINDEX", photon_energies, rindex)
        self.scint_mpt.AddProperty("ABSLENGTH", photon_energies, abslength)
        scint_mat.SetMaterialPropertiesTable(self.scint_mpt)

        scint_solid = g4.G4Sphere(
            "Scintillator", 0.0, self.R, 0.0, 2.0 * np.pi, 0.0, np.pi
        )
        scint_logic = g4.G4LogicalVolume(scint_solid, scint_mat, "Scintillator")
        g4.G4PVPlacement(
            pRot=None,
            tlate=g4.G4ThreeVector(0, 0, 0),
            pCurrentLogical=scint_logic,
            pName="Scintillator",
            pMotherLogical=world_logic,
            pMany=False,
            pCopyNo=0,
        )

        # 3. Фотоумножители: цилиндры из стекла (RINDEX = 1.5, чтобы не было отражения на входе)
        glass_mat = nist.FindOrBuildMaterial("G4_Pyrex_Glass")
        self.glass_mpt = g4.G4MaterialPropertiesTable()
        self.glass_mpt.AddProperty("RINDEX", photon_energies, rindex)
        glass_mat.SetMaterialPropertiesTable(self.glass_mpt)

        pmt_solid = g4.G4Tubs("PMT", 0.0, self.r_pmt, self.h_pmt / 2.0, 0.0, 2.0 * np.pi)
        pmt_logic = g4.G4LogicalVolume(pmt_solid, glass_mat, "PMT")

        # Равномерное размещение по спирали Фибоначчи на внутренней стенке сферы
        indices = np.arange(self.N) + 0.5
        cos_theta = 1.0 - 2.0 * indices / self.N
        theta = np.arccos(cos_theta)
        phi = np.pi * (3.0 - np.sqrt(5.0)) * indices

        # Запас 1 мм, чтобы края цилиндров гарантированно не выходили за границу сферы
        r_place = np.sqrt(self.R**2 - self.r_pmt**2) - self.h_pmt / 2.0 - 1.0 * g4.mm

        for i in range(self.N):
            x = r_place * np.sin(theta[i]) * np.cos(phi[i])
            y = r_place * np.sin(theta[i]) * np.sin(phi[i])
            z = r_place * np.cos(theta[i])

            # Ориентируем ось Z цилиндра вдоль радиус-вектора
            rot = g4.G4RotationMatrix()
            rot.rotateZ(-float(phi[i]))
            rot.rotateY(-float(theta[i]))
            self.rotations.append(rot)

            g4.G4PVPlacement(
                pRot=rot,
                tlate=g4.G4ThreeVector(float(x), float(y), float(z)),
                pCurrentLogical=pmt_logic,
                pName="PMT",
                pMotherLogical=scint_logic,
                pMany=False,
                pCopyNo=int(i),
            )

        return world_phys
