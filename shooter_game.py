#Create your own shooter
import pygame
import random
import time
pygame.init()

WIDTH = 800
HEIGHT = 600
FPS = 60

IMG_BACKGROUND= 'galaxy.jpg'
IMG_PLAYER = 'spaceship.png'
IMG_ENEMY = 'alien.png'
IMG_BULLET = 'bullet.png'
PLAYER_WIDTH = 80
PLAYER_HEIGHT = 80
ENEMY_WIDTH = 70
ENEMY_HEIGHT = 70

SOUND_SHOOT = pygame.mixer.Sound('laser.wav')
SOUND_EXPLOSION = pygame.mixer.Sound('explosion01.mp3')
window = pygame.display.set_mode((WIDTH, HEIGHT))
background = pygame.transform.scale(pygame.image.load(IMG_BACKGROUND), (WIDTH+280,HEIGHT))
clock = pygame.time.Clock()
running = True
lost = 0
score = 0
goal = 100

class BaseSprite(pygame.sprite.Sprite):
    def __init__(self, img, x, y, width, height, speed):
        super().__init__()
        self.image  = pygame.transform.scale(pygame.image.load(img), (width, height))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed = speed
    def reset (self):
        window.blit(self.image, (self.rect.x, self.rect.y))

class Player(BaseSprite):
    def __init__(self, img , x , y, width, height, speed):
        super().__init__( img,x,y,width,height,speed)
        self.last_shot_time = 0 # Stores the time( in milliseconds) when play fire a bullet(reload)
        self.shoot_delay = 150  #Delay between 2 shots, in milliseconds(0.35 secs)
        self.max_health = 100
        self.health = 100  
        
    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_d] and self.rect.x < WIDTH - 80:
            self.rect.x += self.speed
        if keys[pygame.K_a] and self.rect.x > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_s] and self.rect.y < HEIGHT - 80:
            self.rect.y += self.speed
        if keys[pygame.K_w] and self.rect.y > 0:
            self.rect.y -= self.speed

        if keys[pygame.K_SPACE]:
            current_time = pygame.time.get_ticks()
            if current_time - self.last_shot_time >= self.shoot_delay:
                self.fire()
                self.last_shot_time = current_time

    def fire(self):
        SOUND_SHOOT.play()
        bullet = Bullet(IMG_BULLET, self.rect.centerx, self.rect.top, 10, 50, -17)
        bullet_group.add(bullet)

class Enemy(BaseSprite):
    def update(self):  
        self.rect.y += self.speed
        global lost
        if self.rect.y > HEIGHT:
            self.rect.x = random.randint(0, WIDTH - ENEMY_WIDTH)
            self.rect.y = -50
            lost += 1

class Bullet(BaseSprite):
    def update(self):
        self.rect.y += self.speed
        if self.rect.y < 0:
            self.kill()

def draw_health_bar(surface, x, y, bar_length=350, bar_height=20, health=100, max_health=100):
    fill = (health / max_health) * bar_length
    color = (0,255,0)
    outline_rect = pygame.Rect(x,y,bar_length,bar_height)
    fill_rect = pygame.Rect(x, y, fill, bar_height)
    pygame.draw.rect(surface, color, fill_rect)
    pygame.draw.rect(surface, (255,255,255), outline_rect, 2)


font = pygame.font.Font(None, 36)
font2 = pygame.font.Font(None, 120)
win_text = font2.render('Victory', True, (0,255,255))
lose_text = font2.render("Defeat!", True, (255,0,0))
player = Player(IMG_PLAYER,WIDTH//2,HEIGHT-PLAYER_HEIGHT,80,80,5)
enemy_group = pygame.sprite.Group()
bullet_group = pygame.sprite.Group()


for i in range(5):
    enemy = Enemy(IMG_ENEMY, random.randint(0, WIDTH-80),-80,ENEMY_WIDTH,ENEMY_HEIGHT,random.randint(1, 5))
    enemy.image = pygame.transform.rotate(enemy.image, 180)
    enemy_group.add(enemy)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    player.update()
    enemy_group.update()
    bullet_group.update()

    collides = pygame.sprite.groupcollide(enemy_group, bullet_group, True, True)
    for enemy in collides:
        SOUND_EXPLOSION.play()
        score += 1
        new_enemy = Enemy((IMG_ENEMY), random.randint(80, WIDTH-80), -40, ENEMY_WIDTH, ENEMY_HEIGHT, random.randint(1, 3))
        enemy_group.add(new_enemy)
    if pygame.sprite.spritecollide(player, enemy_group, True, pygame.sprite.collide_mask):
        player.health -= 30
    
    window.blit(background,(0   , 0))

    player.reset()
    enemy_group.draw(window)
    bullet_group.draw(window)

    text = font.render("Score:" + str(score), True, (255,255,255))
    window.blit(text,(10, 20))

    text_missed = font.render("Missed:" + str(lost), True, (255, 255, 255))
    window.blit(text_missed, (10, 50))
    draw_health_bar(window, WIDTH-210, 20, 200, 20, player.health, player.max_health)
    if player.health <= 0 or lost >= 10:
        window.blit(lose_text, (250,250))
        pygame.display.update()
        time.sleep(3)
        running = False

    if score >= goal:
        window.blit(win_text, (250, 250))
        pygame.display.update()
        time.sleep(3)
        running = False
    pygame.display.update()
    

    clock.tick(FPS)

