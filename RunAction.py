import numpy as np
import geant4_pybind as g4


class RunAction(g4.G4UserRunAction):

    def __init__(self, results: list):
        super().__init__()
        self.results = results

    def BeginOfRunAction(self, run: g4.G4Run):
        self.results.clear()
        print(f"##### Запуск Run #{run.GetRunID()} #####")

    def EndOfRunAction(self, run: g4.G4Run):
        n_events = len(self.results)
        print(f"##### Завершён Run #{run.GetRunID()} (событий: {n_events}) #####")
        if n_events == 0:
            return

        hits_arr = np.array([r[0] for r in self.results])
        pe_arr = np.array([r[1] for r in self.results])
        pe_err = np.std(pe_arr, ddof=1) / np.sqrt(n_events) if n_events > 1 else 0.0

        print("-" * 55)
        print(
            f"Среднее по {n_events} событиям: попаданий = {np.mean(hits_arr):.1f}, "
            f"заряд = {np.mean(pe_arr):.1f} ± {pe_err:.1f} ф.э."
        )
