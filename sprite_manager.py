import pygame
import os
import json
from typing import Dict, Tuple, Optional

class SpriteManager:
    def __init__(self):
        self.sprites: Dict[str, pygame.Surface] = {}
        self.sprite_config = {}
        self.sprites_directory = "sprites"
        
        # Load configuration if it exists
        self.load_config()
        
        # Fallback colors for when sprites don't exist
        self.fallback_colors = {
            'player': (50, 150, 255),
            'player_walk_1': (50, 150, 255),
            'player_walk_2': (70, 170, 255),  # Slightly different shade for animation
            'desk': (139, 69, 19),
            'chair': (101, 67, 33),
            'reception': (160, 82, 45),
            'water_cooler': (70, 130, 180),
            'plant': (34, 139, 34),
            'meeting_table': (139, 69, 19),
            'filing_cabinet': (105, 105, 105),
            'divider': (160, 160, 160),  # Light gray for cubicle dividers
            'wall': (128, 128, 128)
        }
        
        # Default sizes for fallback rectangles - updated for pixel art scale
        self.fallback_sizes = {
            'player': (16, 16),
            'player_walk_1': (16, 16),
            'player_walk_2': (16, 16),
            'desk': (32, 16),      # Scaled down from (80, 40)
            'chair': (12, 12),     # Scaled down from (20, 20)
            'reception': (48, 24), # Scaled down from (120, 60)
            'water_cooler': (16, 20), # Taller than player (16x16)
            'plant': (12, 12),     # Scaled down from (20, 20)
            'meeting_table': (40, 24), # Scaled down from (100, 60)
            'filing_cabinet': (20, 16), # Scaled down from (40, 30)
            'divider': (8, 60),    # Variable size for cubicle dividers
            'wall': (8, 8)         # Scaled down from (20, 20)
        }
    
    def load_config(self):
        """Load sprite configuration from JSON file"""
        config_path = os.path.join(self.sprites_directory, "sprites.json")
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    self.sprite_config = json.load(f)
            except Exception as e:
                print(f"Warning: Could not load sprite config: {e}")
                self.sprite_config = {}
    
    def get_sprite_path(self, sprite_name: str) -> Optional[str]:
        """Get the file path for a sprite, checking config first"""
        if sprite_name in self.sprite_config:
            return os.path.join(self.sprites_directory, self.sprite_config[sprite_name])
        
        # Default paths
        default_paths = {
            'player': 'player/player.png',
            'player_walk_1': 'player/player_walk_1.png',
            'player_walk_2': 'player/player_walk_2.png',
            'desk': 'furniture/desk.png',
            'chair': 'furniture/chair.png',
            'reception': 'furniture/reception.png',
            'water_cooler': 'furniture/water_cooler.png',
            'plant': 'furniture/plant.png',
            'meeting_table': 'furniture/meeting_table.png',
            'filing_cabinet': 'furniture/filing_cabinet.png',
            'divider': 'furniture/divider.png',
            'wall': 'tiles/wall.png'
        }
        
        if sprite_name in default_paths:
            return os.path.join(self.sprites_directory, default_paths[sprite_name])
        
        return None
    
    def load_sprite(self, sprite_name: str) -> Optional[pygame.Surface]:
        """Load a sprite from file, return None if file doesn't exist"""
        sprite_path = self.get_sprite_path(sprite_name)
        
        if not sprite_path or not os.path.exists(sprite_path):
            return None
        
        try:
            sprite = pygame.image.load(sprite_path).convert_alpha()
            return sprite
        except Exception as e:
            print(f"Warning: Could not load sprite {sprite_path}: {e}")
            return None
    
    def get_sprite(self, sprite_name: str) -> pygame.Surface:
        """Get a sprite, loading it if necessary. Returns cached sprite or loads from file."""
        if sprite_name not in self.sprites:
            loaded_sprite = self.load_sprite(sprite_name)
            if loaded_sprite:
                self.sprites[sprite_name] = loaded_sprite
            else:
                # Create fallback rectangle sprite
                self.sprites[sprite_name] = self.create_fallback_sprite(sprite_name)
        
        return self.sprites[sprite_name]
    
    def create_fallback_sprite(self, sprite_name: str) -> pygame.Surface:
        """Create a fallback rectangle sprite when image file doesn't exist"""
        color = self.fallback_colors.get(sprite_name, (128, 128, 128))
        size = self.fallback_sizes.get(sprite_name, (32, 32))
        
        sprite = pygame.Surface(size, pygame.SRCALPHA)
        sprite.fill(color)
        
        # Add border for better visibility
        pygame.draw.rect(sprite, (0, 0, 0), sprite.get_rect(), 1)
        
        return sprite
    
    def render_sprite(self, screen: pygame.Surface, sprite_name: str, x: int, y: int, 
                     custom_size: Optional[Tuple[int, int]] = None, preserve_aspect: bool = True):
        """Render a sprite at the given screen coordinates"""
        sprite = self.get_sprite(sprite_name)
        
        # Only scale if custom_size is provided and different from current size
        if custom_size and sprite.get_size() != custom_size:
            # Check if this is a loaded sprite file (not a fallback rectangle)
            if self.has_sprite_file(sprite_name) and preserve_aspect:
                # For actual sprite files, always preserve their natural size
                # The collision box and sprite don't need to match exactly
                sprite_w, sprite_h = sprite.get_size()
                target_w, target_h = custom_size
                
                # Center the sprite within the collision area
                offset_x = (target_w - sprite_w) // 2
                offset_y = (target_h - sprite_h) // 2
                screen.blit(sprite, (x + offset_x, y + offset_y))
                return
            
            # Only scale fallback rectangles to fit custom size
            sprite = pygame.transform.scale(sprite, custom_size)
        
        screen.blit(sprite, (x, y))
    
    def has_sprite_file(self, sprite_name: str) -> bool:
        """Check if a sprite file exists on disk"""
        sprite_path = self.get_sprite_path(sprite_name)
        return sprite_path and os.path.exists(sprite_path)
    
    def reload_sprites(self):
        """Clear cache and reload all sprites - useful for development"""
        self.sprites.clear()
        self.load_config()

# Global sprite manager instance
sprite_manager = SpriteManager()