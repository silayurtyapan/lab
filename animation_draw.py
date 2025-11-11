import tkinter as tk
from tkinter import ttk
import random
import math


class Ball:
    def __init__(self, canvas, x, y, r, color, base_vx, base_vy, speed_factor=1.0, moving=True):
        self.canvas = canvas
        self.r = r
        self.x = x
        self.y = y
        self.color = color
        # base velocities keep direction/magnitude independent of speed factor
        self.base_vx = base_vx
        self.base_vy = base_vy
        self.speed_factor = speed_factor
        # current velocities (actual per-frame movement)
        if moving:
            self.vx = self.base_vx * self.speed_factor
            self.vy = self.base_vy * self.speed_factor
        else:
            # frozen
            self.vx = 0
            self.vy = 0

        x1 = self.x - self.r
        y1 = self.y - self.r
        x2 = self.x + self.r
        y2 = self.y + self.r
        self.id = canvas.create_oval(x1, y1, x2, y2, fill=self.color, outline="black")

    def set_speed_factor(self, new_factor, running):
        # update stored factor and velocity values
        self.speed_factor = new_factor
        if running:
            self.vx = self.base_vx * self.speed_factor
            self.vy = self.base_vy * self.speed_factor

    def freeze(self):
        # stop moving but keep base velocities for later resume
        self.vx = 0
        self.vy = 0

    def resume(self):
        self.vx = self.base_vx * self.speed_factor
        self.vy = self.base_vy * self.speed_factor

    def move(self, width, height):
        # update position
        self.x += self.vx
        self.y += self.vy

        bounced = False
        # left
        if self.x - self.r <= 0 and self.vx < 0:
            self.vx = -self.vx
            self.base_vx = -self.base_vx
            bounced = True
            self.x = self.r
        # right
        if self.x + self.r >= width and self.vx > 0:
            self.vx = -self.vx
            self.base_vx = -self.base_vx
            bounced = True
            self.x = width - self.r
        # top
        if self.y - self.r <= 0 and self.vy < 0:
            self.vy = -self.vy
            self.base_vy = -self.base_vy
            bounced = True
            self.y = self.r
        # bottom
        if self.y + self.r >= height and self.vy > 0:
            self.vy = -self.vy
            self.base_vy = -self.base_vy
            bounced = True
            self.y = height - self.r

        # move the canvas oval
        x1 = self.x - self.r
        y1 = self.y - self.r
        x2 = self.x + self.r
        y2 = self.y + self.r
        self.canvas.coords(self.id, x1, y1, x2, y2)


class AnimationApp:
    def __init__(self, root):
        self.root = root
        root.title("Animasyonlu Çizim Ekranı")

        self.speed_factor = 1.0
        self.running = False
        self.balls = []

        self.setup_ui()

        self.frame_time_ms = 20  # ~50 FPS

    def setup_ui(self):
        mainframe = ttk.Frame(self.root, padding=8)
        mainframe.grid(column=0, row=0, sticky=(tk.N, tk.W, tk.E, tk.S))

        # Controls area placed below the canvas to match requested layout
        ctrl_area = ttk.Frame(mainframe)
        ctrl_area.grid(column=0, row=1, columnspan=2, sticky=(tk.W, tk.E), pady=(8,0))

        # Left: size previews and color squares (stacked vertically)
        left_ctrl = ttk.Frame(ctrl_area)
        left_ctrl.grid(column=0, row=0, sticky=(tk.W, tk.N))

        # Size preview canvases (three circles)
        self.size_var = tk.StringVar(value="medium")
        preview_frame = ttk.Frame(left_ctrl)
        preview_frame.grid(column=0, row=0, sticky=(tk.W, tk.N))
        self.size_previews = {}
        sizes = [("small", 10), ("medium", 18), ("large", 28)]
        for i, (key, r) in enumerate(sizes):
            cv = tk.Canvas(preview_frame, width=80, height=60, bg="#f0f0f0", highlightthickness=0)
            cv.grid(column=i, row=0, padx=6, pady=2)
            cx = 40
            cy = 30
            cv.create_oval(cx - r, cy - r, cx + r, cy + r, fill="#808080", outline="#606060")
            cv.bind("<Button-1>", lambda e, k=key: self.on_select_size(k))
            self.size_previews[key] = cv

        # Color selection squares under previews
        color_frame = ttk.Frame(left_ctrl)
        color_frame.grid(column=0, row=1, sticky=(tk.W, tk.N), pady=(6,0))
        self.color_var = tk.StringVar(value="red")
        colors = [("red", "Kırmızı"), ("green", "Yeşil"), ("blue", "Mavi")]
        for i, (col, label) in enumerate(colors):
            b = tk.Button(color_frame, bg=col, width=4, height=2, command=lambda c=col: self.on_select_color(c))
            b.grid(column=i, row=0, padx=18)

        # Middle: add count and add-button
        middle_ctrl = ttk.Frame(ctrl_area)
        middle_ctrl.grid(column=1, row=0, sticky=(tk.W, tk.N), padx=(20,0))
        ttk.Label(middle_ctrl, text="Adet:").grid(column=0, row=0, sticky=tk.W)
        self.count_var = tk.IntVar(value=1)
        self.count_entry = ttk.Entry(middle_ctrl, width=6, textvariable=self.count_var)
        self.count_entry.grid(column=0, row=1, sticky=tk.W, pady=(2,0))
        add_btn = ttk.Button(middle_ctrl, text="Top Ekle", command=self.add_balls_from_ui)
        add_btn.grid(column=0, row=2, pady=(6,0))

        # Right: action buttons horizontally (Start, Stop, Reset, Speed up)
        action_ctrl = ttk.Frame(ctrl_area)
        action_ctrl.grid(column=2, row=0, sticky=(tk.E, tk.N), padx=(40,0))
        self.start_btn = ttk.Button(action_ctrl, text="START", command=self.start)
        self.start_btn.grid(column=0, row=0, padx=6)
        self.stop_btn = ttk.Button(action_ctrl, text="STOP", command=self.stop)
        self.stop_btn.grid(column=1, row=0, padx=6)
        self.reset_btn = ttk.Button(action_ctrl, text="RESET", command=self.reset)
        self.reset_btn.grid(column=2, row=0, padx=6)
        self.speed_btn = ttk.Button(action_ctrl, text="Speed Up", command=self.speed_up)
        self.speed_btn.grid(column=3, row=0, padx=6)

        # Canvas
        self.canvas_width = 800
        self.canvas_height = 500
        self.canvas = tk.Canvas(mainframe, width=self.canvas_width, height=self.canvas_height, bg="white")
        self.canvas.grid(column=1, row=0, padx=(10,0))

        # make UI expandable
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        # draw initial selection outlines
        self._update_size_preview_outline()

    def on_select_size(self, key):
        self.size_var.set(key)
        self._update_size_preview_outline()

    def _update_size_preview_outline(self):
        for k, cv in self.size_previews.items():
            # clear any existing border rectangle (we'll create a tag)
            cv.delete("sel_border")
            if k == self.size_var.get():
                # draw a rectangle border to indicate selection
                cv.create_rectangle(2, 2, 78, 58, outline="#333333", width=2, tag="sel_border")

    def on_select_color(self, color):
        self.color_var.set(color)

    def size_to_radius(self, size_key):
        if size_key == "small":
            return 10
        if size_key == "medium":
            return 18
        return 28

    def random_position(self, r):
        x = random.uniform(r, self.canvas_width - r)
        y = random.uniform(r, self.canvas_height - r)
        return x, y

    def random_base_velocity(self, min_speed=1.0, max_speed=3.0):
        angle = random.uniform(0, 2 * math.pi)
        mag = random.uniform(min_speed, max_speed)
        vx = math.cos(angle) * mag
        vy = math.sin(angle) * mag
        return vx, vy

    def add_ball(self, r, color, running):
        x, y = self.random_position(r)
        base_vx, base_vy = self.random_base_velocity()
        ball = Ball(self.canvas, x, y, r, color, base_vx, base_vy, speed_factor=self.speed_factor, moving=running)
        self.balls.append(ball)

    def add_balls_from_ui(self):
        try:
            count = int(self.count_var.get())
            if count < 1:
                count = 1
        except Exception:
            count = 1

        size_key = self.size_var.get()
        r = self.size_to_radius(size_key)
        color = self.color_var.get()

        for _ in range(count):
            self.add_ball(r, color, running=self.running)

        # If running, ensure animation loop running
        if self.running:
            # loop already running
            pass

    def start(self):
        if not self.running:
            self.running = True
            # resume velocities for all balls
            for b in self.balls:
                b.set_speed_factor(self.speed_factor, running=True)
                # if previously frozen, resume
                if b.vx == 0 and b.vy == 0:
                    b.resume()
            self.animate()

    def stop(self):
        if self.running:
            self.running = False
            # freeze all balls (keep base velocities for resume)
            for b in self.balls:
                b.freeze()

    def reset(self):
        # delete all balls from canvas and reset state
        for b in self.balls:
            try:
                self.canvas.delete(b.id)
            except Exception:
                pass
        self.balls.clear()
        self.speed_factor = 1.0

    def speed_up(self):
        # increase speed factor cumulatively
        self.speed_factor *= 1.25
        for b in self.balls:
            # update base velocities' magnitude but keep direction
            # We choose to just set factor and update current v if running.
            b.set_speed_factor(self.speed_factor, running=self.running)

    def animate(self):
        if not self.running:
            return

        # move each ball
        for b in self.balls:
            b.move(self.canvas_width, self.canvas_height)

        # schedule next frame
        self.root.after(self.frame_time_ms, self.animate)


def main():
    root = tk.Tk()
    app = AnimationApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
