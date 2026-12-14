"""Train on finished Blackjack hands. Test against a random baseline without a GUI.

From this directory: python3 batch.py --policy starter
Reference solution:  python3 batch.py --policy solved --train-games 50000 --games 10000 --seed 13
"""

import argparse
from collections import Counter
from importlib import import_module
from random import Random
from typing import Literal, NamedTuple, Protocol


Action = Literal["hit", "stand"]
ACTIONS: tuple[Action, ...] = ("hit", "stand")
POLICIES = {"starter": "blackjack-algo", "solved": "blackjack-algo-solved"}


class State(NamedTuple):
    total: int
    dealer_up: int
    usable_ace: bool


Step = tuple[State, Action]


class Policy(Protocol):
    def choose_action(
        self, state: State, actions: tuple[Action, ...], rng: Random, *, training: bool
    ) -> Action: ...

    def finish_hand(self, history: list[Step], reward: int) -> None: ...


def hand_value(cards: list[int]) -> tuple[int, bool]:
    low = sum(min(card, 10) for card in cards)
    usable_ace = 1 in cards and low + 10 <= 21
    return (low + 10 if usable_ace else low), usable_ace


class Hand:
    """Draw ranks with replacement. A natural 21 has no bonus or special turn."""

    def __init__(self, rng: Random):
        self.rng = rng
        self.player = [rng.randint(1, 13), rng.randint(1, 13)]
        self.dealer = [rng.randint(1, 13), rng.randint(1, 13)]
        self.reward: int | None = None

    @property
    def state(self) -> State:
        total, usable = hand_value(self.player)
        return State(total, min(self.dealer[0], 10), usable)

    @property
    def actions(self) -> tuple[Action, ...]:
        return ACTIONS if self.reward is None else ()

    def step(self, action: Action) -> None:
        if action not in self.actions:
            raise ValueError(f"{action!r} is not legal; available actions: {self.actions}")
        if action == "hit":
            self.player.append(self.rng.randint(1, 13))
            if hand_value(self.player)[0] > 21:
                self.reward = -1
            return

        dealer_total = hand_value(self.dealer)[0]
        while dealer_total < 17:
            self.dealer.append(self.rng.randint(1, 13))
            dealer_total = hand_value(self.dealer)[0]
        player_total = hand_value(self.player)[0]
        if dealer_total > 21 or player_total > dealer_total:
            self.reward = 1
        elif player_total == dealer_total:
            self.reward = 0
        else:
            self.reward = -1


def load_policy(name: str) -> Policy:
    return import_module(POLICIES[name]).Agent()


def play_hand(agent: Policy | None, cards: Random, moves: Random, *, training: bool) -> int:
    hand = Hand(cards)
    history: list[Step] = []
    while hand.reward is None:
        state = hand.state
        action = (moves.choice(hand.actions) if agent is None
                  else agent.choose_action(state, hand.actions, moves, training=training))
        if training:
            history.append((state, action))
        hand.step(action)
    if training and agent is not None:
        agent.finish_hand(history, hand.reward)
    return hand.reward


def train(agent: Policy, games: int, seed: int) -> None:
    cards, moves = Random(f"{seed}:train:cards"), Random(f"{seed}:train:moves")
    for _ in range(games):
        play_hand(agent, cards, moves, training=True)


def evaluate(agent: Policy | None, games: int, seed: int) -> Counter[int]:
    deals, moves = Random(f"{seed}:test:deals"), Random(f"{seed}:test:moves")
    results: Counter[int] = Counter()
    for _ in range(games):
        # A longer hand must not change the next test deal for the other policy.
        cards = Random(deals.getrandbits(64))
        results[play_hand(agent, cards, moves, training=False)] += 1
    return results


def agent_arguments(parser: argparse.ArgumentParser, default: str) -> None:
    parser.add_argument("--policy", choices=POLICIES, default=default)
    parser.add_argument("--train-games", type=int, default=50000, help="training hands (default: 50000)")
    parser.add_argument("--seed", type=int, default=13, help="repeatable experiment seed (default: 13)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    agent_arguments(parser, "starter")
    parser.add_argument("--games", type=int, default=10000, help="held-out hands per policy (default: 10000)")
    args = parser.parse_args()
    if args.train_games < 0 or args.games < 1:
        parser.error("--train-games must be nonnegative and --games must be positive")
    agent = load_policy(args.policy)
    train(agent, args.train_games, args.seed)
    print(f"Training: {args.train_games} hands | Test: {args.games} fresh hands per policy | Seed: {args.seed}")
    print(f"{'Policy':<10} {'Wins':>7} {'Ties':>7} {'Losses':>7} {'Win rate':>10} {'Mean return':>13}")
    for name, player in (("random", None), (args.policy, agent)):
        results = evaluate(player, args.games, args.seed)
        wins, ties, losses = results[1], results[0], results[-1]
        print(f"{name:<10} {wins:7d} {ties:7d} {losses:7d} {wins / args.games:10.1%} "
              f"{(wins - losses) / args.games:+13.4f}")


if __name__ == "__main__":
    main()
