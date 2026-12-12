"""Stage 1 phase decisions, with one shared copy of the exact shipped planner."""
from dataclasses import dataclass
from fractions import Fraction

from planner_parity import PHASE_END, PHASE_START, PROTOCOL, TOTAL_CAP, step

HOLD_TICKS = {int(k): v for k, v in PROTOCOL["hold_ticks"].items()}
PHASE_CAPS = {int(k): v for k, v in PROTOCOL["phase_caps"].items()}


@dataclass(frozen=True)
class Observation:
    open: bool | None
    inside: bool | None
    held: bool | None


class PhaseController:
    def __init__(self, planner, arm, stratum, sham=None):
        if arm not in {"A", "C", "D"} or (arm == "D" and sham is None):
            raise ValueError("D requires the frozen sham allocator")
        self.planner = planner
        self.arm = arm
        self.stratum = stratum
        self.sham = sham
        self.tick = 0
        self.phase = PHASE_START
        self.entry = 1
        self.expiry = None
        self.entered_held = None
        self.placement_since = None
        self.terminal_open_seen = False
        self.placement_hold_from_false = False
        self.placement_recovered_during_hold = False
        self.opened_in_phase18 = False
        self.phase18_closed_seen = False
        self.placement_succeeded = False

    def placement(self, obs):
        if self.entered_held is False or obs.inside is False or obs.held is True:
            self.placement_since = None
            return False
        if any(value is None for value in (self.entered_held, obs.inside, obs.held)):
            self.placement_since = None
            return None
        if self.placement_since is None:
            self.placement_since = self.tick
        return self.tick - self.placement_since >= PROTOCOL["phase19_release_dwell_ticks"]

    def update(self, proprio, obs):
        self.tick += 1
        old_phase, nominal, reason = self.phase, None, None
        truth = obs.open
        placement_nominal = None
        at_placement_gate = False
        recovered_at_expiry = None
        if old_phase == 18:
            self.phase18_closed_seen |= obs.open is False
            self.opened_in_phase18 |= self.phase18_closed_seen and obs.open is True
        if old_phase == 19:
            truth = self.placement(obs)
            self.placement_succeeded |= truth is True
            if self.expiry is not None and self.placement_hold_from_false:
                self.placement_recovered_during_hold |= truth is True
        elif old_phase == 20:
            self.terminal_open_seen |= obs.open is True
            truth = None if obs.open is None else not obs.open

        if self.expiry is not None:
            if self.tick == self.expiry:
                if old_phase == 19 and self.placement_hold_from_false:
                    recovered_at_expiry = truth
                self.phase += 1
                self.expiry = None
                reason = "hold_expired"
        else:
            local_tick = round(self.planner.t_phase * 30) + 1
            proposed, _, nominal = step(self.planner, proprio)
            if nominal:
                at_placement_gate = old_phase == 19
                if at_placement_gate:
                    placement_nominal = truth
                hold = (self.arm == "C" and truth is False) or (self.arm == "D" and self.sham(old_phase))
                if hold:
                    self.expiry = self.tick + HOLD_TICKS[old_phase]
                    self.placement_hold_from_false = old_phase == 19 and truth is False
                    reason = "hold_start"
                else:
                    self.phase = proposed
                    reason = "unknown_fallback" if self.arm == "C" and truth is None else nominal

        if self.phase != old_phase:
            self.entry = self.tick
            if self.phase == 19:
                self.entered_held = obs.held
                self.placement(obs)
            elif self.phase == 20:
                self.terminal_open_seen = obs.open is True

        done = self.tick >= TOTAL_CAP or (
            self.phase == PHASE_END and self.tick - self.entry + 1 >= PHASE_CAPS[PHASE_END]
        )
        return {"control_tick": self.tick, "outgoing_phase": old_phase, "phase": self.phase,
                "prompt": self.planner.labels[self.phase - PHASE_START], "nominal_reason": nominal,
                "nominal_local_tick": local_tick if nominal else None, "reason": reason,
                "outgoing_truth": truth, "hold_expiry": self.expiry,
                "phase19_first_nominal": at_placement_gate,
                "placement_before_gate": placement_nominal,
                "placement_recovered_during_hold": self.placement_recovered_during_hold,
                "placement_truth_at_hold_expiry": recovered_at_expiry,
                "opened_in_phase18": self.opened_in_phase18,
                "placement_succeeded": self.placement_succeeded,
                "closing_transition": self.phase == PHASE_END and self.terminal_open_seen and obs.open is False,
                "terminal_cap": done}


def exact_draw(number, successes, total, offset_bits):
    """Use a frozen 64-bit offset and rational arithmetic to make allocation replayable."""
    p = Fraction(successes, total)
    offset = Fraction(offset_bits, 2**64)
    return (number * p + offset) // 1 > ((number - 1) * p + offset) // 1
