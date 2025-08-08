import pygame
from sprite_manager import sprite_manager

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 16
        self.height = 16
        self.speed = 120  # Reduced from 200 to match smaller world scale
        self.color = (50, 150, 255)  # Blue color for player
        
        # Create player rect for collision detection
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
        # Movement state
        self.velocity_x = 0
        self.velocity_y = 0
        
        # Animation state
        self.is_moving = False
        self.animation_timer = 0
        self.animation_frame = 0  # 0 for frame 1, 1 for frame 2
        self.animation_speed = 0.3  # Time in seconds between frames
    
    def handle_input(self):
        keys = pygame.key.get_pressed()
        
        # Reset velocity
        self.velocity_x = 0
        self.velocity_y = 0
        
        # WASD and arrow key movement
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.velocity_y = -self.speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.velocity_y = self.speed
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.velocity_x = -self.speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.velocity_x = self.speed
        
        # Diagonal movement normalization (so diagonal isn't faster)
        if self.velocity_x != 0 and self.velocity_y != 0:
            self.velocity_x *= 0.707  # 1/sqrt(2)
            self.velocity_y *= 0.707
        
        # Update movement state for animation
        self.is_moving = (self.velocity_x != 0 or self.velocity_y != 0)
    
    def update(self, dt, office):
        self.handle_input()
        
        # Update animation
        self.update_animation(dt)
        
        # Store old position for collision checking
        old_x = self.x
        old_y = self.y
        
        # Try moving horizontally first
        self.x += self.velocity_x * dt
        self.rect.x = self.x
        
        # Check horizontal collision
        if office.check_collision(self.rect):
            # Revert horizontal movement if collision detected
            self.x = old_x
            self.rect.x = self.x
        
        # Try moving vertically
        self.y += self.velocity_y * dt
        self.rect.y = self.y
        
        # Check vertical collision
        if office.check_collision(self.rect):
            # Revert vertical movement if collision detected
            self.y = old_y
            self.rect.y = self.y
    
    def update_animation(self, dt):
        """Update walking animation frames"""
        if self.is_moving:
            # Update animation timer
            self.animation_timer += dt
            
            # Switch frames when timer exceeds animation speed
            if self.animation_timer >= self.animation_speed:
                self.animation_frame = 1 - self.animation_frame  # Toggle between 0 and 1
                self.animation_timer = 0
        else:
            # Reset to first frame when not moving
            self.animation_frame = 0
            self.animation_timer = 0
    
    def render(self, screen, camera_x, camera_y):
        # Draw player relative to camera position
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        
        # Only draw if player is on screen
        if -self.width <= screen_x <= screen.get_width() and -self.height <= screen_y <= screen.get_height():
            # Determine which sprite to use based on animation state
            if self.is_moving:
                sprite_name = f'player_walk_{self.animation_frame + 1}'  # player_walk_1 or player_walk_2
            else:
                sprite_name = 'player'  # Idle/standing sprite
            
            # Use sprite manager to render player with animation
            sprite_manager.render_sprite(screen, sprite_name, screen_x, screen_y, (self.width, self.height))