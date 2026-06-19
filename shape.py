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
        if n == 0:
            return

        for _ in range(20):
            # Distance constraints (springs on the surface)
            for b1, b2, target_dist in self.links:
                dx = b2.x - b1.x
                dy = b2.y - b1.y
                dist = math.hypot(dx, dy)
                if dist == 0:
                    continue
                # distance_stiffness controls how much the surface can stretch/compress
                distance_stiffness = 0.5
                difference = (target_dist - dist) / dist * distance_stiffness
                correction_x = dx * difference * 0.5
                correction_y = dy * difference * 0.5
                b1.x -= correction_x
                b1.y -= correction_y
                b2.x += correction_x
                b2.y += correction_y

            # Pressure constraint (PBD area gradient)
            current_area = self.calculate_area()
            area_error = self.target_area - current_area
            if self.target_area > 0:
                sum_grad_sq = 0.0
                gradients = []
                for i in range(n):
                    prev = (i - 1) % n
                    next_i = (i + 1) % n
                    dx = self.balls[next_i].x - self.balls[prev].x
                    dy = self.balls[next_i].y - self.balls[prev].y
                    grad_x = dy * 0.5
                    grad_y = -dx * 0.5
                    grad_sq = grad_x * grad_x + grad_y * grad_y
                    sum_grad_sq += grad_sq
                    gradients.append((grad_x, grad_y))

                if sum_grad_sq > 0.0001:
                    # stiffness controls how strongly the shape tries to maintain its initial area/volume
                    stiffness = 0.2
                    for i in range(n):
                        grad_x, grad_y = gradients[i]
                        correction = area_error * stiffness / sum_grad_sq
                        self.balls[i].x += correction * grad_x
                        self.balls[i].y += correction * grad_y

    def get_smooth_points(self, points, iterations=3):
        if not points:
            return []
        
        for _ in range(iterations):
            new_points = []
            num_points = len(points)
            for i in range(num_points):
                p1 = points[i]
                p2 = points[(i + 1) % num_points]
                
                q = (0.75 * p1[0] + 0.25 * p2[0], 0.75 * p1[1] + 0.25 * p2[1])
                r = (0.25 * p1[0] + 0.75 * p2[0], 0.25 * p1[1] + 0.75 * p2[1])
                
                new_points.append(q)
                new_points.append(r)
            points = new_points
        return points

    def draw_shape(self):
        if len(self.balls) >= 3:
            points = [(b.x, b.y) for b in self.balls]
            smooth_points = self.get_smooth_points(points, 3)
            pygame.draw.polygon(self.screen, (100, 150, 255), smooth_points)
            pygame.draw.polygon(self.screen, (255, 255, 255), smooth_points, width=2)

    def calculate_signed_area(self):
        total = 0
        for i in range(len(self.balls)):
            j = (i + 1) % len(self.balls)
            total += self.balls[i].x * self.balls[j].y - self.balls[j].x * self.balls[i].y
        return total * 0.5

    def calculate_area(self):
        return abs(self.calculate_signed_area())


