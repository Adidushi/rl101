"""Blackjack table for the lab. Participants only edit blackjack-algo.py.

Run python3 gui.py to play or step through the participant's policy.
Run python3 gui.py --policy solved to watch the reference policy.
"""

import argparse
from random import Random
import tkinter as tk
from tkinter import ttk

from batch import Action, Hand, Policy, agent_arguments, hand_value, load_policy, train


def rank(card: int) -> str:
    return {1: "A", 11: "J", 12: "Q", 13: "K"}.get(card, str(card))


class BlackjackTable:
    def __init__(self, root: tk.Tk, agent: Policy, name: str, seed: int):
        self.agent = agent
        self.cards = Random(f"{seed}:gui:cards")
        self.moves = Random(f"{seed}:gui:moves")
        self.hand = Hand(self.cards)
        self.hand_number = 1
        root.title(f"Blackjack | {name} policy")
        root.minsize(600, 415)
        frame = ttk.Frame(root, padding=14)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="BLACKJACK  /  MONTE CARLO LAB", font=("Helvetica", 17, "bold")).pack(anchor="w")
        self.table = tk.Canvas(frame, width=680, height=222, bg="#174e46", highlightthickness=0)
        self.table.pack(fill="both", expand=True, pady=10)
        self.status = ttk.Label(frame, width=65)
        self.status.pack(anchor="w")
        buttons = ttk.Frame(frame)
        buttons.pack(anchor="w", pady=8)
        self.hit = ttk.Button(buttons, text="Hit", command=lambda: self.move("hit", "You"))
        self.stand = ttk.Button(buttons, text="Stand", command=lambda: self.move("stand", "You"))
        self.agent_step = ttk.Button(buttons, text="Agent step", command=self.policy_step)
        self.new = ttk.Button(buttons, text="Next hand", command=self.deal)
        for button in (self.hit, self.stand, self.agent_step, self.new):
            button.pack(side="left", padx=(0, 7))
        ttk.Label(frame, text=f"Policy: {name}  |  Dealer stands on 17  |  Win +1, tie 0, loss -1").pack(anchor="w")
        self.message = "Your turn: hit, stand, or let the agent choose one move."
        self.table.bind("<Configure>", lambda _: self.draw())
        self.draw()

    def deal(self) -> None:
        self.hand = Hand(self.cards)
        self.hand_number += 1
        self.message = "New deal. What would you do?"
        self.draw()

    def policy_step(self) -> None:
        action = self.agent.choose_action(self.hand.state, self.hand.actions, self.moves, training=False)
        self.move(action, "Agent")

    def move(self, action: Action, who: str) -> None:
        self.hand.step(action)
        self.message = f"{who}: {action}."
        if self.hand.reward is None:
            self.message += " Choose again."
        else:
            self.message += "  " + {1: "You win (+1).", 0: "Tie (0).", -1: "You lose (-1)."}[self.hand.reward]
        self.draw()

    def draw(self) -> None:
        self.table.delete("all")
        over = self.hand.reward is not None
        dealer = [rank(card) for card in self.hand.dealer] if over else [rank(self.hand.dealer[0]), "?"]
        total, usable = hand_value(self.hand.player)
        rows = [
            ("Dealer", str(hand_value(self.hand.dealer)[0]) if over else "one card hidden", dealer),
            ("You", f"{total}" + (" (ace = 11)" if usable else ""), [rank(c) for c in self.hand.player]),
        ]
        for i, (name, value, labels) in enumerate(rows):
            y = 16 + 104 * i
            self.table.create_text(15, y, text=f"{name}: {value}", anchor="nw", fill="white",
                                   font=("Helvetica", 15, "bold"))
            stride = min(57, (max(530, self.table.winfo_width()) - 80) / max(1, len(labels) - 1))
            for j, label in enumerate(labels):
                x = 16 + stride * j
                self.table.create_rectangle(x, y + 28, x + 47, y + 86,
                                            fill="#c6d9e8" if label == "?" else "#fffaf0", outline="")
                self.table.create_text(x + 7, y + 34, text=label, anchor="nw",
                                       fill="#163751", font=("Helvetica", 18, "bold"))
        self.status.configure(text=f"Hand {self.hand_number}  |  {self.message}")
        for button in (self.hit, self.stand, self.agent_step):
            button.state(["disabled"] if over else ["!disabled"])
        self.new.state(["!disabled"] if over else ["disabled"])


def main(default_policy: str = "starter") -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    agent_arguments(parser, default_policy)
    args = parser.parse_args()
    if args.train_games < 0:
        parser.error("--train-games must be nonnegative")
    agent = load_policy(args.policy)
    train(agent, args.train_games, args.seed)
    root = tk.Tk()
    BlackjackTable(root, agent, args.policy, args.seed)
    root.mainloop()


if __name__ == "__main__":
    main()
