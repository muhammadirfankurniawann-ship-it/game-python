import pygame
import sys
import random

pygame.init()
pygame.mixer.init()

# =========================
# WINDOW
# =========================
screen_width = 800
screen_height = 600
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Shooter Game Complete")
clock = pygame.time.Clock()

# =========================
# LOAD BACKGROUND
# =========================
background = pygame.image.load("luar angkasa.jpeg").convert()
background = pygame.transform.scale(background, (screen_width, screen_height))

# =========================
# LOAD IMAGES
# =========================
player_img = pygame.image.load("foto_pesawat-removebg-preview.png").convert_alpha()
enemy_img = pygame.image.load("pesawat_enemy-removebg-preview.png").convert_alpha()

player_img = pygame.transform.scale(player_img, (80, 90))
enemy_img = pygame.transform.scale(enemy_img, (70, 70))

# =========================
# LOAD SOUND
# =========================
explosion_sound = pygame.mixer.Sound("explosion-fx-343683.mp3")
gameover_sound = pygame.mixer.Sound("game-over-deep-male-voice-clip-352695.mp3")

# =========================
# PLAYER
# =========================
player_rect = player_img.get_rect(center=(screen_width // 2, screen_height - 100))
player_speed = 5
player_lives = 3

bullets = []
bullet_speed = 8

# =========================
# ENEMY
# =========================
enemies = []
enemy_speed = 2
enemy_timer = 0
enemy_spawn_time = 1500

enemy_bullets = []
enemy_bullet_speed = 5

# =========================
# SCORE
# =========================
score = 0

# =========================
# EXPLOSION PARTICLES
# =========================
explosions = []

def create_explosion(x, y):
    for _ in range(25):
        explosions.append({
            "x": x,
            "y": y,
            "radius": random.randint(4, 8),
            "color": random.choice([(255,150,0), (255,80,0), (255,30,0)]),
            "vel_x": random.uniform(-3, 3),
            "vel_y": random.uniform(-3, 3),
            "shrink": random.uniform(0.08, 0.18)
        })

# =========================
# FUNCTIONS
# =========================
def check_collision(r1, r2):
    return pygame.Rect(r1).colliderect(pygame.Rect(r2))

def spawn_enemy():
    x = random.randint(50, screen_width - 50)
    y = -50
    rect = enemy_img.get_rect(center=(x, y))
    enemies.append(rect)

def shoot_enemy(enemy_rect):
    enemy_bullets.append([enemy_rect.centerx, enemy_rect.bottom])

def show_game_over():
    gameover_sound.play()

    font = pygame.font.Font(None, 100)
    text = font.render("GAME OVER", True, (255, 0, 0))
    screen.blit(text,
        (screen_width//2 - text.get_width()//2,
         screen_height//2 - text.get_height()//2))

    font2 = pygame.font.Font(None, 60)
    text2 = font2.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(text2,
        (screen_width//2 - text2.get_width()//2,
         screen_height//2 + 60))

    pygame.display.flip()
    pygame.time.delay(3000)
    pygame.quit()
    sys.exit()

# =========================
# GAME LOOP
# =========================
while True:
    # EVENTS
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                bullets.append([player_rect.centerx, player_rect.top])

    # PLAYER MOVEMENT
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and player_rect.left > 0:
        player_rect.x -= player_speed
    if keys[pygame.K_RIGHT] and player_rect.right < screen_width:
        player_rect.x += player_speed

    # BULLET MOVE
    for b in bullets:
        b[1] -= bullet_speed
    bullets = [b for b in bullets if b[1] > -20]

    # SPAWN ENEMY
    current_time = pygame.time.get_ticks()
    if current_time - enemy_timer > enemy_spawn_time:
        spawn_enemy()
        enemy_timer = current_time

    # ENEMY MOVE & SHOOT
    for e in enemies:
        e.y += enemy_speed
        if random.random() < 0.02:
            shoot_enemy(e)

    # ENEMY BULLET MOVE
    for eb in enemy_bullets:
        eb[1] += enemy_bullet_speed
    enemy_bullets = [eb for eb in enemy_bullets if eb[1] < screen_height + 20]

    # COLLISION: BULLET → ENEMY
    for b in bullets[:]:
        for e in enemies[:]:
            if check_collision((b[0], b[1], 5, 15), e):

                create_explosion(e.centerx, e.centery)
                explosion_sound.play()

                bullets.remove(b)
                enemies.remove(e)
                score += 1
                break

    # COLLISION: ENEMY BULLET → PLAYER
    for eb in enemy_bullets[:]:
        if check_collision((eb[0], eb[1], 5, 15), player_rect):
            enemy_bullets.remove(eb)
            player_lives -= 1
            if player_lives <= 0:
                show_game_over()

    # REMOVE ENEMIES
    enemies = [e for e in enemies if e.y < screen_height]

    # UPDATE EXPLOSION PARTICLES
    for p in explosions[:]:
        p["x"] += p["vel_x"]
        p["y"] += p["vel_y"]
        p["radius"] -= p["shrink"]
        if p["radius"] <= 0:
            explosions.remove(p)

    # DRAW
    screen.blit(background, (0, 0))   # 🔥 background luar angkasa

    screen.blit(player_img, player_rect)

    for b in bullets:
        pygame.draw.rect(screen, (255, 255, 255), (b[0], b[1], 5, 15))

    for e in enemies:
        screen.blit(enemy_img, e)

    for eb in enemy_bullets:
        pygame.draw.rect(screen, (255, 180, 0), (eb[0], eb[1], 5, 15))

    for p in explosions:
        pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), int(p["radius"]))

    font = pygame.font.Font(None, 36)
    screen.blit(font.render(f"Lives: {player_lives}", True, (255, 255, 255)), (10, 10))
    screen.blit(font.render(f"Score: {score}", True, (0, 255, 0)), (10, 45))

    pygame.display.flip()
    clock.tick(60)
