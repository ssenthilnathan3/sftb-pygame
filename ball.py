class Ball:
    def __init__(self, x, y, vx, vy, ax):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.ax = ax

    def apply_velocity(self, gravity):
        self.vy += gravity
        self.vx += self.ax
        self.x += self.vx
        self.y += self.vy

    def clamp_to_bounds(self, window_height, window_width):
        if self.y + 30 >= window_height:
            self.y = window_height - 30
            self.vy *= -0.85

        if self.y - 30 <= 0:
            self.y = 30
            self.vy *= -0.85

        if self.x + 30 >= window_width:
            self.x = window_width - 30
            self.vx *= -0.85

        if self.x - 30 <= 0:
            self.x = 30
            self.vx *= -0.85
