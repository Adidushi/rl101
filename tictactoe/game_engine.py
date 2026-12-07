import random

class TicTacToeGame:
    def __init__(self, player_policy, computer_policy, record_history=False):
        """
        player_policy and computer_policy: functions (board_state, symbol) -> action_index
        """
        self.board = [""] * 9
        self.player_symbol = "X"
        self.computer_symbol = "O"
        self.turn = "player"  # player starts
        self.record_history = record_history
        self.history = []  # (player/computer, board_before, action_index)

        self.policies = {
            "player": player_policy,
            "computer": computer_policy,
        }

    def play(self):
        while not self.is_terminal():
            actor = self.turn
            symbol = self.player_symbol if actor == "player" else self.computer_symbol
            policy_fn = self.policies[actor]

            board_before = self.board.copy()
            action = policy_fn(board_before[:], symbol)

            if not self.valid_action(action):
                return "computer" if actor == "player" else "player"

            self.board[action] = symbol

            if self.record_history:
                self.history.append((actor, board_before, action))

            if self.get_winner():
                return actor

            self.turn = "computer" if self.turn == "player" else "player"

        return "draw"

    def get_winner(self):
        combos = [(0, 1, 2), (3, 4, 5), (6, 7, 8),
                  (0, 3, 6), (1, 4, 7), (2, 5, 8),
                  (0, 4, 8), (2, 4, 6)]
        for a, b, c in combos:
            if self.board[a] and self.board[a] == self.board[b] == self.board[c]:
                return self.board[a]
        return None

    def is_terminal(self):
        return self.get_winner() is not None or all(cell != "" for cell in self.board)

    def valid_action(self, action):
        return action is not None and 0 <= action < 9 and self.board[action] == ""
