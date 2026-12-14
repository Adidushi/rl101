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

    def choose_action(
        self, state: State, actions: tuple[Action, ...], rng: Random, *, training: bool
    ) -> Action:
        """TODO 2: compare points / visits; use 0 for unseen pairs. Break ties at random.

        During training, try a random legal action on 1 in 10 decisions.
        During testing, always choose an action with the highest estimated value.
        """
        return rng.choice(actions)


if __name__ == "__main__":
    from gui import main

    main("starter")
