
import pygame
import math

pygame.init()

WIDTH, HEIGHT = 1100, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RoboTrack - Robot Navigation Simulator")

clock = pygame.time.Clock()

# Colors
BG = (10, 16, 28)
PANEL = (22, 33, 50)
GRID = (35, 49, 68)
WHITE = (240, 245, 255)
GRAY = (148, 163, 184)
CYAN = (34, 211, 238)
GREEN = (34, 197, 94)
RED = (239, 68, 68)

font = pygame.font.SysFont("Arial", 18)
bold = pygame.font.SysFont("Arial", 22, bold=True)
title_font = pygame.font.SysFont("Arial", 30, bold=True)

arena = pygame.Rect(20, 100, 760, 530)

obstacles = [
    pygame.Rect(180, 180, 150, 55),
    pygame.Rect(450, 150, 65, 180),
    pygame.Rect(200, 400, 190, 60),
    pygame.Rect(550, 430, 130, 65)
]

start = pygame.Vector2(70, 580)
robot = start.copy()
target = pygame.Vector2(730, 150)

radius = 16
speed = 220
distance = 0
collisions = 0
path = [robot.copy()]
paused = False
completed = False
blocked = False
status = "READY"
direction = pygame.Vector2(1, 0)

def text(value, x, y, color=WHITE, f=font):
    screen.blit(f.render(str(value), True, color), (x, y))

def collision(position):
    if not arena.inflate(-radius * 2, -radius * 2).collidepoint(position):
        return True

    for obstacle in obstacles:
        nearest_x = max(obstacle.left, min(position.x, obstacle.right))
        nearest_y = max(obstacle.top, min(position.y, obstacle.bottom))

        if math.hypot(position.x - nearest_x,
                      position.y - nearest_y) <= radius:
            return True

    return False

running = True

while running:
    dt = min(clock.tick(60) / 1000, 0.05)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_SPACE:
                paused = not paused

            if event.key == pygame.K_r:
                robot = start.copy()
                path = [robot.copy()]
                distance = 0
                collisions = 0
                completed = False
                paused = False
                blocked = False
                status = "READY"
                direction = pygame.Vector2(1, 0)

    keys = pygame.key.get_pressed()
    movement = pygame.Vector2(0, 0)
    current_speed = 0

    if not paused and not completed:
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            movement.x -= 1

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            movement.x += 1

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            movement.y -= 1

        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            movement.y += 1

        if movement.length() > 0:
            movement = movement.normalize()
            direction = movement.copy()
            new_position = robot + movement * speed * dt

            if collision(new_position):
                if not blocked:
                    collisions += 1

                blocked = True
                status = "COLLISION WARNING"

            else:
                blocked = False
                distance += robot.distance_to(new_position)
                robot = new_position
                current_speed = speed
                status = "NAVIGATING"

                if robot.distance_to(path[-1]) >= 3:
                    path.append(robot.copy())

        else:
            blocked = False
            status = "IDLE"

        if robot.distance_to(target) < 30:
            completed = True
            status = "MISSION COMPLETE"

    # Background
    screen.fill(BG)

    text("RoboTrack", 25, 15, CYAN, title_font)
    text("ROBOT MOVEMENT & NAVIGATION SIMULATOR", 25, 55, GRAY)
    text("SYSTEM ONLINE", 900, 35, GREEN, bold)

    # Simulation arena
    pygame.draw.rect(screen, PANEL, arena)

    for x in range(arena.left, arena.right, 30):
        pygame.draw.line(screen, GRID,
                         (x, arena.top),
                         (x, arena.bottom))

    for y in range(arena.top, arena.bottom, 30):
        pygame.draw.line(screen, GRID,
                         (arena.left, y),
                         (arena.right, y))

    pygame.draw.rect(screen, GRAY, arena, 2)

    # Obstacles
    for i, obstacle in enumerate(obstacles):
        pygame.draw.rect(screen, (100, 35, 45),
                         obstacle, border_radius=6)
        pygame.draw.rect(screen, RED,
                         obstacle, 2, border_radius=6)

        text("OBS " + str(i + 1),
             obstacle.x + 8,
             obstacle.y + 8)

    # Movement path
    if len(path) > 1:
        pygame.draw.lines(screen, CYAN, False, path, 3)

    pygame.draw.line(screen, CYAN, path[-1], robot, 3)

    # Start position
    pygame.draw.circle(screen, GRAY, start, 8)
    text("START", 40, 600, GRAY)

    # Target destination
    pygame.draw.circle(screen, GREEN, target, 23, 2)
    pygame.draw.circle(screen, GREEN, target, 12, 2)
    pygame.draw.circle(screen, GREEN, target, 5)
    text("TARGET", 690, 115, GREEN)

    # Robot
    robot_color = RED if blocked else CYAN

    pygame.draw.circle(screen, robot_color, robot, radius)
    pygame.draw.circle(screen, WHITE, robot, radius, 2)

    pygame.draw.line(
        screen, WHITE, robot,
        robot + direction * 13, 4
    )

    # Telemetry dashboard
    pygame.draw.rect(
        screen, PANEL,
        (800, 100, 280, 530),
        border_radius=12
    )

    text("LIVE TELEMETRY", 820, 120, CYAN, bold)

    telemetry = [
        ("X POSITION", f"{robot.x - arena.x:.1f} px"),
        ("Y POSITION", f"{robot.y - arena.y:.1f} px"),
        ("SPEED", f"{current_speed} px/s"),
        ("DISTANCE TRAVELLED", f"{distance:.1f} px"),
        ("COLLISIONS", str(collisions)),
        ("TARGET DISTANCE", f"{robot.distance_to(target):.1f} px")
    ]

    for i, (label, value) in enumerate(telemetry):
        y = 165 + i * 65
        text(label, 820, y, GRAY)
        text(value, 820, y + 23, WHITE, bold)

    display_status = "PAUSED" if paused else status

    status_color = RED if blocked else GREEN

    text("ROBOT STATUS", 820, 560, GRAY)
    text(display_status, 820, 585, status_color)

    # Controls
    text("WASD / Arrow Keys: Move", 25, 650, WHITE)
    text("SPACE: Pause", 320, 650, WHITE)
    text("R: Reset", 520, 650, WHITE)
    text("ESC: Exit", 690, 650, WHITE)

    pygame.display.flip()

pygame.quit()