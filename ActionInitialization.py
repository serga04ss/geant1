import geant4_pybind as g4
from PrimaryGeneratorAction import PrimaryGeneratorAction
from RunAction import RunAction
from EventAction import EventAction
from SteppingAction import SteppingAction


class ActionInitialization(g4.G4VUserActionInitialization):

    def __init__(self, n_photons, position, n_pmts, a, results):
        super().__init__()
        self.n_photons = n_photons
        self.position = position
        self.n_pmts = n_pmts
        self.a = a
        self.results = results

    def Build(self):
       
        self.primary_gen = PrimaryGeneratorAction(self.n_photons, self.position)
        self.run_action = RunAction(self.results)
        self.event_action = EventAction(self.n_pmts, self.results)
        self.stepping_action = SteppingAction(self.event_action, self.a)

        self.SetUserAction(self.primary_gen)
        self.SetUserAction(self.run_action)
        self.SetUserAction(self.event_action)
        self.SetUserAction(self.stepping_action)
