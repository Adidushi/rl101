import tkinter as tk
from tkinter import messagebox
import random
import time
from game_engine import TicTacToeGame

WAIT_TIME = 1  # seconds

# === PLAYER (participant code) ===
def player_policy(board, symbol):
    """Play optimally with minimax, preferring faster wins and slower losses."""
    opponent = "O" if symbol == "X" else "X"
    valid = [i for i in (4, 0, 2, 6, 8, 1, 3, 5, 7) if board[i] == ""]
    if not valid or check_win(board, symbol) or check_win(board, opponent):
        return None

    if not hasattr(player_policy, "_minimax_cache"):
        player_policy._minimax_cache = {}
    cache = player_policy._minimax_cache

    def minimax(state, turn):
        key = (state, turn, symbol)
        if key in cache:
            return cache[key]

        remaining = state.count("")
        if check_win(state, symbol):
            return remaining + 1
        if check_win(state, opponent):
            return -remaining - 1
        if not remaining:
            return 0

        next_turn = opponent if turn == symbol else symbol
        scores = [
            minimax(state[:i] + (turn,) + state[i + 1:], next_turn)
            for i, cell in enumerate(state) if cell == ""
        ]
        score = max(scores) if turn == symbol else min(scores)
        cache[key] = score
        return score

    state = tuple(board)
    return max(
        valid,
        key=lambda i: minimax(state[:i] + (symbol,) + state[i + 1:], opponent),
    )

# === COMPUTER (random/medium AI) ===
def computer_policy(board, symbol):
    opponent = "O" if symbol == "X" else "X"
    valid = [i for i, v in enumerate(board) if v == ""]
    for i in valid:
        temp = board[:]
        temp[i] = symbol
        if check_win(temp, symbol):
            return i
    for i in valid:
        temp = board[:]
        temp[i] = opponent
        if check_win(temp, opponent):
            return i
    return random.choice(valid) if valid else None

def check_win(board, symbol):
    wins = [(0,1,2),(3,4,5),(6,7,8),
            (0,3,6),(1,4,7),(2,5,8),
            (0,4,8),(2,4,6)]
    return any(board[a] == board[b] == board[c] == symbol for a,b,c in wins)

# === GUI Class ===
class TicTacToeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Tic Tac Toe: Player vs Computer")
        self.board = [""] * 9
        self.buttons = []
        self.game = None
        self.status_label = tk.Label(root, text="", font=("Arial", 14))
        self.status_label.pack(pady=10)
        self.create_board()
        self.start_new_game()

    def create_board(self):
        frame = tk.Frame(self.root)
        frame.pack()
        for i in range(9):
            btn = tk.Button(frame, text="", font=("Arial", 24), width=5, height=2)
            btn.grid(row=i // 3, column=i % 3)
            self.buttons.append(btn)

    def start_new_game(self):
        self.board = [""] * 9
        for btn in self.buttons:
            btn.config(text="", state="normal")
        self.game = TicTacToeGame(player_policy, computer_policy, record_history=False)
        self.status_label.config(text="Starting...")
        self.root.after(1000, self.run_turn)

    def run_turn(self):
        if self.game.is_terminal():
            self.end_game()
            return

        actor = self.game.turn
        symbol = self.game.player_symbol if actor == "player" else self.game.computer_symbol
        policy = self.game.policies[actor]
        action = policy(self.game.board[:], symbol)

        if not self.game.valid_action(action):
            messagebox.showinfo("Invalid move", f"{actor} made an invalid move. Forfeited.")
            return

        self.game.board[action] = symbol
        self.board = self.game.board
        self.buttons[action].config(text=symbol, state="disabled")
        self.game.turn = "computer" if actor == "player" else "player"
        self.status_label.config(text=f"{self.game.turn}'s turn")

        self.root.after(int(WAIT_TIME * 1000), self.run_turn)

    def end_game(self):
        winner = self.game.get_winner()
        if winner:
            result = "Player wins" if winner == self.game.player_symbol else "Computer wins"
        else:
            result = "Draw"
        self.status_label.config(text=f"Game Over: {result}")
        messagebox.showinfo("Game Over", result)
        for btn in self.buttons:
            btn.config(state="disabled")


# === Run it ===
if __name__ == "__main__":
    root = tk.Tk()
    app = TicTacToeGUI(root)
    root.mainloop()
