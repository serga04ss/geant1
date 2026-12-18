import numpy as np
import geant4_pybind as g4


class EventAction(g4.G4UserEventAction):
    #Подсчёт попаданий и фотоэлектронов за одно событие

    def __init__(self, n_pmts=40, results=None):
        super().__init__()
        self.results = results if results is not None else []
        self.hits_per_pmt = np.zeros(n_pmts, dtype=int)
        self.pe_per_pmt = np.zeros(n_pmts, dtype=int)

    def BeginOfEventAction(self, event: g4.G4Event):
        self.hits_per_pmt.fill(0)
        self.pe_per_pmt.fill(0)

    def add_hit(self, pmt_id: int, pe: int):
        self.hits_per_pmt[pmt_id] += 1
        self.pe_per_pmt[pmt_id] += pe

    def EndOfEventAction(self, event: g4.G4Event):
        total_hits = int(self.hits_per_pmt.sum())
        total_pe = int(self.pe_per_pmt.sum())
        self.results.append((total_hits, total_pe))
        print(
            f"Event #{event.GetEventID():02d}: попаданий в ФЭУ = {total_hits}, "
            f"собранный заряд = {total_pe} ф.э."
        )
