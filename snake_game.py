import random
import tkinter as tk
from tkinter import messagebox


CELL_SIZE = 24
GRID_WIDTH = 24
GRID_HEIGHT = 20
START_DELAY_MS = 130
MIN_DELAY_MS = 55

BG_COLOR = "#101820"
GRID_COLOR = "#1d2a35"
SNAKE_COLOR = "#39d98a"
SNAKE_HEAD_COLOR = "#13b86f"
FOOD_COLOR = "#ff5a5f"
TEXT_COLOR = "#f2f5f7"


class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("贪吃蛇")
        self.root.resizable(False, False)

        self.score_var = tk.StringVar()
        self.status_var = tk.StringVar()

        top_bar = tk.Frame(root, bg=BG_COLOR)
        top_bar.pack(fill=tk.X)

        tk.Label(
            top_bar,
            textvariable=self.score_var,
            font=("Microsoft YaHei UI", 12, "bold"),
            fg=TEXT_COLOR,
            bg=BG_COLOR,
            padx=12,
            pady=8,
        ).pack(side=tk.LEFT)

        tk.Label(
            top_bar,
            textvariable=self.status_var,
            font=("Microsoft YaHei UI", 10),
            fg=TEXT_COLOR,
            bg=BG_COLOR,
            padx=12,
            pady=8,
        ).pack(side=tk.RIGHT)

        width = CELL_SIZE * GRID_WIDTH
        height = CELL_SIZE * GRID_HEIGHT
        self.canvas = tk.Canvas(
            root,
            width=width,
            height=height,
            bg=BG_COLOR,
            highlightthickness=0,
        )
        self.canvas.pack()

        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.focus_set()

        self.after_id = None
        self.reset()

    def reset(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        self.snake = [
            (start_x, start_y),
            (start_x - 1, start_y),
            (start_x - 2, start_y),
        ]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.score = 0
        self.delay_ms = START_DELAY_MS
        self.running = True
        self.paused = False
        self.food = self.new_food()
        self.update_labels()
        self.draw()
        self.schedule_tick()

    def update_labels(self):
        self.score_var.set(f"分数：{self.score}")
        if self.paused:
            self.status_var.set("空格继续 | R 重开")
        elif self.running:
            self.status_var.set("方向键/WASD 移动 | 空格暂停")
        else:
            self.status_var.set("R 重开")

    def schedule_tick(self):
        self.after_id = self.root.after(self.delay_ms, self.tick)

    def tick(self):
        self.after_id = None
        if not self.running or self.paused:
            return

        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        if self.is_collision(new_head):
            self.game_over()
            return

        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 10
            self.delay_ms = max(MIN_DELAY_MS, self.delay_ms - 3)
            self.food = self.new_food()
        else:
            self.snake.pop()

        self.update_labels()
        self.draw()
        self.schedule_tick()

    def is_collision(self, position):
        x, y = position
        if x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT:
            return True
        return position in self.snake

    def new_food(self):
        empty_cells = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in self.snake
        ]
        return random.choice(empty_cells)

    def draw(self):
        self.canvas.delete("all")
        self.draw_grid()
        self.draw_cell(self.food, FOOD_COLOR, inset=4)

        for index, segment in enumerate(reversed(self.snake)):
            color = SNAKE_HEAD_COLOR if segment == self.snake[0] else SNAKE_COLOR
            inset = 3 if segment == self.snake[0] else 4
            self.draw_cell(segment, color, inset=inset)

        if not self.running:
            self.draw_center_text("游戏结束", "按 R 重新开始")
        elif self.paused:
            self.draw_center_text("已暂停", "按空格继续")

    def draw_grid(self):
        width = CELL_SIZE * GRID_WIDTH
        height = CELL_SIZE * GRID_HEIGHT
        for x in range(0, width, CELL_SIZE):
            self.canvas.create_line(x, 0, x, height, fill=GRID_COLOR)
        for y in range(0, height, CELL_SIZE):
            self.canvas.create_line(0, y, width, y, fill=GRID_COLOR)

    def draw_cell(self, cell, color, inset):
        x, y = cell
        left = x * CELL_SIZE + inset
        top = y * CELL_SIZE + inset
        right = (x + 1) * CELL_SIZE - inset
        bottom = (y + 1) * CELL_SIZE - inset
        self.canvas.create_rectangle(
            left,
            top,
            right,
            bottom,
            fill=color,
            outline="",
        )

    def draw_center_text(self, title, subtitle):
        width = CELL_SIZE * GRID_WIDTH
        height = CELL_SIZE * GRID_HEIGHT
        self.canvas.create_rectangle(
            width // 2 - 120,
            height // 2 - 55,
            width // 2 + 120,
            height // 2 + 55,
            fill="#172531",
            outline="#2c4354",
        )
        self.canvas.create_text(
            width // 2,
            height // 2 - 12,
            text=title,
            fill=TEXT_COLOR,
            font=("Microsoft YaHei UI", 22, "bold"),
        )
        self.canvas.create_text(
            width // 2,
            height // 2 + 24,
            text=subtitle,
            fill=TEXT_COLOR,
            font=("Microsoft YaHei UI", 11),
        )

    def on_key_press(self, event):
        key = event.keysym.lower()
        directions = {
            "up": (0, -1),
            "w": (0, -1),
            "down": (0, 1),
            "s": (0, 1),
            "left": (-1, 0),
            "a": (-1, 0),
            "right": (1, 0),
            "d": (1, 0),
        }

        if key in directions and self.running and not self.paused:
            self.change_direction(directions[key])
        elif key == "space" and self.running:
            self.toggle_pause()
        elif key == "r":
            self.reset()

    def change_direction(self, new_direction):
        dx, dy = self.direction
        ndx, ndy = new_direction
        if (dx + ndx, dy + ndy) != (0, 0):
            self.next_direction = new_direction

    def toggle_pause(self):
        self.paused = not self.paused
        self.update_labels()
        self.draw()
        if not self.paused:
            self.schedule_tick()

    def game_over(self):
        self.running = False
        self.update_labels()
        self.draw()
        messagebox.showinfo("游戏结束", f"你的分数是：{self.score}")


def main():
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
