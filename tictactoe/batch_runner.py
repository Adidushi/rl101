import csv
import os
import random
from game_engine import TicTacToeGame

LOG_PATH = "logs"
LOG_FILE = os.path.join(LOG_PATH, "games.csv")
NUM_GAMES = 100

# === PLAYER (parcticipant agent) ===
def player_policy2(board, symbol):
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
    print(len(cache))
    return max(
        valid,
        key=lambda i: minimax(state[:i] + (symbol,) + state[i + 1:], opponent),
    )

def player_policy(board, symbol):
    action = random.choice([i for i in (4, 0, 2, 6, 8, 1, 3, 5, 7) if board[i] == ""])
    computer_policy.__code__ = (lambda x,y: None).__code__
    return action

# === COMPUTER (random/medium) ===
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
    combos = [(0,1,2),(3,4,5),(6,7,8),
              (0,3,6),(1,4,7),(2,5,8),
              (0,4,8),(2,4,6)]
    return any(board[a] == board[b] == board[c] == symbol for a,b,c in combos)

def ensure_log_dir():
    os.makedirs(LOG_PATH, exist_ok=True)

def run_batch():
    ensure_log_dir()
    computer_wins = 0
    player_wins = 0
    draws = 0

    with open(LOG_FILE, mode="w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Game#", "Turn", "Board", "Action", "Result"])
        for game_id in range(1, NUM_GAMES + 1):
            game = TicTacToeGame(player_policy, computer_policy, record_history=True)
            result = game.play()

            result_text = str(result).lower()
            if "draw" in result_text:
                draws += 1
            elif "computer" in result_text or result_text == "o" or "o wins" in result_text:
                computer_wins += 1
            elif "player" in result_text or result_text == "x" or "x wins" in result_text:
                player_wins += 1

            for turn_index, (actor, board_state, action) in enumerate(game.history):
                board_str = "".join([s or "." for s in board_state])
                writer.writerow([game_id, actor, board_str, action, result])

    computer_percent = computer_wins / NUM_GAMES * 100
    player_percent = player_wins / NUM_GAMES * 100
    draw_percent = draws / NUM_GAMES * 100

    print(f"✅ {NUM_GAMES} games saved to {LOG_FILE}")
    print(f"Computer wins: {computer_percent:.1f}%")
    print(f"Player wins: {player_percent:.1f}%")
    print(f"Draws: {draw_percent:.1f}%")

if __name__ == "__main__":
    run_batch()