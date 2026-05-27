import pygame
import math
import random
from ball import Ball
from shape import Shape

WIDTH = 600
HEIGHT = 400
GRAVITY = 0.05

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

balls = []
shape = Shape(balls, screen)

def draw(screen):
    shape.draw_shape()
    for ball in balls:
        pygame.draw.circle(screen, (255, 255, 255), (ball.x, ball.y), 10, width=5)

def create_shape(cx, cy, radius, n_balls):
    balls.clear()
    for i in range(n_balls):
        angle = 2 * math.pi * i / n_balls
        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        balls.append(Ball(x, y, 0, 0, 0))
    shape.rebuild_links()

startAnimating = False
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                pos = event.pos
                balls.append(Ball(pos[0], pos[1], 0, 0, random.uniform(-1, 1)))
                shape.rebuild_links()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                startAnimating = True
            if event.key == pygame.K_c:
                create_shape(WIDTH // 2, HEIGHT // 2, 100, 12)

    if startAnimating and hasattr(shape, "target_area"):
        for ball in balls:
            ball.apply_velocity(GRAVITY)

        shape.solve_constraints()

        for ball in balls:
            ball.clamp_to_bounds(HEIGHT, WIDTH)

        error = shape.target_area - shape.calculate_area()
        print(f"target: {shape.target_area:.1f}  current: {shape.calculate_area():.1f}  error: {error:.1f}")
        shape.normalize_balls(error)

    screen.fill((0, 0, 0))
    draw(screen)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
