import pygame
import random
import math
import json

# Initialize Pygame
pygame.init()
pygame.font.init()

# Screen dimensions
screen_width = 800
screen_height = 600

# Create the screen
screen = pygame.display.set_mode((screen_width, screen_height))

# Title and Icon
pygame.display.set_caption("Racing Game")

# Player
def player(x, y):
    color = skins[current_skin]["color"]
    player_img = pygame.Surface((40, 25), pygame.SRCALPHA)
    pygame.draw.rect(player_img, color, (0, 5, 40, 15))  # Car body
    pygame.draw.circle(player_img, (0, 0, 0), (10, 5), 3)  # Front left wheel
    pygame.draw.circle(player_img, (0, 0, 0), (10, 20), 3)  # Rear left wheel
    pygame.draw.circle(player_img, (0, 0, 0), (30, 5), 3)  # Front right wheel
    pygame.draw.circle(player_img, (0, 0, 0), (30, 20), 3)  # Rear right wheel
    pygame.draw.rect(player_img, (255, 255, 0), (35, 8, 5, 9))  # Headlights
    player_img = pygame.transform.rotate(player_img, -90)  # Rotate to face up
    screen.blit(player_img, (x, y))

player_x = 350
player_y = 480
player_x_change = 0
player_speed = 0.2

scroll_y = 0

# Power effect management
power_effect_duration = 5000  # 5 seconds
power_effect_start = 0
selected_power = None
speed_multiplier = 1.0

# Obstacles
obstacle_width = 50
obstacle_height = 50
obstacle_speed = 0.2
obstacles = []

for i in range(5):
    obstacle_x = random.randint(100, 650)
    obstacle_y = random.randint(-600, 0)
    obstacles.append([obstacle_x, obstacle_y])

def draw_obstacles(obstacle_list):
    for obstacle_pos in obstacle_list:
        pygame.draw.rect(screen, (139, 0, 0), (obstacle_pos[0], obstacle_pos[1], obstacle_width, obstacle_height))

# Power-ups
power_width = 30
power_height = 30
power_speed = 0.15
power_ups = []

for i in range(3):
    power_x = random.randint(100, 650)
    power_y = random.randint(-600, 0)
    power_ups.append([power_x, power_y])

def draw_power_ups(power_list):
    for power_pos in power_list:
        pygame.draw.rect(screen, (0, 0, 139), (power_pos[0], power_pos[1], power_width, power_height))

def is_collision(player_x, player_y, obstacle_x, obstacle_y):
    player_rect = pygame.Rect(player_x + 3, player_y + 8, 19, 24)
    obstacle_rect = pygame.Rect(obstacle_x + 5, obstacle_y + 5, 40, 40)
    return player_rect.colliderect(obstacle_rect)

def is_power_up_collision(player_x, player_y, power_x, power_y):
    player_rect = pygame.Rect(player_x + 3, player_y + 8, 19, 24)
    power_rect = pygame.Rect(power_x + 5, power_y + 5, 20, 20)
    return player_rect.colliderect(power_rect)

def is_enemy_collision(player_x, player_y, enemy_x, enemy_y):
    player_rect = pygame.Rect(player_x + 3, player_y + 8, 19, 24)
    enemy_rect = pygame.Rect(enemy_x + 3, enemy_y + 8, 19, 24)
    return player_rect.colliderect(enemy_rect)

# Score
score_value = 0
pygame.font.init()
font = pygame.font.Font(None, 36)
text_x = 10
text_y = 10

def show_score(x, y):
    score = font.render("Score: " + str(score_value) + " Lap: " + str(lap) + " Money: " + str(money), True, (255, 255, 255))
    screen.blit(score, (x, y))

# Game over text
over_font = pygame.font.Font(None, 75)

def game_over_text():
    over_text = over_font.render("GAME OVER", True, (255, 255, 255))
    screen.blit(over_text, (200, 250))

def reset_game():
    global score_value, lap, player_x, player_y, player_x_change, scroll_y, selected_power, power_effect_start, obstacles, power_ups, enemies
    score_value = 0
    lap = 1
    player_x = 350
    player_y = 480
    player_x_change = 0
    scroll_y = 0
    selected_power = None
    power_effect_start = 0
    obstacles = []
    for i in range(5):
        obstacle_x = random.randint(100, 650)
        obstacle_y = random.randint(-600, 0)
        obstacles.append([obstacle_x, obstacle_y])
    power_ups = []
    for i in range(3):
        power_x = random.randint(100, 650)
        power_y = random.randint(-600, 0)
        power_ups.append([power_x, power_y])
    enemies = []
    for i in range(2):
        enemy_x = random.randint(100, 650)
        enemy_y = random.randint(-300, -100)
        enemies.append([enemy_x, enemy_y])

# --- Map Definitions ---
maps = {
    "rainbow": {
        "name": "Rainbow Road",
        "draw": "draw_rainbow_road"
    },
    "classic": {
        "name": "Classic Track",
        "draw": "draw_classic_track"
    },
    "desert": {
        "name": "Desert Dash",
        "draw": "draw_desert_track"
    },
    "city": {
        "name": "City Circuit",
        "draw": "draw_city_track"
    },
    "forest": {
        "name": "Forest Frenzy",
        "draw": "draw_forest_track"
    }
}
current_map = "rainbow"

def draw_classic_track():
    screen.fill((0, 128, 0))  # Green for grass
    pygame.draw.rect(screen, (40, 40, 40), (100, 0, 600, screen_height)) # Dark gray road
    pygame.draw.line(screen, (255, 255, 255), (100, 0), (100, screen_height), 5)
    pygame.draw.line(screen, (255, 255, 255), (700, 0), (700, screen_height), 5)
    for y in range(0, screen_height, 40):
        pygame.draw.line(screen, (255, 255, 0), (400, y), (400, y + 20), 5)

# --- Rainbow Road and Stars ---
rainbow_colors = [(255, 0, 0), (255, 255, 0), (0, 255, 0), (0, 0, 255)]
road_width = 600
strip_width = road_width // len(rainbow_colors)

stars = []
for _ in range(200):
    x = random.randint(0, screen_width)
    y = random.randint(0, screen_height)
    stars.append([x, y])

def draw_rainbow_road():
    for i in range(len(rainbow_colors)):
        color = rainbow_colors[i]
        x_pos = 100 + i * strip_width
        pygame.draw.rect(screen, color, (x_pos, 0, strip_width, screen_height))

def draw_stars():
    for star in stars:
        star[1] += 1 # Move stars down
        if star[1] > screen_height:
            star[1] = 0
            star[0] = random.randint(0, screen_width)
        pygame.draw.circle(screen, (255, 255, 255), (star[0], star[1]), 1)

def draw_desert_track():
    screen.fill((255, 255, 0))  # Yellow sand
    pygame.draw.rect(screen, (139, 69, 19), (100, 0, 600, screen_height))  # Brown road
    pygame.draw.line(screen, (255, 255, 255), (100, 0), (100, screen_height), 5)
    pygame.draw.line(screen, (255, 255, 255), (700, 0), (700, screen_height), 5)
    for y in range(0, screen_height, 40):
        pygame.draw.line(screen, (255, 255, 0), (400, y), (400, y + 20), 5)
    # Draw some cacti
    pygame.draw.rect(screen, (0, 128, 0), (200, 200, 20, 100))
    pygame.draw.rect(screen, (0, 128, 0), (600, 300, 20, 80))

def draw_city_track():
    screen.fill((100, 100, 100))  # Gray city
    pygame.draw.rect(screen, (40, 40, 40), (100, 0, 600, screen_height))  # Dark road
    pygame.draw.line(screen, (255, 255, 255), (100, 0), (100, screen_height), 5)
    pygame.draw.line(screen, (255, 255, 255), (700, 0), (700, screen_height), 5)
    for y in range(0, screen_height, 40):
        pygame.draw.line(screen, (255, 255, 0), (400, y), (400, y + 20), 5)
    # Draw buildings
    pygame.draw.rect(screen, (50, 50, 50), (150, 100, 50, 200))
    pygame.draw.rect(screen, (50, 50, 50), (250, 150, 50, 150))
    pygame.draw.rect(screen, (50, 50, 50), (550, 200, 50, 100))
    pygame.draw.rect(screen, (50, 50, 50), (650, 100, 50, 250))

def draw_forest_track():
    screen.fill((0, 100, 0))  # Dark green forest
    pygame.draw.rect(screen, (34, 139, 34), (100, 0, 600, screen_height))  # Forest green road
    pygame.draw.line(screen, (255, 255, 255), (100, 0), (100, screen_height), 5)
    pygame.draw.line(screen, (255, 255, 255), (700, 0), (700, screen_height), 5)
    for y in range(0, screen_height, 40):
        pygame.draw.line(screen, (255, 255, 0), (400, y), (400, y + 20), 5)
    # Draw trees
    pygame.draw.rect(screen, (0, 128, 0), (180, 150, 20, 100))
    pygame.draw.rect(screen, (0, 128, 0), (220, 200, 20, 80))
    pygame.draw.rect(screen, (0, 128, 0), (580, 100, 20, 120))
    pygame.draw.rect(screen, (0, 128, 0), (620, 180, 20, 90))

# --- Main Menu ---
def draw_main_menu():
    screen.fill((0, 0, 0))
    title_font = pygame.font.Font(None, 100)
    button_font = pygame.font.Font(None, 50)
    
    title_text = title_font.render("Racing Game", True, (255, 255, 255))
    screen.blit(title_text, (screen_width/2 - title_text.get_width()/2, 150))

    start_button_rect = pygame.Rect(screen_width/2 - 100, 300, 200, 50)
    pygame.draw.rect(screen, (0, 200, 0), start_button_rect)
    start_text = button_font.render("Start", True, (255, 255, 255))
    screen.blit(start_text, (start_button_rect.centerx - start_text.get_width()/2, start_button_rect.centery - start_text.get_height()/2))

    maps_button_rect = pygame.Rect(screen_width/2 - 100, 400, 200, 50)
    pygame.draw.rect(screen, (0, 100, 200), maps_button_rect)
    maps_text = button_font.render("Maps", True, (255, 255, 255))
    screen.blit(maps_text, (maps_button_rect.centerx - maps_text.get_width()/2, maps_button_rect.centery - maps_button_rect.height/2))
    
    skins_button_rect = pygame.Rect(screen_width/2 - 100, 500, 200, 50)
    pygame.draw.rect(screen, (200, 100, 200), skins_button_rect)
    skins_text = button_font.render("Skins", True, (255, 255, 255))
    screen.blit(skins_text, (skins_button_rect.centerx - skins_text.get_width()/2, skins_button_rect.centery - skins_button_rect.height/2))
    
    accounts_button_rect = pygame.Rect(screen_width/2 - 100, 600, 200, 50)
    pygame.draw.rect(screen, (100, 200, 200), accounts_button_rect)
    accounts_text = button_font.render("Accounts", True, (255, 255, 255))
    screen.blit(accounts_text, (accounts_button_rect.centerx - accounts_text.get_width()/2, accounts_button_rect.centery - accounts_button_rect.height/2))
    
    return start_button_rect, maps_button_rect, skins_button_rect, accounts_button_rect

# --- Map Selection Menu ---
def draw_map_selection_menu():
    screen.fill((0, 0, 0))
    title_font = pygame.font.Font(None, 80)
    map_font = pygame.font.Font(None, 50)

    title_text = title_font.render("Select a Map", True, (255, 255, 255))
    screen.blit(title_text, (screen_width/2 - title_text.get_width()/2, 50))

    map_buttons = {}
    y_pos = 150
    for map_id, map_data in maps.items():
        button_rect = pygame.Rect(screen_width/2 - 150, y_pos, 300, 50)
        map_buttons[map_id] = button_rect
        
        color = (0, 200, 0) if current_map == map_id else (100, 100, 100)
        pygame.draw.rect(screen, color, button_rect)
        
        map_text = map_font.render(map_data["name"], True, (255, 255, 255))
        screen.blit(map_text, (button_rect.centerx - map_text.get_width()/2, button_rect.centery - button_rect.height/2))
        y_pos += 70

    back_button_rect = pygame.Rect(screen_width/2 - 100, y_pos + 20, 200, 50)
    pygame.draw.rect(screen, (200, 0, 0), back_button_rect)
    back_text = map_font.render("Back", True, (255, 255, 255))
    screen.blit(back_text, (back_button_rect.centerx - back_text.get_width()/2, back_button_rect.centery - back_button_rect.height/2))
    
    return map_buttons, back_button_rect

# --- Power Selection Menu ---
def draw_power_selection_menu():
    # Semi-transparent overlay
    overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))  # Semi-transparent black
    screen.blit(overlay, (0, 0))
    
    title_font = pygame.font.Font(None, 60)
    button_font = pygame.font.Font(None, 40)
    
    title_text = title_font.render("Choose a Power-Up", True, (255, 255, 255))
    screen.blit(title_text, (screen_width/2 - title_text.get_width()/2, 100))
    
    powers = ["Speed Boost", "Shield", "Slow Motion"]
    power_buttons = {}
    y_pos = 200
    for i, power in enumerate(powers):
        button_rect = pygame.Rect(screen_width/2 - 100, y_pos, 200, 50)
        power_buttons[power] = button_rect
        pygame.draw.rect(screen, (0, 200, 0), button_rect)
        power_text = button_font.render(power, True, (255, 255, 255))
        screen.blit(power_text, (button_rect.centerx - power_text.get_width()/2, button_rect.centery - button_rect.height/2))
        y_pos += 70
    
    return power_buttons

# Skins
skins = {
    "classic": {"color": (0, 0, 255), "unlocked": True, "cost": 0},
    "red": {"color": (255, 0, 0), "unlocked": False, "cost": 100},
    "green": {"color": (0, 255, 0), "unlocked": False, "cost": 200},
    "yellow": {"color": (255, 255, 0), "unlocked": False, "cost": 300}
}
current_skin = "classic"

# Accounts
accounts = {}
current_account = None
input_text = ""

# Money
money = 0

# Laps
lap = 1
lap_threshold = 10  # Score per lap

# Enemies
enemy_speed = 0.15
enemies = []

for i in range(2):
    enemy_x = random.randint(100, 650)
    enemy_y = random.randint(-300, -100)
    enemies.append([enemy_x, enemy_y])

def draw_enemies(enemy_list):
    for enemy_pos in enemy_list:
        pygame.draw.rect(screen, (255, 165, 0), (enemy_pos[0], enemy_pos[1], 25, 40))  # Orange enemy car

# --- Skins Menu ---
def draw_skins_menu():
    screen.fill((0, 0, 0))
    title_font = pygame.font.Font(None, 80)
    skin_font = pygame.font.Font(None, 50)
    money_font = pygame.font.Font(None, 36)

    title_text = title_font.render("Select Skin", True, (255, 255, 255))
    screen.blit(title_text, (screen_width/2 - title_text.get_width()/2, 50))

    money_text = money_font.render(f"Money: {money}", True, (255, 255, 0))
    screen.blit(money_text, (10, 10))

    skin_buttons = {}
    y_pos = 150
    for skin_id, skin_data in skins.items():
        button_rect = pygame.Rect(screen_width/2 - 150, y_pos, 300, 50)
        skin_buttons[skin_id] = button_rect
        
        if skin_data["unlocked"]:
            color = (0, 200, 0) if current_skin == skin_id else (100, 100, 100)
        else:
            color = (200, 0, 0) if money >= skin_data["cost"] else (50, 50, 50)
        pygame.draw.rect(screen, color, button_rect)
        
        status = "Selected" if current_skin == skin_id else ("Unlocked" if skin_data["unlocked"] else f"Buy ({skin_data['cost']})")
        skin_text = skin_font.render(f"{skin_id.capitalize()}: {status}", True, (255, 255, 255))
        screen.blit(skin_text, (button_rect.centerx - skin_text.get_width()/2, button_rect.centery - button_rect.height/2))
        y_pos += 70

    back_button_rect = pygame.Rect(screen_width/2 - 100, y_pos + 20, 200, 50)
    pygame.draw.rect(screen, (200, 0, 0), back_button_rect)
    back_text = skin_font.render("Back", True, (255, 255, 255))
    screen.blit(back_text, (back_button_rect.centerx - back_text.get_width()/2, back_button_rect.centery - back_button_rect.height/2))
    
    return skin_buttons, back_button_rect

# Account functions
def load_accounts():
    global accounts
    try:
        with open('accounts.json', 'r') as f:
            accounts = json.load(f)
    except FileNotFoundError:
        accounts = {}

def save_accounts():
    with open('accounts.json', 'w') as f:
        json.dump(accounts, f)

def load_account_data():
    global money, skins
    if current_account:
        data = accounts[current_account]
        money = data["money"]
        unlocked = data["unlocked_skins"]
        for skin_id in skins:
            skins[skin_id]["unlocked"] = skin_id in unlocked

def save_account_data():
    if current_account:
        accounts[current_account]["money"] = money
        accounts[current_account]["unlocked_skins"] = [s for s in skins if skins[s]["unlocked"]]

# --- Account Selection Menu ---
def draw_account_selection_menu():
    screen.fill((0, 0, 0))
    title_font = pygame.font.Font(None, 80)
    account_font = pygame.font.Font(None, 50)
    title_text = title_font.render("Select Account", True, (255, 255, 255))
    screen.blit(title_text, (screen_width/2 - title_text.get_width()/2, 50))
    
    account_buttons = {}
    y_pos = 150
    for username in accounts:
        button_rect = pygame.Rect(screen_width/2 - 150, y_pos, 300, 50)
        account_buttons[username] = button_rect
        color = (0, 200, 0) if current_account == username else (100, 100, 100)
        pygame.draw.rect(screen, color, button_rect)
        account_text = account_font.render(username, True, (255, 255, 255))
        screen.blit(account_text, (button_rect.centerx - account_text.get_width()/2, button_rect.centery - button_rect.get_height()/2))
        y_pos += 70
    
    create_button_rect = pygame.Rect(screen_width/2 - 100, y_pos + 20, 200, 50)
    pygame.draw.rect(screen, (0, 100, 200), create_button_rect)
    create_text = account_font.render("Create New", True, (255, 255, 255))
    screen.blit(create_text, (create_button_rect.centerx - create_text.get_width()/2, create_button_rect.centery - create_text.get_height()/2))
    
    return account_buttons, create_button_rect

# --- Create Account Menu ---
def draw_create_account_menu():
    screen.fill((0, 0, 0))
    title_font = pygame.font.Font(None, 80)
    input_font = pygame.font.Font(None, 50)
    title_text = title_font.render("Create New Account", True, (255, 255, 255))
    screen.blit(title_text, (screen_width/2 - title_text.get_width()/2, 100))
    
    prompt_text = input_font.render("Enter username:", True, (255, 255, 255))
    screen.blit(prompt_text, (screen_width/2 - prompt_text.get_width()/2, 200))
    
    input_rect = pygame.Rect(screen_width/2 - 150, 300, 300, 50)
    pygame.draw.rect(screen, (255, 255, 255), input_rect, 2)
    text_surface = input_font.render(input_text, True, (255, 255, 255))
    screen.blit(text_surface, (input_rect.x + 10, input_rect.y + 10))
    
    return input_rect

load_accounts()

# Game loop
running = True
game_state = "menu"  # "menu", "playing", "game_over", "map_selection"

while running:
    if game_state == "menu":
        start_button, maps_button, skins_button, accounts_button = draw_main_menu()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if start_button.collidepoint(event.pos) and current_account:
                    game_state = "playing"
                elif maps_button.collidepoint(event.pos):
                    game_state = "map_selection"
                elif skins_button.collidepoint(event.pos):
                    game_state = "skins"
                elif accounts_button.collidepoint(event.pos):
                    game_state = "account_selection"

    elif game_state == "map_selection":
        map_buttons, back_button = draw_map_selection_menu()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_button.collidepoint(event.pos):
                    game_state = "menu"
                for map_id, button_rect in map_buttons.items():
                    if button_rect.collidepoint(event.pos):
                        current_map = map_id
                        game_state = "menu"

    elif game_state == "playing":
        # Draw the selected map
        if current_map == "rainbow":
            screen.fill((0, 0, 20))  # Deep blue space color
            draw_stars()
            draw_rainbow_road()
        elif current_map == "classic":
            draw_classic_track()
        elif current_map == "desert":
            draw_desert_track()
        elif current_map == "city":
            draw_city_track()
        elif current_map == "forest":
            draw_forest_track()

        scroll_y += obstacle_speed * speed_multiplier
        left_boundary = 100 + 50 * math.sin(scroll_y * 0.005)
        right_boundary = 700 + 50 * math.sin(scroll_y * 0.005)

        # Player movement
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_a:
                    player_x_change = -player_speed
                if event.key == pygame.K_d:
                    player_x_change = player_speed
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_a or event.key == pygame.K_d:
                    player_x_change = 0
        
        player_x += player_x_change

        # Boundaries
        if player_x <= left_boundary:
            player_x = left_boundary
        elif player_x >= right_boundary - 25:
            player_x = right_boundary - 25

        # Move and draw obstacles
        for obstacle_pos in obstacles:
            obstacle_pos[1] += obstacle_speed * speed_multiplier
            if obstacle_pos[1] > screen_height:
                obstacle_pos[1] = random.randint(-200, -50)
                obstacle_pos[0] = random.randint(100, 650)
                score_value += 1
                money += 1
                if score_value % lap_threshold == 0:
                    lap += 1
                    if lap > 3:
                        game_state = "win"
        
        draw_obstacles(obstacles)

        # Move and draw power-ups
        for power_pos in power_ups:
            power_pos[1] += power_speed * speed_multiplier
            if power_pos[1] > screen_height:
                power_pos[1] = random.randint(-200, -50)
                power_pos[0] = random.randint(100, 650)
        
        draw_power_ups(power_ups)

        # Move and draw enemies
        for enemy_pos in enemies:
            enemy_pos[1] += enemy_speed * speed_multiplier
            # Simple AI: move left/right randomly
            if random.random() < 0.01:
                enemy_pos[0] += random.choice([-5, 5])
            enemy_pos[0] = max(100, min(650, enemy_pos[0]))
            if enemy_pos[1] > screen_height:
                enemy_pos[1] = random.randint(-300, -100)
                enemy_pos[0] = random.randint(100, 650)
        
        draw_enemies(enemies)

        # Collision detection
        if not (selected_power == "Shield"):
            for obstacle_pos in obstacles:
                if is_collision(player_x, player_y, obstacle_pos[0], obstacle_pos[1]):
                    game_state = "game_over"

        for power_pos in power_ups:
            if is_power_up_collision(player_x, player_y, power_pos[0], power_pos[1]):
                game_state = "power_selection"
                power_pos[1] = screen_height + 100

        for enemy_pos in enemies:
            if is_enemy_collision(player_x, player_y, enemy_pos[0], enemy_pos[1]):
                game_state = "game_over"

        # Power-up effect
        if selected_power and pygame.time.get_ticks() - power_effect_start > power_effect_duration:
            selected_power = None

        player_speed = 0.2
        if selected_power == "Speed Boost":
            player_speed = 0.4
        
        speed_multiplier = 1.0
        if selected_power == "Slow Motion":
            speed_multiplier = 0.5
        
        # Adjust player movement for speed changes
        if player_x_change != 0:
            player_x_change = (player_x_change / abs(player_x_change)) * player_speed

        player(player_x, player_y)
        show_score(text_x, text_y)
    
    elif game_state == "game_over":
        game_over_text()
        restart_button_rect = pygame.Rect(screen_width/2 - 100, 350, 200, 50)
        pygame.draw.rect(screen, (0, 200, 0), restart_button_rect)
        restart_text = font.render("Restart", True, (255, 255, 255))
        screen.blit(restart_text, (restart_button_rect.centerx - restart_text.get_width()/2, restart_button_rect.centery - restart_button_rect.height/2))
        menu_button_rect = pygame.Rect(screen_width/2 - 100, 420, 200, 50)
        pygame.draw.rect(screen, (0, 100, 200), menu_button_rect)
        menu_text = font.render("Main Menu", True, (255, 255, 255))
        screen.blit(menu_text, (menu_button_rect.centerx - menu_text.get_width()/2, menu_button_rect.centery - menu_button_rect.height/2))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if restart_button_rect.collidepoint(event.pos):
                    reset_game()
                    game_state = "playing"
                elif menu_button_rect.collidepoint(event.pos):
                    game_state = "menu"

    elif game_state == "win":
        screen.fill((0, 0, 0))
        win_text = over_font.render("YOU WIN!", True, (255, 255, 255))
        screen.blit(win_text, (200, 250))
        restart_button_rect = pygame.Rect(screen_width/2 - 100, 350, 200, 50)
        pygame.draw.rect(screen, (0, 200, 0), restart_button_rect)
        restart_text = font.render("Restart", True, (255, 255, 255))
        screen.blit(restart_text, (restart_button_rect.centerx - restart_text.get_width()/2, restart_button_rect.centery - restart_button_rect.height/2))
        menu_button_rect = pygame.Rect(screen_width/2 - 100, 420, 200, 50)
        pygame.draw.rect(screen, (0, 100, 200), menu_button_rect)
        menu_text = font.render("Main Menu", True, (255, 255, 255))
        screen.blit(menu_text, (menu_button_rect.centerx - menu_text.get_width()/2, menu_button_rect.centery - menu_button_rect.height/2))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if restart_button_rect.collidepoint(event.pos):
                    reset_game()
                    game_state = "playing"
                elif menu_button_rect.collidepoint(event.pos):
                    game_state = "menu"

    elif game_state == "power_selection":
        power_buttons = draw_power_selection_menu()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                for power, rect in power_buttons.items():
                    if rect.collidepoint(mouse_pos):
                        selected_power = power
                        game_state = "playing"
                        power_effect_start = pygame.time.get_ticks()
                        break

    elif game_state == "skins":
        skin_buttons, back_button = draw_skins_menu()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_button.collidepoint(event.pos):
                    game_state = "menu"
                for skin_id, button_rect in skin_buttons.items():
                    if button_rect.collidepoint(event.pos):
                        if skins[skin_id]["unlocked"]:
                            current_skin = skin_id
                        else:
                            skin_cost = skins[skin_id]["cost"]
                            if money >= skin_cost:
                                money -= skin_cost
                                skins[skin_id]["unlocked"] = True
                                current_skin = skin_id
                                save_account_data()
                                save_accounts()

    elif game_state == "account_selection":
        account_buttons, create_button = draw_account_selection_menu()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                for username, button_rect in account_buttons.items():
                    if button_rect.collidepoint(event.pos):
                        current_account = username
                        load_account_data()
                        game_state = "menu"
                        break
                if create_button.collidepoint(event.pos):
                    game_state = "create_account"

    elif game_state == "create_account":
        input_rect = draw_create_account_menu()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    new_account = input_text.strip()
                    if new_account and new_account not in accounts:
                        accounts[new_account] = {"money": 0, "unlocked_skins": ["classic"]}
                        current_account = new_account
                        save_accounts()
                        game_state = "menu"
                elif event.key == pygame.K_BACKSPACE:
                    input_text = input_text[:-1]
                else:
                    input_text += event.unicode

    # Update the display
    pygame.display.update()

# Quit Pygame
pygame.quit()
