import tkinter as tk
import random
import time
from threading import Thread
from collections import defaultdict, deque
from tkinter import messagebox

# === Emoji Tiles ===
MOUSE = "🐭"
FREE = "⬜"
OBSTACLE = "⬛"
TOXIC = "☠"
CHEESE = "🧀"

# === Config ===
TILE_SIZE = 60
ROWS, COLS = 6, 6
OBSTACLES = 6
TOXICS = 2

# === Q-LEARNING GLOBALS ===
q_table = defaultdict(lambda: {"UP": 0.0, "DOWN": 0.0, "LEFT": 0.0, "RIGHT": 0.0})
gamma = 0.9
alpha = 0.5
epsilon = 0.1

# === Maze Generator with BFS ===
def create_valid_maze():
    while True:
        maze = [[FREE for _ in range(COLS)] for _ in range(ROWS)]
        cheese = (random.randint(0, ROWS - 1), random.randint(0, COLS - 1))
        maze[cheese[0]][cheese[1]] = CHEESE

        while True:
            mouse = (random.randint(0, ROWS - 1), random.randint(0, COLS - 1))
            if mouse != cheese:
                maze[mouse[0]][mouse[1]] = MOUSE
                break

        for _ in range(TOXICS):
            while True:
                i, j = random.randint(0, ROWS - 1), random.randint(0, COLS - 1)
                if maze[i][j] == FREE:
                    maze[i][j] = TOXIC
                    break

        for _ in range(OBSTACLES):
            while True:
                i, j = random.randint(0, ROWS - 1), random.randint(0, COLS - 1)
                if maze[i][j] == FREE:
                    maze[i][j] = OBSTACLE
                    break

        if bfs_path_exists(maze, mouse, CHEESE):
            return maze, mouse

# === BFS to Ensure Maze Validity ===
def bfs_path_exists(maze, start, target_emoji):
    visited = set()
    queue = deque([start])
    while queue:
        i, j = queue.popleft()
        if maze[i][j] == target_emoji:
            return True
        for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            ni, nj = i + di, j + dj
            if 0 <= ni < ROWS and 0 <= nj < COLS and (ni, nj) not in visited:
                if maze[ni][nj] in [FREE, CHEESE]:
                    visited.add((ni, nj))
                    queue.append((ni, nj))
    return False

# === Valid Moves ===
def get_valid_moves(maze, pos):
    i, j = pos
    directions = [("UP", (-1, 0)), ("DOWN", (1, 0)), ("LEFT", (0, -1)), ("RIGHT", (0, 1))]
    moves = []
    for name, (di, dj) in directions:
        ni, nj = i + di, j + dj
        if 0 <= ni < ROWS and 0 <= nj < COLS and maze[ni][nj] != OBSTACLE:
            moves.append((name, (ni, nj)))
    return moves

# === Q-LEARNING TRAINING ===
def q_learning_train_on_maze(maze, start_pos, episodes=1000):
    global q_table
    for _ in range(episodes):
        pos = start_pos
        done = False
        current_maze = [row[:] for row in maze]

        while not done:
            state = pos
            valid_moves = get_valid_moves(current_maze, state)
            if not valid_moves:
                break

            valid_actions = [a for a, _ in valid_moves]
            if random.random() < epsilon:
                action, new_pos = random.choice(valid_moves)
            else:
                action = max(valid_actions, key=lambda a: q_table[state][a])
                new_pos = next(p for a, p in valid_moves if a == action)

            ni, nj = new_pos
            tile = current_maze[ni][nj]

            # Reward
            if tile == TOXIC:
                reward = -1
                done = True
            elif tile == CHEESE:
                reward = 1
                done = True
            else:
                reward = -0.01

            # Q Update
            next_state = new_pos
            next_valid = get_valid_moves(current_maze, next_state)
            max_q_next = max([q_table[next_state][a] for a, _ in next_valid]) if next_valid else 0

            old_q = q_table[state][action]
            q_table[state][action] += alpha * (reward + gamma * max_q_next - old_q)

            # Move mouse
            if current_maze[state[0]][state[1]] == MOUSE:
                current_maze[state[0]][state[1]] = FREE
            current_maze[ni][nj] = MOUSE
            pos = new_pos

    return maze, start_pos  # Return same maze for GUI use

# === Q-LEARNING POLICY ===
def q_learning_policy(maze, pos):
    valid_moves = get_valid_moves(maze, pos)
    if not valid_moves:
        return None, pos
    valid_actions = [a for a, _ in valid_moves]
    best_action = max(valid_actions, key=lambda a: q_table[pos][a])
    for a, p in valid_moves:
        if a == best_action:
            return a, p
    return random.choice(valid_moves)

# === MAIN GAME CLASS ===
class MazeApp:
    def __init__(self, root, maze, mouse_pos):
        self.root = root
        self.root.title("🐭 Mouse Maze RL")
        self.canvas = tk.Canvas(root, width=COLS * TILE_SIZE, height=ROWS * TILE_SIZE)
        self.canvas.pack()

        self.maze = [row[:] for row in maze]
        self.mouse_pos = mouse_pos
        self.game_over = False
        self.draw()

        self.run_btn = tk.Button(root, text="▶ Run", command=self.run_policy_thread)
        self.run_btn.pack(pady=5)

    def draw(self):
        self.canvas.delete("all")
        for i in range(ROWS):
            for j in range(COLS):
                x, y = j * TILE_SIZE, i * TILE_SIZE
                self.canvas.create_text(x + TILE_SIZE // 2, y + TILE_SIZE // 2,
                                        text=self.maze[i][j], font=("Arial", 32))

    def step(self, policy_fn):
        action, new_pos = policy_fn(self.maze, self.mouse_pos)
        if not action:
            return True

        i, j = self.mouse_pos
        ni, nj = new_pos
        tile = self.maze[ni][nj]

        self.maze[i][j] = FREE
        self.maze[ni][nj] = MOUSE
        self.mouse_pos = (ni, nj)
        self.draw()
        self.root.update()
        time.sleep(0.5)

        if tile == TOXIC:
            messagebox.showinfo("Game Over", "☠ Mouse ate toxic! Game Over!")
            return True
        elif tile == CHEESE:
            messagebox.showinfo("Victory!", "🧀 Mouse found the cheese! You win!")
            return True
        return False

    def run_policy_thread(self):
        self.run_btn.config(state="disabled")  # Disable button after first click
        Thread(target=self.run_game, args=(q_learning_policy,), daemon=True).start()

    def run_game(self, policy):
        self.game_over = False
        while not self.game_over:
            done = self.step(policy)
            if done:
                self.game_over = True
                break

# === MAIN ===
if __name__ == "__main__":
    print("Generating maze...")
    maze, mouse_pos = create_valid_maze()

    trained_maze, trained_mouse = q_learning_train_on_maze(maze, mouse_pos, episodes=5000)

    print("Launching game with trained policy on same maze.")
    root = tk.Tk()
    app = MazeApp(root, trained_maze, trained_mouse)
    root.mainloop()
