import pygame
import random
import sys   #system rltd kaj (exit)
import os    #operating sys rltd (file chk)
from PIL import Image, ImageSequence  #animation img handeler
import json    #data save korte

                                                                    #---------------json-------------------
USER_DATA_FILE = "users.json"
def load_data():   
    if os.path.exists(USER_DATA_FILE):
        with open(USER_DATA_FILE, "r") as f:
            return json.load(f)
    return {}
def save_data(data):
    with open(USER_DATA_FILE, "w") as f:
        json.dump(data, f)
user_data = load_data()  #load previous data
current_user = "Guest"


                                                                    # ---------------- High Score ----------------
# Check if a highscore file exists, if yes, read the score, else set to 0
HIGH_SCORE_FILE = "highscore.txt"
if os.path.exists(HIGH_SCORE_FILE):
    with open(HIGH_SCORE_FILE, "r") as f: # Read high score
        try:
            highest_score = int(f.read())# Convert to integer
        except:
            highest_score = 0 #If conversion fails, set to 0
else:
    highest_score = 0 # No file,set high score to 0


                                                                    # ---------------- Initialization ----------------
pygame.init()  # Initialize Pygame
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))  # Create window
pygame.display.set_caption("CAR RACING GAME")
clock = pygame.time.Clock()  # Clock to control FPS


                                                                    # ---------------- Constants ----------------------
PLAYER_WIDTH, PLAYER_HEIGHT = 100, 140  # Player car size
ENEMY_WIDTH, ENEMY_HEIGHT = 70, 130    # Enemy car size


                                                                    # ----------------Fonts used in game---------------
CRASH_FONT = pygame.font.SysFont("Impact", 100)
LEVEL_FONT = pygame.font.SysFont("Impact", 80)
UI_FONT = pygame.font.SysFont("Arial", 22, bold=True)
PAUSE_TITLE_FONT = pygame.font.SysFont("Impact", 120)
INSTR_FONT = pygame.font.SysFont("Arial", 30, bold=True)
BUTTON_FONT = pygame.font.SysFont("Arial", 28, bold=True)


                                                                    # ---------------- Classes (MUNIA)-------------------------
class Background:
    """Handles the background, grass, lane strips, center strip, and images"""  #Background class
    
    def __init__(self): 
        self.center_strip_y = 0  # movement & center
        self.grass_y = 0      # grass movement
       
    # 1. Load and Scale Player Car
        self.player_car = pygame.transform.scale(
            pygame.image.load("car1.gif"), (PLAYER_WIDTH, PLAYER_HEIGHT)
        )
    # 2. Load and Scale Enemy Cars in one go
        raw_enemy_images = [
            "car7.png", "car6.png", "car5.png", 
            "car4.png", "car3.png", "car2.png"
        ]
        self.enemy_cars = [
            pygame.transform.scale(pygame.image.load(img), (ENEMY_WIDTH, ENEMY_HEIGHT)) 
            for img in raw_enemy_images
        ]
# Road and background images
        self.grass_img = pygame.transform.scale(pygame.image.load("grass.jpg"), (120, 600))
        self.lane_strip = pygame.image.load("strip.jpg")
        self.center_strip = pygame.image.load("yellow_strip.jpg")
        self.pause_bg = pygame.transform.scale(pygame.image.load("background2.jpg"), (SCREEN_WIDTH, SCREEN_HEIGHT)) # Pause background
        self.intro_bg = pygame.transform.scale(pygame.image.load("background.jpg"), (SCREEN_WIDTH, SCREEN_HEIGHT)) #intro

    def draw(self): 
        """Draws and animates grass and road strips"""
    
# Grass animation
        self.grass_y += 7 # Move grass down if num increases it faster
        if self.grass_y >= SCREEN_HEIGHT: # Reset grass position
            self.grass_y = 0 #if grasss down thn reset to top
        screen.blit(self.grass_img, (0, self.grass_y))# Draw left grass image
        screen.blit(self.grass_img, (0, self.grass_y - SCREEN_HEIGHT)) # Draw second grass image above first for seamless loop       
        screen.blit(self.grass_img, (680, self.grass_y))# Draw right grass image
        screen.blit(self.grass_img, (680, self.grass_y - SCREEN_HEIGHT))

# Center strip animation
        self.center_strip_y += 7 # Move center strip down
        if self.center_strip_y >= 100: # center strip position           
            self.center_strip_y = 0 # if center strip moved down fully reset to top
        for y in range(-100, SCREEN_HEIGHT, 100): #strip repeated(strt-img hght,scn hght,step-img hght)         
            screen.blit(self.center_strip, (400, y + self.center_strip_y)) #animaion,position to scroll

# Lane borders
        screen.blit(self.lane_strip, (120, 0))
        screen.blit(self.lane_strip, (680, 0))
               #---------------------bushra----------------------
class UI:
    """Handles all the UI panels, scoreboard, level, and buttons"""
    
    def draw_scoreboard(self, passed, score):
        """Draw the passed cars count and current score"""
        pygame.draw.rect(screen, (20, 20, 20), (5, 40, 110, 35), border_radius=5) # Background-rectangle
        pygame.draw.rect(screen, (0, 255, 255), (5, 40, 110, 35), 2, border_radius=5) # Border
        screen.blit(UI_FONT.render(f"Passed: {passed}", True, (0, 255, 255)), (12, 47))     
        pygame.draw.rect(screen, (20, 20, 20), (5, 85, 110, 35), border_radius=5)
        pygame.draw.rect(screen, (255, 165, 0), (5, 85, 110, 35), 2, border_radius=5)
        screen.blit(UI_FONT.render(f"Score: {score}", True, (255, 215, 0)), (12, 92))

    def draw_level_panel(self, level):
        """Draw the current level panel"""
        pygame.draw.rect(screen, (20, 20, 20), (685, 40, 110, 35), border_radius=5)
        pygame.draw.rect(screen, (255, 255, 255), (685, 40, 110, 35), 2, border_radius=5)
        screen.blit(UI_FONT.render(f"Level: {level}", True, (255, 255, 255)), (700, 47))

    def draw_fixed_button(self, text, x, y, w, h, ic, hc):
        """Draw a clickable button with hover effect"""
        mouse = pygame.mouse.get_pos() # present location khuja
        click = pygame.mouse.get_pressed()
        if x < mouse[0] < x + w and y < mouse[1] < y + h:
            pygame.draw.rect(screen, hc, (x, y, w, h), border_radius=10)
            if click[0] == 1:
                pygame.time.delay(150)  # small delay to avoid multiple clicks
                return True
        else:
            pygame.draw.rect(screen, ic, (x, y, w, h), border_radius=10)
        txt = UI_FONT.render(text, True, (255, 255, 255))
        screen.blit(txt, txt.get_rect(center=(x + w // 2, y + h // 2)))
        return False
                                      #--------------MUNIA-------------------
class Player:
    def __init__(self, x=400, y=470):
        self.x = x
        self.y = y
        self.speed = 0
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        
# --- GIF LOADING LOGIC ---
        self.frames = []
        try:
            pil_img = Image.open("car1.gif") #pil= GIF FILE KHULA   
            for frame in ImageSequence.Iterator(pil_img):
                frame = frame.convert("RGBA")
                frame_data = frame.tobytes("raw", "RGBA")
                pygame_surface = pygame.image.fromstring(frame_data, frame.size, "RGBA") 
                
    # Scale each frame to the correct size
                scaled_frame = pygame.transform.scale(pygame_surface, (self.width, self.height)) #frame ke car er size e resize
                self.frames.append(scaled_frame) #fram list jog kora
        except Exception as e:
            print(f"Error loading GIF: {e}")
            # Fallback to a static image if GIF fails
            self.frames = [pygame.transform.scale(pygame.image.load("car1.jpg"), (self.width, self.height))]
            
        self.current_frame = 0
        self.anim_speed = 0.15 # Adjust this (lower = slower, higher = faster)

    def move(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: self.speed = -8
        elif keys[pygame.K_RIGHT]: self.speed = 8
        else: self.speed = 0
        self.x += self.speed
        self.x = max(130, min(self.x, 670 - self.width))

    def draw(self, background_obj): # Added background_obj parameter for consistency
        if len(self.frames) > 1:
            # Update frame index
            self.current_frame += self.anim_speed
            if self.current_frame >= len(self.frames):
                self.current_frame = 0  
            # Draw the specific frame from the list
            image_to_draw = self.frames[int(self.current_frame)]
        else:
            # If it's just one frame, draw that
            image_to_draw = self.frames[0]           
        screen.blit(image_to_draw, (self.x, self.y))

class Enemy:
    """Represents enemy cars"""
    def __init__(self, background: Background):
        self.x = random.randrange(170, SCREEN_WIDTH - 220) # Random x position within road 
        self.y = -700 # Start above the screen
        self.speed = 10 # enemy speed
        self.index = random.randrange(len(background.enemy_cars))
        self.background = background
        self.width = ENEMY_WIDTH
        self.height = ENEMY_HEIGHT

    def move(self, passed, level):
        """Move the enemy car downward and handle passing logic"""
        self.y += self.speed #enemy car down
        if self.y > SCREEN_HEIGHT:
            # Reset enemy car to top with new random position
            self.y = -ENEMY_HEIGHT #car niche neme abr upre ashbe
            self.x = random.randrange(170, SCREEN_WIDTH - 220) #new random pos          
            self.index = random.randrange(len(self.background.enemy_cars)) #diff enemy car img
            
            passed += 1
            score = passed * 10
            # Level up every 10 cars passed          
            if passed % 10 == 0:
                level += 1
                self.speed += 2  # increase speed
            return passed, score, level
        return passed, passed * 10, level
    def draw(self):
        """Draw enemy car"""
        screen.blit(self.background.enemy_cars[self.index], (self.x, self.y))

class Game:
    """Main game controller"""
    def __init__(self):
        self.background = Background()
        self.ui = UI()
        self.player = Player()
        self.enemy = Enemy(self.background)
        
        self.passed = 0
        self.score = 0
        self.level = 1
        self.highest_score = highest_score #ager save kora hc.load
        self.last_level_up = 0  #to stp animation past level

    def check_collision(self):
        """Check collision between player and enemy car"""
        player_rect = pygame.Rect(self.player.x, self.player.y, self.player.width, self.player.height)
        enemy_rect = pygame.Rect(self.enemy.x, self.enemy.y, self.enemy.width, self.enemy.height)
        return player_rect.colliderect(enemy_rect)

    def show_level_up(self):
        """Display level up animation"""
        for alpha in range(0, 180, 15):
            screen.fill((119, 119, 119))
            self.background.draw()
            glow_surface = pygame.Surface((450, 220), pygame.SRCALPHA)
            pygame.draw.ellipse(glow_surface, (0, 255, 255, alpha), (0, 0, 450, 220))
            screen.blit(glow_surface, (175, 190))
            shadow = LEVEL_FONT.render(f"LEVEL {self.level}", True, (0, 0, 0))
            screen.blit(shadow, (262, 252))
            text = LEVEL_FONT.render(f"LEVEL {self.level}", True, (255, 255, 255))
            screen.blit(text, (260, 250))
            pygame.display.update()
            pygame.time.delay(40)

    def run(self):
        global user_data, current_user
        """Main game loop"""
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT: 
                    pygame.quit()
                    sys.exit()

            # Move player and enemy
            self.player.move()
            self.passed, self.score, self.level = self.enemy.move(self.passed, self.level)

            # Level-up trigger
            if self.passed % 10 == 0 and self.passed != 0 and self.passed != self.last_level_up:
                self.show_level_up() # animation dekhano
                self.last_level_up = self.passed

            # Draw everything
            screen.fill((119, 119, 119))
            self.background.draw()
            self.enemy.draw()
            self.player.draw(self.background)
            self.ui.draw_scoreboard(self.passed, self.score)
            self.ui.draw_level_panel(self.level)

            # Pause button
            if self.ui.draw_fixed_button("PAUSE", 685, 85, 110, 35, (100, 100, 100), (200, 200, 0)):
                self.pause_menu()

            # Collision check & Data Save
            if self.check_collision():
                #highscore.txt
                if self.score > self.highest_score:
                    self.highest_score = self.score
                    with open(HIGH_SCORE_FILE, "w") as f:
                        f.write(str(self.highest_score))
                
                # users.json
                if current_user != "Guest" and current_user in user_data: #guest hole hc save hbe nh
                    if self.score > user_data[current_user]["score"]:
                        user_data[current_user]["score"] = self.score
                        save_data(user_data) 
                
                self.game_over_screen()

            pygame.display.update()
            clock.tick(60)


                                                                 # ---------- Pause Menu (BUSHRA) -----------
   
    def pause_menu(self):
        """Pause menu with options"""
        paused = True
        while paused:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            screen.blit(self.background.pause_bg, (0, 0))

# Text & border colors
            text_color = (255, 153, 204)   # main text
            border_color = (0,0,0) #

# Center position
            x = SCREEN_WIDTH // 2
            y = 180

# Draw border (around the main text)
            for dx in [-2, 0, 2]:
             for dy in [-2, 0, 2]:
                if dx != 0 or dy != 0:  # skip center
                    border_text = PAUSE_TITLE_FONT.render("PAUSED", True, border_color)
                    screen.blit(border_text, border_text.get_rect(center=(x + dx, y + dy)))

# Draw main text
            p_text = PAUSE_TITLE_FONT.render("PAUSED", True, text_color)
            screen.blit(p_text, p_text.get_rect(center=(x, y)))

            if self.ui.draw_fixed_button("CONTINUE", 150, 450, 150, 50, (34, 177, 76), (0, 255, 0)):
                paused = False

            if self.ui.draw_fixed_button("RESTART", 325, 450, 150, 50, (0, 0, 200), (0, 0, 255)):
                self.__init__() #shb reset
                self.run()

            
            if self.ui.draw_fixed_button("MAIN MENU", 500, 450, 170, 50, (200, 0, 0), (255, 0, 0)):
                intro = IntroPage()
                intro.intro_loop()
                pygame.quit()
                sys.exit()

            pygame.display.update()
            clock.tick(15)

    def game_over_screen(self):
        running = True
        while running:
            screen.fill((50, 50, 50))
            title_font = pygame.font.SysFont("Impact", 80)
            title_text = title_font.render("YOU'RE DEAD", True, (255, 0, 0))
            screen.blit(title_text, title_text.get_rect(center=(SCREEN_WIDTH//2, 150)))
            
            score_font = pygame.font.SysFont("Arial", 40, bold=True)
            current_txt = score_font.render(f"Current Score: {self.score}", True, (255, 255, 255))
            highest_txt = score_font.render(f"Highest Score: {self.highest_score}", True, (255, 255, 255))
            
            screen.blit(highest_txt, highest_txt.get_rect(center=(SCREEN_WIDTH//2, 320)))
            screen.blit(current_txt, current_txt.get_rect(center=(SCREEN_WIDTH//2, 250)))

            if self.ui.draw_fixed_button("TRY AGAIN", 250, 450, 150, 60, (34,177,76), (0,255,0)):
                self.__init__()
                self.run()
            if self.ui.draw_fixed_button("MAIN MENU", 450, 450, 150, 60, (200,0,0), (255,0,0)):
                intro = IntroPage()
                intro.intro_loop()

            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            pygame.display.update()


                                                           # ------------ Scoreboard Page (Bushra) -------------
class Dashboard:
    def show(self, bg):
        while True:
            screen.blit(bg.pause_bg, (0, 0))
            rect = pygame.Surface((450, 400), pygame.SRCALPHA); rect.fill((0, 0, 0, 220)); screen.blit(rect, (175, 100))
            screen.blit(INSTR_FONT.render("LEADERBOARD", True, (255, 215, 0)), (280, 120))
            
            y = 180 #first score pos
           
            # Dashboard show method
            sorted_users = sorted(user_data.items(), key=lambda x: x[1]['score'], reverse=True)
            y=180
            
            ranks = ["1st", "2nd", "3rd", "4th", "5th"]

            for i, (uname, info) in enumerate(sorted_users[:5]):
              rank_text = ranks[i]
              txt = f"{rank_text}  {uname} : {info['score']}"
              screen.blit(UI_FONT.render(txt, True, (255, 255, 255)), (250, y))
              y += 40 #line shuru


            if UI().draw_fixed_button("BACK", 325, 450, 150, 40, (200, 0, 0), (255, 0, 0)): return
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            pygame.display.update(); clock.tick(60)


                                                              #-------------- Intro page (MUNIA)--------------------
class IntroPage:
    """Main menu page"""
    def __init__(self):
        self.screen, self.clock = screen, clock
        self.background = Background()
        self.title_img = pygame.image.load("CAR GAME.png").convert_alpha()
        self.title_rect = self.title_img.get_rect(center=(400,160))
        self.ui = UI() # added for login buttons

    def draw_intro_button(self, text, x, y, w, h, ic, hc):
        """Draw hoverable button for intro page"""
        mouse = pygame.mouse.get_pos()
        is_hover = False
        if x < mouse[0] < x+w and y < mouse[1] < y+h:
            pygame.draw.rect(self.screen, hc, (x, y, w, h), border_radius=15)
            pygame.draw.rect(self.screen, (255, 255, 255), (x, y, w, h), 3, border_radius=15)
            is_hover = True
        else:
            pygame.draw.rect(self.screen, ic, (x, y, w, h), border_radius=15)
            pygame.draw.rect(self.screen, (50,50,50), (x, y, w, h), 2, border_radius=15)
        txt_surf = BUTTON_FONT.render(text, True, (255, 255, 255))
        txt_rect = txt_surf.get_rect(center=(x + w // 2, y + h // 2))
        self.screen.blit(txt_surf, txt_rect)
        return is_hover

    def logout_user(self):
        """Logs out the current user"""
        global current_user
        current_user = "Guest"
        print("User logged out!")  #current user guest hbe

    def intro_loop(self):
        auth_window = AuthWindow(self.background) #Login/signup AuthWindow obj toiri
        while True:
            self.screen.blit(self.background.intro_bg,(0,0))
            title_img = pygame.image.load("CAR GAME.png")
            title_rect = title_img.get_rect()
            title_rect.center = (400, 150)
            self.screen.blit(self.title_img, self.title_rect)
# --- Top Left: Logout button (only visible if someone logged in) -------
            if current_user != "Guest":
                logout_hover = self.ui.draw_fixed_button("LOGOUT", 20, 20, 100, 40, (200,50,50), (255,100,100))
                if logout_hover:
                    self.logout_user()
                  
# --------Top Right buttons ------------
            self.login_hover = self.ui.draw_fixed_button("LOGIN", 450,20,100,40,(50,50,50),(100,100,100))
            self.signup_hover = self.ui.draw_fixed_button("SIGNUP", 560,20,100,40,(50,50,50),(100,100,100))
            self.score_btn = self.ui.draw_fixed_button("SCORES", 670,20,110,40,(0,102,204),(0,153,255))

# ------- Main menu buttons ----------
            self.start_hover = self.draw_intro_button("START", 110,480,180,70,(34,177,76),(0,255,0))
            self.instr_hover = self.draw_intro_button("INSTRUCTION", 310,480,180,70,(139,69,19),(160,82,45))
            self.quit_hover = self.draw_intro_button("QUIT", 510,480,180,70,(200,0,0),(255,0,0))

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.start_hover: Game().run()
                    elif self.instr_hover: show_instruction(self.background)
                    elif self.quit_hover: pygame.quit(); sys.exit()
                    elif self.login_hover: auth_window.auth_flow("login")
                    elif self.signup_hover: auth_window.auth_flow("signup")
                    elif self.score_btn: Dashboard().show(self.background)

            pygame.display.update()
            self.clock.tick(60)

                                           #-------------------- AUTHENTICATION WINDOW(Login/Signup screens)(MUNIA) ---------------
class AuthWindow:
    def __init__(self, bg):
        self.bg = bg
        self.ui = UI()

    def auth_flow(self, mode): #mode=login/signup
        global user_data, current_user

        # Fields
        fields = ["Username", "Email", "Password", "Phone"] if mode == "signup" else ["Email", "Password"]
        data = {f: "" for f in fields} #field onujayi input store
        active = None
        error = ""
        box_rects = {}
        running = True

        while running:
            screen.blit(self.bg.pause_bg, (0, 0))

            # Panel
            panel = pygame.Surface((460, 480), pygame.SRCALPHA)
            panel.fill((0, 0, 0, 220))
            screen.blit(panel, (170, 70))

            title = "SIGN UP" if mode == "signup" else "LOGIN"
            screen.blit(INSTR_FONT.render(title, True, (0, 255, 255)), (330, 90))

            # Input fields
            for i, field in enumerate(fields):
                y = 150 + i * 65  #box niche sajano
                color = (255, 255, 0) if field == active else (255, 255, 255)
                screen.blit(UI_FONT.render(field, True, color), (220, y))

                box = pygame.Rect(220, y + 28, 300, 40)
                box_rects[field] = box
                pygame.draw.rect(screen, color, box, 2, border_radius=5)

                show_text = "*" * len(data[field]) if "Password" in field else data[field]
                screen.blit(UI_FONT.render(show_text, True, (255, 255, 255)), (230, y + 36))

    # SUBMIT BUTTON
            if self.ui.draw_fixed_button(
                "SUBMIT",
                300, # bam theke dane shora
                150 + len(fields) * 65 + 10, #autometic niche boshbe binput box er
                140, #width
                45,  #height
                (0, 150, 0), #rgb
                (0, 255, 0)
            ):
                if mode == "signup":
                    uname = data["Username"]
                    if not uname:
                        error = "Username required"
                    elif uname in user_data:
                        error = "Username already exists"
                    else:
                        user_data[uname] = {
                            "email": data["Email"],
                            "password": data["Password"],
                            "phone": data["Phone"],
                            "score": 0
                        }
                        current_user = uname
                        save_data(user_data)
                        return   

                else:  # LOGIN
                    found = False
                    for uname, info in user_data.items():
                        if info["email"] == data["Email"] and info["password"] == data["Password"]:
                            current_user = uname
                            save_data(user_data)
                            found = True
                            return   
                    if not found:
                        error = "Wrong Email or Password"

     # BACK BUTTON 
            if self.ui.draw_fixed_button(
                "BACK",
                300,
                150 + len(fields) * 65 + 70,
                140,
                45,
                (200, 0, 0),
                (255, 0, 0)
            ):
                return   

            #  close Events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.MOUSEBUTTONDOWN:
                    for field, rect in box_rects.items():
                        if rect.collidepoint(event.pos):
                            active = field

                if event.type == pygame.KEYDOWN and active:
                    if event.key == pygame.K_BACKSPACE:
                        data[active] = data[active][:-1]
                    elif event.key == pygame.K_TAB:
                        active = fields[(fields.index(active) + 1) % len(fields)]
                    else:
                        if len(data[active]) < 20:
                            data[active] += event.unicode

            # Error show
            if error:
                screen.blit(UI_FONT.render(error, True, (255, 0, 0)), (260, 440))

            pygame.display.update()
            clock.tick(60)



                                              #-----------------------Instruction page (MUNIA)------------------
def show_instruction(bg):
    ui = UI()
    slide_y = -40 #panel slide

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        screen.blit(bg.pause_bg, (0, 0))

        # Slide animation(upr theke niche asha)
        if slide_y < 60:
            slide_y += 4

        # Main panel
        panel = pygame.Surface((620, 420), pygame.SRCALPHA)
        panel.fill((15, 18, 25, 220))
        screen.blit(panel, (90, slide_y))

        pygame.draw.rect(
            screen,
            (90, 180, 255),
            (90, slide_y, 620, 420),
            2,
            border_radius=0
        )
    
        title = INSTR_FONT.render("HOW TO PLAY", True, (90, 180, 255))
        screen.blit(title, (310, slide_y + 20))

        # Instructions 
        tips = [
            ("← →", "Move your car"),
            ("^", "Pause the game"),
            ("+10", "Points per overtake"),
            ("X", "Crash ends the run"),
            ("▲", "Speed increases over time"),
        ]

        for i, (key, text) in enumerate(tips):
            y = slide_y + 105 + i * 48   # spacing reduced

            pygame.draw.circle(screen, (90, 180, 255), (145, y + 12), 7)#bullet,radius
            screen.blit(UI_FONT.render(key, True, (255,255,255)), (170, y))
            screen.blit(UI_FONT.render(text, True, (210,210,210)), (250, y))

        # Colorful back button
        if ui.draw_fixed_button(
            "BACK TO MENU",
            330, slide_y + 335,   # closer to last line
            200, 50,
            (200, 0, 0), (255, 0, 0)       # hover 
        ):
            return

        pygame.display.update()
        clock.tick(60)


# ---------------- Run Game ----------------
if __name__ == "__main__":
    intro = IntroPage()
    intro.intro_loop()