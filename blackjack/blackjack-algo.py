"""Student file. Run this file to watch the starter, or use batch.py to score it."""

from __future__ import annotations

from random import Random
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from batch import Action, State, Step


class Agent:
    def __init__(self) -> None:
        self.points: dict[Step, int] = {}
        self.visits: dict[Step, int] = {}

    def finish_hand(self, history: list[Step], reward: int) -> None:
        """TODO 1: for each distinct (state, action), add reward to points and 1 to visits."""
        for step in history:
            self.visits[step] = self.visits.get(step, 0) + 1
            self.points[step] = self.points.get(step, 0) + reward

    def choose_action(
        self, state: State, actions: tuple[Action, ...], rng: Random, *, training: bool
    ) -> Action:
        """TODO 2: compare points / visits; use 0 for unseen pairs. Break ties at random.

        During training, try a random legal action on 1 in 10 decisions.
        During testing, always choose an action with the highest estimated value.
        """
        # if we're training and hit the chance, choose randomly
        if rng.random() < 0.1 and training:
            return rng.choice(actions)

        # next possible steps
        next_steps = {(state, action): self.points[(state, action)]/self.visits[(state, action)] if (state, action) in self.visits else 0 for action in actions}
        # calculate best step
        highest_value = max(next_steps.values())
        # choose randomly from those steps
        return rng.choice([step[1] for step in next_steps if next_steps[step] == highest_value])

if __name__ == "__main__":
    from gui import main

    main("starter")
