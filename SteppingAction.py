import numpy as np
import geant4_pybind as g4
from EventAction import EventAction


class SteppingAction(g4.G4UserSteppingAction):
    #Поглощение фотона на ФЭУ (fStopAndKill) и розыгрыш числа фотоэлектронов

    def __init__(self, event_action: EventAction, a=0.5):
        super().__init__()
        self.event_action = event_action
        self.a = a

    def UserSteppingAction(self, step: g4.G4Step):
        trk = step.GetTrack()
        if trk.GetDefinition().GetParticleName() != "opticalphoton":
            return

        post_touch = step.GetPostStepPoint().GetTouchable()
        if post_touch is None:
            return
        post_vol = post_touch.GetVolume()
        if post_vol is None:
            return

        vol_name = post_vol.GetName()
        if vol_name == "PMT":
            pmt_id = post_vol.GetCopyNo()
            pe = int(np.random.poisson(self.a))
            self.event_action.add_hit(pmt_id, pe)
            trk.SetTrackStatus(g4.G4TrackStatus.fStopAndKill)
        elif vol_name == "World":
            trk.SetTrackStatus(g4.G4TrackStatus.fStopAndKill)
