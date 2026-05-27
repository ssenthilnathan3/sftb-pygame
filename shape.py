import pygame
import math
from ball import Ball


class Shape:
    def __init__(self, balls: list[Ball], screen):
        self.balls = balls
        self.screen = screen
        self.target_area = 0

        self.links = []

        for i in range(len(balls)):
            b1 = balls[i]
            b2 = balls[(i + 1) % len(balls)]

            dist = math.hypot(b2.x - b1.x, b2.y - b1.y)

            self.links.append((b1, b2, dist))

    def rebuild_links(self):
        self.links = []
        if len(self.balls) < 2:
            return

        cx = sum(b.x for b in self.balls) / len(self.balls)
        cy = sum(b.y for b in self.balls) / len(self.balls)

        self.balls.sort(key=lambda b: math.atan2(b.y - cy, b.x - cx))

        n = len(self.balls)
        for i in range(n):
            b1 = self.balls[i]
            b2 = self.balls[(i + 1) % n]
            dist = math.hypot(b2.x - b1.x, b2.y - b1.y)
            self.links.append((b1, b2, dist))

        self.target_area = self.calculate_area()


    def solve_constraints(self):
        n = len(self.balls)
        current_area = self.calculate_area()
        pressure = (self.target_area - current_area) / (self.target_area + 1)

        cx = sum(b.x for b in self.balls) / n
        cy = sum(b.y for b in self.balls) / n

        for _ in range(100):
            # Distance constraints
            for b1, b2, target_dist in self.links:
                dx = b2.x - b1.x
                dy = b2.y - b1.y
                dist = math.hypot(dx, dy)
                if dist == 0:
                    continue
                difference = (target_dist - dist) / dist
                correction_x = dx * difference * 0.5
                correction_y = dy * difference * 0.5
                b1.x -= correction_x
                b1.y -= correction_y
                b2.x += correction_x
                b2.y += correction_y

            for i in range(n):
                prev = i - 1
                curr = i
                next_i = (i + 1) % n

                dx1 = self.balls[curr].x - self.balls[prev].x
                dy1 = self.balls[curr].y - self.balls[prev].y
                dx2 = self.balls[next_i].x - self.balls[curr].x
                dy2 = self.balls[next_i].y - self.balls[curr].y

                nx = (-dy1 + -dy2) / 2
                ny = (dx1 + dx2) / 2

                length = math.hypot(nx, ny)
                if length == 0:
                    continue
                nx /= length
                ny /= length
                to_ball_x = self.balls[i].x - cx
                to_ball_y = self.balls[i].y - cy
                if (nx * to_ball_x + ny * to_ball_y) < 0:
                    nx = -nx
                    ny = -ny

                self.balls[i].x += nx * pressure * 2
                self.balls[i].y += ny * pressure * 2

    def draw_shape(self):
        for b1, b2, _ in self.links:

            pygame.draw.line(
                self.screen,
                (255, 255, 255),
                (int(b1.x), int(b1.y)),
                (int(b2.x), int(b2.y)),
                2,
            )

    def calculate_signed_area(self):
        total = 0
        for i in range(len(self.balls)):
            j = (i + 1) % len(self.balls)
            total += self.balls[i].x * self.balls[j].y - self.balls[j].x * self.balls[i].y
        return total * 0.5

    def calculate_area(self):
        return abs(self.calculate_signed_area())

    def normalize_balls(self, error):
        n = len(self.balls)
        pressure = error / (self.target_area + 1)
        cx = sum(b.x for b in self.balls) / n
        cy = sum(b.y for b in self.balls) / n

        for i in range(n):
            prev = i - 1
            curr = i
            next_i = (i + 1) % n

            dx1 = self.balls[curr].x - self.balls[prev].x
            dy1 = self.balls[curr].y - self.balls[prev].y
            dx2 = self.balls[next_i].x - self.balls[curr].x
            dy2 = self.balls[next_i].y - self.balls[curr].y

            perp1 = (-dy1, dx1)
            perp2 = (-dy2, dx2)

            nx = (perp1[0] + perp2[0]) / 2
            ny = (perp1[1] + perp2[1]) / 2

            length = math.hypot(nx, ny)
            if length == 0:
                continue
            nx /= length
            ny /= length

            to_ball_x = self.balls[i].x - cx
            to_ball_y = self.balls[i].y - cy
            if (nx * to_ball_x + ny * to_ball_y) < 0:
                nx = -nx
                ny = -ny

            push = pressure * 1.0
            self.balls[i].x += nx * push
            self.balls[i].y += ny * push
