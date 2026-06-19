import pygame
import math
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

def create_shape(cx, cy, radius, n_balls):
    balls.clear()
    for i in range(n_balls):
        angle = 2 * math.pi * i / n_balls
        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        balls.append(Ball(x, y))
    shape.rebuild_links()

startAnimating = False
dragging_ball = None
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                pos = event.pos
                min_dist = float('inf')
                closest = None
                for b in balls:
                    dist = math.hypot(b.x - pos[0], b.y - pos[1])
                    if dist < min_dist:
                        min_dist = dist
                        closest = b
                if closest and min_dist < 150:
                    dragging_ball = closest
            elif event.button == 3:
                pos = event.pos
                balls.append(Ball(pos[0], pos[1]))
                shape.rebuild_links()
                
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                dragging_ball = None
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                startAnimating = True
            if event.key == pygame.K_c:
                create_shape(WIDTH // 2, HEIGHT // 2, 100, 12)

    if startAnimating and balls:
        if dragging_ball:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if mouse_x <= 0 or mouse_x >= WIDTH - 1 or mouse_y <= 0 or mouse_y >= HEIGHT - 1:
                dragging_ball = None

        for b in balls:
            if b == dragging_ball:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                b.px = b.x
                b.py = b.y
                b.x = mouse_x
                b.y = mouse_y
                continue

            vx = b.x - b.px
            vy = b.y - b.py
            
            b.px = b.x
            b.py = b.y
            
            b.x += vx
            b.y += vy + GRAVITY

        shape.solve_constraints()

        margin = 30
        for b in balls:
            if b.y > HEIGHT - margin:
                vy = b.y - b.py
                b.y = HEIGHT - margin
                b.py = b.y + vy * 0.1
            elif b.y < margin:
                vy = b.y - b.py
                b.y = margin
                b.py = b.y + vy * 0.1

            if b.x < margin:
                vx = b.x - b.px
                b.x = margin
                b.px = b.x + vx * 0.1
            elif b.x > WIDTH - margin:
                vx = b.x - b.px
                b.x = WIDTH - margin
                b.px = b.x + vx * 0.1

    screen.fill((0, 0, 0))
    draw(screen)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
