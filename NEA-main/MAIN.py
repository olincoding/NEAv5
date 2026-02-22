import random, math
import pygame, pygame_gui
import text_button, image_button
import slider


pygame.init()

#button/slider colours
PURPLE = (163, 14, 183)
GREEN = (0, 255, 120)
ORANGE = (255, 170, 60)
RED = (255, 60, 60)
DARK_GREY = (30, 30, 30)
DARK_GREEN = (45, 110, 70)
BROWN = (110, 80, 40)
BLUE = (64, 160, 255)
TANK_BLUE = (60, 120, 220)
TANK_RED  = (200, 60, 60)
WEAPON_BLACK = (0, 0, 0)
WEAPON_DARK_GREY = (70, 70, 70)
WEAPON_BLUE = (50, 100, 255)
WEAPON_RED = (255, 50, 50)
WEAPON_YELLOW = (255, 255, 0)
SHIELD_BLUE = (0, 255, 255)

ALL_WEAPONS = ["REGULAR SHOT", "BIG BOMB", "TRIPLE SHOT", "DEATH FROM ABOVE", "UNKNOWN SHOT"]
ALL_GADGETS = ["SHIELD", "FUEL"]



class Tank:
    def __init__(self, x, terrain, radius, colour, power, angle, fuel):
        self.x = x
        self.radius = radius
        self.colour = colour
        self.power = power
        self.angle = angle
        #y based on terrain
        self.y = terrain[x] - radius
        self.fuel = fuel
        self.active = False

    def move_tank(self, position, direction, terrain, distance, speed, dt):

            if direction == "left":
                if self.x > max(0, position - distance):
                    self.x -= speed * dt
                    self.y = terrain[int(self.x)] - self.radius
                else:
                    self.active = False
            elif direction == "right":
                if self.x < min(len(terrain)-1, position + distance):
                    self.x += speed * dt
                    self.y = terrain[int(self.x)] - self.radius
                else:
                    self.active = False
    
    def update_tank(self, terrain):
        #put tank y at surface of terrain
            self.y = terrain[int(self.x)] - self.radius
        

    def draw(self, screen):
        pygame.draw.circle(screen, self.colour, (self.x, self.y), self.radius)

class Player:
    def __init__(self, name, tank, score):
        self.name = name
        self.tank = tank
        self.score = score

        self.inventory = [] 
        self.selected_weapon = None

        self.gadget = None
        self.shield_active = False

class Projectile:
    def __init__(self, x, y, angle, power, wind_value):
        self.x = x
        self.y = y
        self.radius = 3
        self.colour = WEAPON_DARK_GREY
        self.explosion_radius = 35
        angle_rad = math.radians(angle)
        #using trigonometry to calculate the horizontal and vertical components of the velocity of the projectile
        self.vx = power * math.cos(angle_rad) * 7
        self.vy = -power * math.sin(angle_rad) * 7
        self.wind_value = wind_value
        self.active = True

    def update(self, dt, terrain, tank_1, tank_2):

        #using suvat to calculate new coordinates and velocity
        g = 300
        self.x += self.vx * dt
        self.y += self.vy * dt + 0.5 * g * dt**2
        self.vy += g * dt
        #wind
        self.vx += self.wind_value * dt * 5

        terrain_x = max(0, min(len(terrain)-1, int(self.x)))

        #check when hits terrain or tanks
        if self.y >= terrain[terrain_x] - self.radius or self.check_tank_collide(tank_1) == True or self.check_tank_collide(tank_2) == True:
            self.active = False

    def explode(self, terrain_new):

        #loop for all affected x and y positions
        for x in range(int(self.x - self.explosion_radius), int(self.x + self.explosion_radius)):
            
            #ensure x and y are inside the screen
            if 0 <= x < len(terrain_new):

                for y in range(int(self.y - self.explosion_radius),
                            int(self.y + self.explosion_radius)):

                    if 0 <= y < len(terrain_new[0]):
                        
                        #horizontal and vertical distances from impact
                        dx = x - self.x
                        dy = y - self.y

                        #equation of circle
                        if dx**2 + dy**2 <= self.explosion_radius**2:
                            terrain_new[x][y] = 0

        return update_terrain(terrain_new)
    
    def check_tank_collide(self, tank):
        dx = self.x - tank.x
        dy = self.y - tank.y
        #distance between tank and projectile centres
        distance_squared = dx**2 + dy**2
        #if they touch, return true
        if distance_squared <= (self.radius + tank.radius)**2:
            return True
    
    def calculate_score(self, tank):
        dx = self.x - tank.x
        dy = self.y - tank.y
        #distance between tank and projectile centres
        distance_squared = dx**2 + dy**2
        if distance_squared < (self.explosion_radius + tank.radius)**2:
            return int(((self.explosion_radius + tank.radius)**2 - distance_squared) * 0.15)
        else:
            return 0


    def draw(self, screen):
        pygame.draw.circle(screen, self.colour, (int(self.x), int(self.y)), self.radius)


#weapons

#big bomb
class BigBomb(Projectile):
    def __init__(self, x, y, angle, power, wind_value):
        super().__init__(x, y, angle, power, wind_value)
        #bigger explosion and colour code
        self.explosion_radius *= 2
        #larger projectile
        self.radius *= 2
        self.colour = WEAPON_BLACK

#triple shot
class TripleShot(Projectile):
    def __init__(self, x, y, angle, power, wind_value):
        super().__init__(x, y, angle, power, wind_value)
        #smaller explosion per bullet and colour code
        self.explosion_radius *= 0.8
        self.colour = WEAPON_BLUE

#death from above
class DeathFromAbove(Projectile):

    def __init__(self, x, y, angle, power, wind_value):
        super().__init__(x, y, angle, power, wind_value)
        #colour code
        self.colour = WEAPON_RED

    def explode(self, terrain_new):

        global bullets

        #normal explosion first
        terrain = super().explode(terrain_new)

        #spawn 3 regular shots at top of screen 20 pixels horizontal from each other
        for offset in [-20, 0, 20]:
            falling = Projectile(self.x + offset, 0, 90, 40, 0)
            bullets.append(falling)

        return terrain

#unknown shot
class Unknown(Projectile):
    def __init__(self, x, y, angle, power, wind_value):
        super().__init__(x, y, angle, power, wind_value)
        #larger explosion and colour code
        self.explosion_radius *= 1.5
        self.colour = WEAPON_YELLOW

    def calculate_score(self, tank):

        global current_player

        score = super().calculate_score(tank)

        #25% chance to backfire
        if random.random() < 0.25:
            penalty = score // 2
            current_player.score -= penalty
            return score - penalty

        return score

#gamestates
MENU = "menu"
INITIALIZATION = "initialization"
INFO = "info"
SETTINGS = "settings"
BOT_SELECT = "bot select" 
NAME = "name"
PLAYING = "playing"
WEAPON_SELECT = "weapon select"
PAUSED = "paused"
END = "end"

state = MENU

#creating game window 
SCREEN_WIDTH = 768
SCREEN_HEIGHT = 512

#filling the screen with black when going to a new screen
BLACK = (0, 0, 0)

#writing text on the screen
def draw_text(text, font, colour, x, y):
    text_img = font.render(text, True, colour)
    screen.blit(text_img, (x,y))

#creating screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Tank Wars")

#clock
CLOCK = pygame.time.Clock()

#defining ui manager for text box input
ui_manager = pygame_gui.UIManager((SCREEN_WIDTH, SCREEN_HEIGHT))



#getting background images
menu_bg = pygame.image.load("assets/backgrounds/menu.png").convert_alpha()
settings_bg = pygame.image.load("assets/backgrounds/settings.png").convert_alpha()
initialization_bg = pygame.image.load("assets/backgrounds/initialization.png").convert_alpha()
playing_bg = pygame.image.load("assets/backgrounds/playing.png").convert_alpha()
select_weapon_bg = pygame.image.load("assets/backgrounds/select_weapon.png").convert_alpha()
paused_bg = pygame.image.load("assets/backgrounds/paused.png").convert_alpha()
end_bg = pygame.image.load("assets/backgrounds/end.png").convert_alpha()

#initialization button images
one_player_unhovered = pygame.image.load("assets/buttons/one_player_unhovered.png").convert_alpha()
one_player_hovered = pygame.image.load("assets/buttons/one_player_hovered.png").convert_alpha()
two_player_unhovered = pygame.image.load("assets/buttons/two_player_unhovered.png").convert_alpha()
two_player_hovered = pygame.image.load("assets/buttons/two_player_hovered.png").convert_alpha()

#bot select images
bot_diff_1_hovered = pygame.image.load("assets/buttons/bot_diff_1_hovered.png").convert_alpha()
bot_diff_1_unhovered = pygame.image.load("assets/buttons/bot_diff_1_unhovered.png").convert_alpha()
bot_diff_2_hovered = pygame.image.load("assets/buttons/bot_diff_2_hovered.png").convert_alpha()
bot_diff_2_unhovered = pygame.image.load("assets/buttons/bot_diff_2_unhovered.png").convert_alpha()
bot_diff_3_hovered = pygame.image.load("assets/buttons/bot_diff_3_hovered.png").convert_alpha()
bot_diff_3_unhovered = pygame.image.load("assets/buttons/bot_diff_3_unhovered.png").convert_alpha()

#bot select buttons
bot_diff_1_button = image_button.ImageButton(121, 250, bot_diff_1_unhovered, bot_diff_1_hovered, 0.4)
bot_diff_2_button = image_button.ImageButton(305, 250, bot_diff_2_unhovered, bot_diff_2_hovered, 0.4)
bot_diff_3_button = image_button.ImageButton(489, 250, bot_diff_3_unhovered, bot_diff_3_hovered, 0.4)

#scale background images
menu_bg = pygame.transform.scale(menu_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
settings_bg = pygame.transform.scale(settings_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
initialization_bg = pygame.transform.scale(initialization_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
playing_bg = pygame.transform.scale(playing_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
select_weapon_bg = pygame.transform.scale(select_weapon_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
paused_bg = pygame.transform.scale(paused_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
end_bg = pygame.transform.scale(end_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))

#playing images
move_left_unhovered = pygame.image.load("assets/buttons/move_left_unhovered.png").convert_alpha()
move_left_hovered = pygame.image.load("assets/buttons/move_left_hovered.png").convert_alpha()
move_right_unhovered = pygame.image.load("assets/buttons/move_right_unhovered.png").convert_alpha()
move_right_hovered = pygame.image.load("assets/buttons/move_right_hovered.png").convert_alpha()

#playing buttons
move_left_button = image_button.ImageButton(15, 440, move_left_unhovered, move_left_hovered, 0.125)
move_right_button = image_button.ImageButton(80, 440, move_right_unhovered, move_right_hovered, 0.125)
fire_button = text_button.TextButton("FIRE", 290, 443, 150, 50, ORANGE)
pause_button = text_button.TextButton("||", 350, 50, 50, 50, ORANGE)

#select a weapon buttons
regular_shot_button = text_button.TextButton("REGULAR SHOT", 50, 180, 275, 40, WEAPON_DARK_GREY)
big_bomb_button = text_button.TextButton("BIG BOMB", 50, 230, 275, 40, WEAPON_BLACK)
triple_shot_button = text_button.TextButton("TRIPLE SHOT", 50, 280, 275, 40, WEAPON_BLUE)
death_from_above_button = text_button.TextButton("DEATH FROM ABOVE", 50, 330, 275, 40, WEAPON_RED)
unknown_button = text_button.TextButton("UNKNOWN SHOT", 50, 380, 275, 40, WEAPON_YELLOW)

#gadget images
shield_pic = pygame.image.load("assets/backgrounds/shield.png").convert_alpha()
fuel = pygame.image.load("assets/backgrounds/fuel.png").convert_alpha()
shield_img = pygame.transform.scale(shield_pic, (250, 250))
fuel_img = pygame.transform.scale(fuel, (250, 250))

#paused buttons
resume_button = text_button.TextButton("RESUME", 255, 190, 250, 75, ORANGE)
return_menu_button = text_button.TextButton("RETURN TO MENU", 255, 310, 250, 75, ORANGE)

#end buttons
play_again_button = text_button.TextButton("PLAY AGAIN", 255, 240, 250, 75, ORANGE)
return_menu_button_2 = text_button.TextButton("RETURN TO MENU", 255, 360, 250, 75, ORANGE)

weapon_selector = pygame.image.load("assets/buttons/weapon_selector.png").convert_alpha()
weapon_selector_button = image_button.ImageButton(150, 440, weapon_selector, weapon_selector, 0.5)
gadget = pygame.image.load("assets/buttons/gadgets.png").convert_alpha()
gadget_button = image_button.ImageButton(650, 440, gadget, gadget, 0.33)

#main menu buttons
play_button = text_button.TextButton("PLAY", 75, 270, 300, 50, GREEN)
info_button = text_button.TextButton("INFORMATION GUIDE", 75, 340, 300, 50, ORANGE)
settings_button = text_button.TextButton("SETTINGS", 75, 410, 300, 50, ORANGE)
back_button = text_button.TextButton("BACK", 15, 460, 200, 40, ORANGE)

#initialization buttons
one_player_button = image_button.ImageButton(157, 200, one_player_unhovered, one_player_hovered, 0.5)
two_player_button = image_button.ImageButton(407, 200, two_player_unhovered, two_player_hovered, 0.5)
confirm_button = text_button.TextButton("CONFIRM", 553, 460, 200, 40, ORANGE)

#settings
landscaping_option = "hills"
wind = True
indicator = True
volume = 50 #percent
bot_difficulty = 1
computer = False
player_1_name = ""
player_2_name = ""
textbox_gate = False
textbox_1 = None
textbox_2 = None
terrain = None
terrain_new = None
player_1 = None
player_2 = None
moving = None
tank_position = None
wind_value = 0
bullets = []
current_player = None
non_current_player = None
turn = 1
angle = 90
best_score = 0
best_angle = 0
best_power = 0
shield_deactivate = False

#settings buttons

#landscaping
flat_button = text_button.TextButton("FLAT", 113, 150, 174, 35, RED)
hills_button = text_button.TextButton("HILLS", 297, 150, 174, 35, RED)
mountains_button = text_button.TextButton("MOUNTAINS", 481, 150, 174, 35, RED)

#wind
wind_on_button = text_button.TextButton("ON", 205, 222, 174, 35, RED)
wind_off_button = text_button.TextButton("OFF", 389, 222, 174, 35, RED)

#indicator
indicator_on_button = text_button.TextButton("ON", 205, 294, 174, 35, RED)
indicator_off_button = text_button.TextButton("OFF", 389, 294, 174, 35, RED)

#settings sliders
volume_slider = slider.Slider([375,385], [250, 25], 0.5, 0, 100, 10, 30)

#playing algorithms

#landscape generation algorithm
max_height = 400
def generate_terrain():

    #setting how much the terrain deviates by depending on landscaping option
    if landscaping_option == "flat":
        step = 0
    elif landscaping_option == "hills":
        step = 4
    elif landscaping_option == "mountains":
        step = 8

    heights = []

    #start height
    h = 250

    #creating landscape
    for _ in range(768):
        h += random.randint(-step, step)
        h = max(0, min(max_height, h))
        heights.append(h)

    #smoothen terrain
    for _ in range(4):
        for i in range(1, len(heights) - 2):
                heights[i] = (heights[i - 2] + heights[i - 1] + heights[i] + heights[i + 1] + heights[i + 2]) // 5

    return heights

def draw_terrain(screen, terrain):
    #for each x and y coordinate, draw a line from the bottom of the screen to there
    for x, y in enumerate(terrain):
        pygame.draw.line(screen, BROWN, (x, y), (x, 401))

def new_terrain(terrain):

    #creates array of width 768 and height 401
    terrain_new = [[0 for y in range(401)] for x in range(768)]

    for x in range(768):
        for y in range(terrain[x], 401):
            #all y coords below surface height is dirt
            terrain_new[x][y] = 1

    return terrain_new

def update_terrain(terrain_new):

    terrain = []

    for x in range(len(terrain_new)):
        dirt_count = 0
        #for every vertical column, count amount of dirt
        for y in range(len(terrain_new[0])):
            if terrain_new[x][y] == 1:
                dirt_count += 1

        #clear vertical column
        for y in range(len(terrain_new[0])):
            terrain_new[x][y] = 0

        #put all dirt at bottom
        for y in range(len(terrain_new[0]) - dirt_count, len(terrain_new[0])):
            terrain_new[x][y] = 1

        #get new surface height
        surface_height = len(terrain_new[0]) - dirt_count
        terrain.append(surface_height)

    return terrain

#wind generation algorithm
def wind_generation():
    w = random.randint(-20, 20)
    #shrink w for normal distribution
    return int(w * random.random())

#indicator algorithm
def draw_indicator(screen, tank, wind_value):
    points = 4
    #time between each projectile
    time_step = 0.12

    angle_rad = math.radians(tank.angle)

    #splitting into horizontal and vertical components
    vx = tank.power * math.cos(angle_rad) * 7
    vy = -tank.power * math.sin(angle_rad) * 7

    start_x = tank.x
    start_y = tank.y - tank.radius - 3
    g = 300

    for i in range(1, points + 1):

        t = i * time_step

        #projectile motion
        x = start_x + vx * t + 0.5 * wind_value * 5 * t**2
        y = start_y + vy * t + 0.5 * g * t**2

        #dots get smaller
        radius = 5 - i
        #draw dots
        pygame.draw.circle(screen, text_button.WHITE, (int(x), int(y)), radius)

#computer calculate score from shot
def bot_calc_score(computer_tank, player_tank, terrain, wind_value, angle, power):
            
    global dt

    #test bullet to calculate the hypothetical score from shot
    fake_bullet = Projectile(computer_tank.x, computer_tank.y - computer_tank.radius - 3, angle, power, wind_value)

    #calculate score for a given angle and power
    fake_bullet.active = True
    while fake_bullet.active == True:
        fake_bullet.update(dt, terrain, computer_tank, player_tank)
    score = fake_bullet.calculate_score(player_tank)

    return score

def fire(tank, weapon, bullets):

                #fire the weapon the player had selected
                if weapon == "REGULAR SHOT":
                    bullets.append(Projectile(tank.x, tank.y - tank.radius - 3, tank.angle, tank.power, wind_value))

                elif weapon == "BIG BOMB":
                    bullets.append(BigBomb(tank.x, tank.y - tank.radius - 3, tank.angle, tank.power, wind_value))

                elif weapon == "TRIPLE SHOT":
                    for offset in [-5, 0, 5]:
                        bullets.append(TripleShot(tank.x, tank.y - tank.radius - 3, tank.angle + offset, tank.power, wind_value))

                elif weapon == "DEATH FROM ABOVE":
                    bullets.append(DeathFromAbove(tank.x, tank.y - tank.radius - 3, tank.angle, tank.power, wind_value))

                elif weapon == "UNKNOWN SHOT":
                    bullets.append(Unknown(tank.x, tank.y - tank.radius - 3, tank.angle, tank.power, wind_value))


def use_gadget():

    global current_player

    #when gadget is fuel
    if current_player.gadget == "FUEL":
        current_player.tank.fuel += 3

    #when gadget is shield    
    elif current_player.gadget == "SHIELD":
        current_player.shield_active = True


#main screen
def menu():

    global state

    #put background and buttons on main menu
    screen.blit(menu_bg, (0,0))

    #clicking on play button
    if play_button.draw(screen) == True:
        state = INITIALIZATION
    #clicking on info button
    elif info_button.draw(screen) == True:
        state = INFO
    #clicking on settings button
    elif settings_button.draw(screen) == True:
        state = SETTINGS

    

#initialization
def initialization():
    
    global state
    global computer

    #put background and buttons on screen
    screen.blit(initialization_bg, (0,0))

    if one_player_button.draw(screen) == True:
        computer = True
        state = BOT_SELECT
    if two_player_button.draw(screen) == True:
        computer = False
        state = NAME

    #clicking the back button
    if back_button.draw(screen) == True:
        state = MENU


#bot select
def bot_select():
    
    global state
    global bot_difficulty

    #put background and text on screen
    screen.blit(initialization_bg, (0,0))

    draw_text("WHICH COMPUTER DIFFICULTY", text_button.button_font, GREEN, 175, 160)
    draw_text("WOULD YOU LIKE TO PLAY AGAINST?", text_button.button_font, GREEN, 125, 200)

    #setting the bot difficulty to the button they press
    if bot_diff_1_button.draw(screen) == True:
        bot_difficulty = 1
        state = NAME
    if bot_diff_2_button.draw(screen) == True:
        bot_difficulty = 2
        state = NAME
    if bot_diff_3_button.draw(screen) == True:
        bot_difficulty = 3
        state = NAME


    #clicking the back button
    if back_button.draw(screen) == True:
        state = INITIALIZATION


#name
def name():
    global state  
    global computer, player_1_name, player_2_name, textbox_gate, textbox_1, textbox_2, dt

    #put background and buttons on screen
    screen.blit(initialization_bg, (0,0))

    #when one player
    if computer == True:
        draw_text("WHAT NAME DO YOU WANT TO", text_button.button_font, GREEN, 195, 180)
        draw_text("GIVE YOUR TANK?", text_button.button_font, GREEN, 260, 220)
        #text box border
        pygame.draw.rect(screen, GREEN, pygame.Rect(234, 300, 300, 40), 2)

        #first frame so the text box is only drawn once
        if textbox_gate == False:
            textbox_gate = True
            textbox_1 = pygame_gui.elements.UITextEntryLine(pygame.Rect(234, 300, 300, 40), ui_manager)
            textbox_1.focus()

        #once the confirm button is pressed
        if confirm_button.draw(screen) == True:
            player_1_name = textbox_1.get_text()
            textbox_1.kill()
            textbox_gate = False
            state = PLAYING

    #when two players
    elif computer == False:
        draw_text("WHAT NAMES DO YOU WANT TO", text_button.button_font, GREEN, 195, 160)
        draw_text("GIVE YOUR TANKS?", text_button.button_font, GREEN, 260, 200)
        draw_text("PLAYER 1:", text_button.button_font, GREEN, 240, 250)
        draw_text("PLAYER 2:", text_button.button_font, GREEN, 240, 350)
        #text box borders
        pygame.draw.rect(screen, GREEN, pygame.Rect(234, 290, 300, 40), 2)
        pygame.draw.rect(screen, GREEN, pygame.Rect(234, 390, 300, 40), 2)

        #first frame so the text box is only drawn once
        if textbox_gate == False:
            textbox_gate = True
            textbox_1 = pygame_gui.elements.UITextEntryLine(pygame.Rect(234, 290, 300, 40), ui_manager)
            textbox_2 = pygame_gui.elements.UITextEntryLine(pygame.Rect(234, 390, 300, 40), ui_manager)
            textbox_1.focus()


        #once the confirm button is pressed
        if confirm_button.draw(screen) == True:
            player_1_name = textbox_1.get_text()
            player_2_name = textbox_2.get_text()
            textbox_1.kill()
            textbox_2.kill()
            textbox_gate = False
            state = PLAYING


    #update the screen and draw on ui elements every frame
    ui_manager.update(dt)
    ui_manager.draw_ui(screen) 
    #clicking the back button
    if back_button.draw(screen) == True:
        textbox_gate = False
        if computer == True:
            textbox_1.kill()
            state = BOT_SELECT
        elif computer == False:
            textbox_1.kill()
            textbox_2.kill()
            state = INITIALIZATION

def playing():

    global state, terrain, terrain_new, player_1, player_2, player_1_name, player_2_name, moving, tank_position, bullets, wind_value, indicator
    global current_player, non_current_player, computer, bot_difficulty, turn, angle, best_score, best_angle, best_power, shield_deactivate
    #put background and buttons on screen
    screen.blit(playing_bg)

    #draw terrain and add tanks and players and define wind
    if terrain is None:
        terrain = generate_terrain()

        tank_1 = Tank(100, terrain, 8, TANK_BLUE, 60, 30, 5)
        tank_2 = Tank(668, terrain, 8, TANK_RED, 60, 150, 5)

        player_1 = Player(player_1_name, tank_1, 0)
        player_2 = Player(player_2_name, tank_2, 0)

        #add 10 random weapons to each player inventory and give each player a selected weapon and a gadget
        player_1.inventory = random.choices(ALL_WEAPONS, k=10)
        player_1.selected_weapon = player_1.inventory[0]
        player_1.gadget = random.choice(ALL_GADGETS)

        player_2.inventory = random.choices(ALL_WEAPONS, k=10)
        player_2.selected_weapon = player_2.inventory[0]
        player_2.gadget = random.choice(ALL_GADGETS)




        #if the player has chosen a bot
        if computer == True:
            if bot_difficulty == 1:
                player_2.name = "COMPUTER 1"
            elif bot_difficulty == 2:
                player_2.name = "COMPUTER 2"
            elif bot_difficulty == 3:
                player_2.name = "COMPUTER 3"


        #player 1 always starts
        current_player = player_1
        non_current_player = player_2
        
        #define wind
        if wind == True:
            wind_value = wind_generation()
        else:
            wind_value = 0

    pygame.draw.rect(screen, BLACK, pygame.Rect(0, max_height, 768, 512-max_height))

    draw_terrain(screen, terrain)
    non_current_player.tank.draw(screen)
    #if player has shield active
    if non_current_player.shield_active == True:
            pygame.draw.circle(screen, SHIELD_BLUE,  (non_current_player.tank.x, non_current_player.tank.y), 40, 3)

    #draw user interface
    draw_text(f"FUEL:{current_player.tank.fuel}", text_button.button_font, RED, 27, 403)
    draw_text(current_player.name.upper() + "'S TURN", text_button.button_font, GREEN, 260, 403)
    draw_text("ANGLE:" + str(current_player.tank.angle), text_button.button_font, ORANGE, 475, 438)
    draw_text("POWER:" + str(current_player.tank.power), text_button.button_font, ORANGE, 475, 465)
    draw_text(player_1.name.upper(), text_button.button_font, BLUE, 20, 8)
    draw_text("SCORE:" + str(player_1.score), text_button.button_font, BLUE, 20, 38)
    draw_text(player_2.name.upper(), text_button.button_font, RED, 590, 8)
    draw_text("SCORE:" + str(player_2.score), text_button.button_font, RED, 590, 38)
    draw_text("TURN:" + str(turn), text_button.button_font, ORANGE, 325, 10)

    #display current player weapon
    if current_player == player_1:
        draw_text("WEAPON:" + str(player_1.selected_weapon), text_button.button_font, BLUE, 20, 370)

    elif current_player == player_2:
        draw_text("WEAPON:" + str(player_2.selected_weapon), text_button.button_font, RED, 20, 370)

    #pause button
    if pause_button.draw(screen) == True:
        state = PAUSED

    #drawing wind
    if wind_value < 0:
        draw_text("<- WIND:" + str(abs(wind_value)), text_button.button_font, BLUE, 600, 403)
    elif wind_value > 0:
        draw_text("WIND:" + str(abs(wind_value)) + " ->", text_button.button_font, BLUE, 600, 403)
    else:
        draw_text("WIND:0", text_button.button_font, BLUE, 600, 403)

    #when its computer's turn
    if current_player == player_2 and computer == True and moving == None and not bullets:

        #use gadget
        if current_player.gadget != None:
            use_gadget()
            current_player.gadget = None


        tank_position = current_player.tank.x
        current_player.tank.draw(screen)
        #if player has shield active
        if current_player.shield_active == True:
                pygame.draw.circle(screen, SHIELD_BLUE,  (current_player.tank.x, current_player.tank.y), 40, 3)

        #while still in angle iteration process
        if angle <= 180:

            #iterate over all powers for single angle
            for power in range(1, 101):

                score = bot_calc_score(player_2.tank, player_1.tank, terrain, wind_value, angle, power)
                
                #if better trajectory found
                if score > best_score:
                    best_score = score
                    best_angle = angle
                    best_power = power
            
            angle += 1

        else:
            
            #if there are no good shots within the entire range
            if best_score == 0 and current_player.tank.fuel > 0:
                moving = "left"
                current_player.tank.active = True
                angle = 90

            else:
                
                #vary from the ideal trajectory more for lower difficulty levels
                if bot_difficulty == 1:
                    best_angle += random.randint(-10, 10)
                    best_power += random.randint(-10, 10)

                elif bot_difficulty == 2:
                    best_angle += random.randint(-4, 4)
                    best_power += random.randint(-4, 4)

                #for bot difficulty 3, it is a perfect shot every time

                #ensure angles and powers are within the range
                best_angle = max(0, min(180, best_angle))
                best_power = max(1, min(100, best_power))

                #fire bullets
                tank = current_player.tank
                tank.angle = best_angle
                tank.power = best_power
                fire(tank, current_player.selected_weapon, bullets)
    
    else:
        #interface can only be interacted with when the tank is not moving and when a bullet is on the screen
        if moving == None and bullets == []:
            tank_position = current_player.tank.x

            current_player.tank.draw(screen)
            #if player has shield active
            if current_player.shield_active == True:
                    pygame.draw.circle(screen, SHIELD_BLUE,  (current_player.tank.x, current_player.tank.y), 40, 3)

            #draw indicator
            if indicator == True:
                draw_indicator(screen, current_player.tank,  wind_value)

            #control angle (left/right arrow keys)
            if pygame.key.get_pressed()[pygame.K_RIGHT]:
                #min angle is 0
                current_player.tank.angle = max(0, current_player.tank.angle - 1)
            if pygame.key.get_pressed()[pygame.K_LEFT]:
                #max angle is 180
                current_player.tank.angle = min(180, current_player.tank.angle + 1)

            #control power (up/down arrow keys)
            if pygame.key.get_pressed()[pygame.K_UP]:
                #max power is 100
                current_player.tank.power = min(100, current_player.tank.power + 1)
            if pygame.key.get_pressed()[pygame.K_DOWN]:
                #min power is 1
                current_player.tank.power = max(1, current_player.tank.power - 1)

            #sets moving to left or right so the tank starts moving when fuel is greater than zero
            if current_player.tank.fuel > 0:
                if move_left_button.draw(screen) == True:
                    moving = "left"
                    current_player.tank.active = True

                if move_right_button.draw(screen) == True:
                    moving = "right"
                    current_player.tank.active = True

            if weapon_selector_button.draw(screen) == True:
                state = WEAPON_SELECT

            if fire_button.draw(screen): 

                #do fire function
                fire(current_player.tank, current_player.selected_weapon, bullets)

            #using gadget
            if current_player.gadget != None:
                if gadget_button.draw(screen) == True:
                    use_gadget()
                    current_player.gadget = None


    #when the tank is moving
    if moving is not None:
        #moving left
        if moving == "left":
            #moves tank left a bit and draws updated tank
            current_player.tank.move_tank(tank_position, "left", terrain, 40, 20, dt)
            current_player.tank.draw(screen)
            #if player has shield active
            if current_player.shield_active == True:
                    pygame.draw.circle(screen, SHIELD_BLUE,  (current_player.tank.x, current_player.tank.y), 40, 3)

        #moving right
        elif moving == "right":
            #moves tank right a bit and draws updated tank
            current_player.tank.move_tank(tank_position, "right", terrain, 40, 20, dt)
            current_player.tank.draw(screen)
            #if player has shield active
            if current_player.shield_active == True:
                    pygame.draw.circle(screen, SHIELD_BLUE,  (current_player.tank.x, current_player.tank.y), 40, 3)

        #when the tank has finished moving
        if not current_player.tank.active:
            moving = None
            current_player.tank.fuel -= 1

    #when game ends
    if turn > 20:
        terrain = None
        turn = 1
        state = END
    
    #when a bullet is moving
    if bullets:
        #update every bullet on screen and draw
        for bullet in bullets[:]:
            bullet.update(dt, terrain, current_player.tank, non_current_player.tank)
            bullet.draw(screen)
            current_player.tank.draw(screen)
            #if player has shield active
            if current_player.shield_active == True:
                    pygame.draw.circle(screen, SHIELD_BLUE,  (current_player.tank.x, current_player.tank.y), 40, 3)
            
            #when a bullet lands
            if not bullet.active:
                #explode terrain and update tanks
                terrain = bullet.explode(new_terrain(terrain))

                #if opponent's shield is active, no score gained
                if non_current_player.shield_active == True:
                    if bullet.calculate_score(non_current_player.tank) > 0:
                        shield_deactivate = True
                else:
                    current_player.score += bullet.calculate_score(non_current_player.tank)


                current_player.score -= bullet.calculate_score(current_player.tank)

                current_player.tank.update_tank(terrain)
                non_current_player.tank.update_tank(terrain)

                bullets.remove(bullet)

        if not bullets:

            # remove used weapon from inventory
            current_player.inventory.remove(current_player.selected_weapon)

            #if still weapons in inventory, pick a new current weapon for the player
            if current_player.inventory:
                current_player.selected_weapon = current_player.inventory[0]

            #if shield active and it was destroyed, remove it
            if shield_deactivate == True:
                shield_deactivate = False
                non_current_player.shield_active = False

            #switch turn
            temp = current_player
            current_player = non_current_player
            non_current_player = temp
            turn += 1

            #reset angle back to 90 and best_score back to 0 if changed by bot during turn
            angle = 90
            best_score = 0


#information guide screen
def info():

    global state   

    #put background and buttons on screen
    screen.fill((0,0,0))

    draw_text("This is the information screen", text_button.button_font, text_button.WHITE, 175, 100)

    #clicking the back button
    if back_button.draw(screen) == True:
        state = MENU

#settings screen
def settings():

    global state
    global landscaping_option, wind, indicator, volume

    #put background and buttons on screen
    screen.blit(settings_bg, (0,0))


    #making the correct button green
    flat_button.colour = RED
    hills_button.colour = RED
    mountains_button.colour = RED

    if landscaping_option == "flat":
        flat_button.colour = GREEN
    elif landscaping_option == "hills":
        hills_button.colour = GREEN
    elif landscaping_option == "mountains":
        mountains_button.colour = GREEN

    #making the correct button green
    wind_off_button.colour = RED
    wind_on_button.colour = RED

    if wind == False:
        wind_off_button.colour = GREEN
    elif wind == True:
        wind_on_button.colour = GREEN

    #making the correct button green
    indicator_off_button.colour = RED
    indicator_on_button.colour = RED

    if indicator == False:
        indicator_off_button.colour = GREEN
    elif indicator == True:
        indicator_on_button.colour = GREEN

    #clicking the back button
    if back_button.draw(screen) == True:
        state = MENU

    #clicking on a landscaping option
    if flat_button.draw(screen) == True:
        landscaping_option = "flat"
    if hills_button.draw(screen) == True:
        landscaping_option = "hills"
    if mountains_button.draw(screen) == True:
        landscaping_option = "mountains"

    #clicking on a wind option
    if wind_off_button.draw(screen) == True:
        wind = False
    if wind_on_button.draw(screen) == True:
        wind = True

    #clicking on an indicator option
    if indicator_off_button.draw(screen) == True:
        indicator = False
    if indicator_on_button.draw(screen) == True:
        indicator = True

    #sliding the volume
    volume = volume_slider.render(ORANGE, DARK_GREY, GREEN, DARK_GREEN, screen)
    #percentage text
    draw_text(str(int(volume)) + "%", text_button.button_font, text_button.WHITE, 510, 370)
    
#weapon selector
def weapon_selector_screen():

    global state, current_player


    screen.fill(BLACK)
    screen.blit(select_weapon_bg)
    #draw currently selected weapon
    draw_text("SELECTED WEAPON: " + current_player.selected_weapon, text_button.button_font, GREEN, 50, 135)

    #count how much of each weapon in inventory
    regular_count = current_player.inventory.count("REGULAR SHOT")
    big_bomb_count = current_player.inventory.count("BIG BOMB")
    triple_shot_count = current_player.inventory.count("TRIPLE SHOT")
    death_from_above_count = current_player.inventory.count("DEATH FROM ABOVE")
    unknown_count = current_player.inventory.count("UNKNOWN SHOT")
    
    #only display button if more than 0
    if regular_count > 0:
        draw_text("X" + str(regular_count), text_button.button_font, text_button.WHITE, 350, 180)
        if regular_shot_button.draw(screen) == True:
            current_player.selected_weapon = "REGULAR SHOT"

    if big_bomb_count > 0:
        draw_text("X" + str(big_bomb_count), text_button.button_font, text_button.WHITE, 350, 230)
        if big_bomb_button.draw(screen) == True:
            current_player.selected_weapon = "BIG BOMB"

    if triple_shot_count > 0:
        draw_text("X" + str(triple_shot_count), text_button.button_font, text_button.WHITE, 350, 280)
        if triple_shot_button.draw(screen) == True:
            current_player.selected_weapon = "TRIPLE SHOT"

    if death_from_above_count > 0:
        draw_text("X" + str(death_from_above_count), text_button.button_font, text_button.WHITE, 350, 330)
        if death_from_above_button.draw(screen) == True:
            current_player.selected_weapon = "DEATH FROM ABOVE"

    if unknown_count > 0:
        draw_text("X" + str(unknown_count), text_button.button_font, text_button.WHITE, 350, 380)
        if unknown_button.draw(screen) == True:
            current_player.selected_weapon = "UNKNOWN SHOT"

    if current_player.gadget == "SHIELD":
        screen.blit(shield_img, (450, 200))

    elif current_player.gadget == "FUEL":
        screen.blit(fuel_img, (450, 200))


    if back_button.draw(screen) == True:
        state = PLAYING

    

    

    

#paused screen
def paused():

    global state, terrain, turn, bullets

    screen.fill(BLACK)
    screen.blit(paused_bg)

    #resume playing
    if resume_button.draw(screen) == True:
        state = PLAYING
    #back to main menu
    if return_menu_button.draw(screen) == True:
        terrain = None
        turn = 1
        bullets = []
        state = MENU

def end():

    global state

    screen.fill(BLACK)
    screen.blit(end_bg)

    #display winner
    if player_1.score > player_2.score:
        draw_text(player_1.name.upper() + " WON WITH SCORE:" + str(player_1.score), text_button.button_font, GREEN, 200, 160)
    elif player_1.score < player_2.score:
        draw_text(player_2.name.upper() + " WON WITH SCORE:" + str(player_2.score), text_button.button_font, GREEN, 200, 160)
    #draw
    else:
        draw_text("IT WAS A DRAW WITH SCORES:" + str(player_1.score), text_button.button_font, GREEN, 160, 160)

    #new game
    if play_again_button.draw(screen) == True:
        state = PLAYING

    #back to main menu
    if return_menu_button_2.draw(screen) == True:
        state = MENU
    
    


#main loop
run = True
while run:

    #60 fps cap
    dt = CLOCK.tick(60)/1000


    #quit the program if the user presses quit
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        #adds keyboard input to text boxes
        ui_manager.process_events(event)

    #points to different screens depending on the game state
    if state == MENU:
        menu()
    elif state == INITIALIZATION:
        initialization()
    elif state == INFO:
        info()
    elif state == SETTINGS:
        settings()
    elif state == BOT_SELECT:
        bot_select()
    elif state == NAME:
        name()
    elif state == PLAYING:
        playing()
    elif state == PAUSED:
        paused()
    elif state == WEAPON_SELECT:
        weapon_selector_screen()
    elif state == END:
        end()

    pygame.display.update()



pygame.quit()
quit()

