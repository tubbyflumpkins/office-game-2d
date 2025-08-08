import pygame
import sys
from game import Game

def main():
    pygame.init()
    
    # Game resolution (internal rendering resolution for close camera view)
    GAME_WIDTH = 400
    GAME_HEIGHT = 300
    
    # Window resolution (actual window size - can be resized)
    WINDOW_WIDTH = 800  # 2x scale
    WINDOW_HEIGHT = 600  # 2x scale
    FPS = 60
    
    # Create window (resizable)
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Office Game")
    clock = pygame.time.Clock()
    
    # Create a surface for the game at the internal resolution
    game_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
    
    game = Game(game_surface, GAME_WIDTH, GAME_HEIGHT)
    
    def calculate_scale_and_offset(window_size, game_size):
        """Calculate scale and offset to center the game view in the window"""
        window_w, window_h = window_size
        game_w, game_h = game_size
        
        # Calculate scale maintaining aspect ratio
        scale_x = window_w / game_w
        scale_y = window_h / game_h
        scale = min(scale_x, scale_y)  # Use smaller scale to fit both dimensions
        
        # Calculate scaled dimensions
        scaled_w = int(game_w * scale)
        scaled_h = int(game_h * scale)
        
        # Calculate offset to center the game view
        offset_x = (window_w - scaled_w) // 2
        offset_y = (window_h - scaled_h) // 2
        
        return scale, (scaled_w, scaled_h), (offset_x, offset_y)
    
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                # Handle window resize
                screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            else:
                # Calculate current scale and offset for coordinate transformation
                current_window_size = screen.get_size()
                scale, scaled_size, offset = calculate_scale_and_offset(current_window_size, (GAME_WIDTH, GAME_HEIGHT))
                game.handle_event(event, scale, offset)
        
        # Update game logic
        game.update(dt)
        
        # Render game to internal surface
        game.render()
        
        # Scale and blit to actual window
        current_window_size = screen.get_size()
        scale, scaled_size, offset = calculate_scale_and_offset(current_window_size, (GAME_WIDTH, GAME_HEIGHT))
        
        # Clear screen with black
        screen.fill((0, 0, 0))
        
        # Scale the game surface and blit to window
        if scale > 0:
            scaled_surface = pygame.transform.scale(game_surface, scaled_size)
            screen.blit(scaled_surface, offset)
        
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()