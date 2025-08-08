import pygame
from sprite_manager import sprite_manager

class Office:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.furniture = []
        self.walls = []
        
        # Create office layout
        self.create_office_layout()
    
    def create_office_layout(self):
        # Office walls (boundaries) - reduced for pixel art scale
        self.wall_thickness = 8  # Reduced from 20 to better match 16px character
        self.door_width = 24  # Width of doorways
        
        # Store wall boundaries for floor rendering (entire interior)
        self.floor_area = pygame.Rect(
            self.wall_thickness, 
            self.wall_thickness, 
            self.width - 2 * self.wall_thickness, 
            self.height - 2 * self.wall_thickness
        )
        
        # Exterior walls
        # Top wall
        self.walls.append(pygame.Rect(0, 0, self.width, self.wall_thickness))
        # Bottom wall  
        self.walls.append(pygame.Rect(0, self.height - self.wall_thickness, self.width, self.wall_thickness))
        # Left wall
        self.walls.append(pygame.Rect(0, 0, self.wall_thickness, self.height))
        # Right wall
        self.walls.append(pygame.Rect(self.width - self.wall_thickness, 0, self.wall_thickness, self.height))
        
        # Interior walls to create rooms (add as furniture for editing)
        # Vertical divider (separates boss office from main area)
        boss_wall_x = 140
        self.walls.append(pygame.Rect(boss_wall_x, self.wall_thickness, self.wall_thickness, 120))  # Top part (fixed exterior wall)
        self.walls.append(pygame.Rect(boss_wall_x, self.wall_thickness + 120 + self.door_width, self.wall_thickness, 
                                     self.height - self.wall_thickness - 120 - self.door_width - self.wall_thickness))  # Bottom part (fixed exterior wall)
        
        # Add interior dividers as editable furniture
        # Vertical dividers for cubicles
        self.furniture.append({'rect': pygame.Rect(220, 32, 8, 60), 'color': (160, 160, 160), 'type': 'divider'})
        self.furniture.append({'rect': pygame.Rect(280, 32, 8, 60), 'color': (160, 160, 160), 'type': 'divider'})
        
        # Horizontal divider for cubicles  
        self.furniture.append({'rect': pygame.Rect(168, 72, 100, 8), 'color': (160, 160, 160), 'type': 'divider'})
        
        # Main break room wall (editable)
        break_room_y = 200
        self.furniture.append({'rect': pygame.Rect(boss_wall_x + self.wall_thickness, break_room_y, 100, self.wall_thickness), 'color': (160, 160, 160), 'type': 'wall'})  # Left part
        self.furniture.append({'rect': pygame.Rect(boss_wall_x + self.wall_thickness + 100 + self.door_width, break_room_y, 
                                     self.width - boss_wall_x - self.wall_thickness - 100 - self.door_width - self.wall_thickness, self.wall_thickness), 'color': (160, 160, 160), 'type': 'wall'})  # Right part
        
        # Room-specific furniture layouts
        margin = self.wall_thickness + 4
        
        # ===== BOSS'S OFFICE (Left side) =====
        boss_office_width = boss_wall_x - self.wall_thickness
        
        # Boss's large executive desk
        boss_desk_width, boss_desk_height = 48, 24  # Bigger than regular desks
        boss_desk_x = margin + 20
        boss_desk_y = margin + 30
        self.furniture.append({'rect': pygame.Rect(boss_desk_x, boss_desk_y, boss_desk_width, boss_desk_height), 
                              'color': (139, 69, 19), 'type': 'desk'})
        
        # Boss's chair
        chair_size = 14  # Slightly bigger chair
        self.furniture.append({'rect': pygame.Rect(boss_desk_x - 16, boss_desk_y + 6, chair_size, chair_size), 
                              'color': (101, 67, 33), 'type': 'chair'})
        
        # Boss office filing cabinet
        self.furniture.append({'rect': pygame.Rect(margin + 8, boss_desk_y + 60, 24, 20), 
                              'color': (105, 105, 105), 'type': 'filing_cabinet'})
        
        # Boss office plant
        plant_size = 12
        self.furniture.append({'rect': pygame.Rect(boss_office_width - 20, margin + 8, plant_size, plant_size), 
                              'color': (34, 139, 34), 'type': 'plant'})
        
        # ===== BREAK ROOM (Bottom right) =====
        break_room_x_start = boss_wall_x + self.wall_thickness + margin
        break_room_y_start = break_room_y + self.wall_thickness + margin
        
        # Break room table
        break_table_width, break_table_height = 40, 24
        break_table_x = break_room_x_start + 30
        break_table_y = break_room_y_start + 20
        self.furniture.append({'rect': pygame.Rect(break_table_x, break_table_y, break_table_width, break_table_height), 
                              'color': (139, 69, 19), 'type': 'meeting_table'})
        
        # Break room chairs around table
        small_chair = 12
        self.furniture.append({'rect': pygame.Rect(break_table_x - 14, break_table_y + 2, small_chair, small_chair), 
                              'color': (101, 67, 33), 'type': 'chair'})
        self.furniture.append({'rect': pygame.Rect(break_table_x - 14, break_table_y + 16, small_chair, small_chair), 
                              'color': (101, 67, 33), 'type': 'chair'})
        self.furniture.append({'rect': pygame.Rect(break_table_x + break_table_width + 2, break_table_y + 2, small_chair, small_chair), 
                              'color': (101, 67, 33), 'type': 'chair'})
        self.furniture.append({'rect': pygame.Rect(break_table_x + break_table_width + 2, break_table_y + 16, small_chair, small_chair), 
                              'color': (101, 67, 33), 'type': 'chair'})
        
        # Water cooler in break room
        self.furniture.append({'rect': pygame.Rect(break_room_x_start + 8, break_room_y_start + 8, 16, 20), 
                              'color': (70, 130, 180), 'type': 'water_cooler'})
        
        # ===== CUBICLE AREA (Top right) =====
        cubicle_x_start = boss_wall_x + self.wall_thickness + margin
        cubicle_y_start = margin
        
        # Cubicle dividers
        # Vertical dividers
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 60, cubicle_y_start + 20, 8, 60), 
                              'color': (160, 160, 160), 'type': 'divider'})  # Divider wall
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 120, cubicle_y_start + 20, 8, 60), 
                              'color': (160, 160, 160), 'type': 'divider'})  # Divider wall
        
        # Horizontal divider
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 8, cubicle_y_start + 60, 100, 8), 
                              'color': (160, 160, 160), 'type': 'divider'})  # Divider wall
        
        # Cubicle desks (smaller desks in cubicles)
        cube_desk_width, cube_desk_height = 24, 16
        
        # Top row cubicles
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 8, cubicle_y_start + 20, cube_desk_width, cube_desk_height), 
                              'color': (139, 69, 19), 'type': 'desk'})
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 68, cubicle_y_start + 20, cube_desk_width, cube_desk_height), 
                              'color': (139, 69, 19), 'type': 'desk'})
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 128, cubicle_y_start + 20, cube_desk_width, cube_desk_height), 
                              'color': (139, 69, 19), 'type': 'desk'})
        
        # Bottom row cubicles
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 8, cubicle_y_start + 68, cube_desk_width, cube_desk_height), 
                              'color': (139, 69, 19), 'type': 'desk'})
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 68, cubicle_y_start + 68, cube_desk_width, cube_desk_height), 
                              'color': (139, 69, 19), 'type': 'desk'})
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 128, cubicle_y_start + 68, cube_desk_width, cube_desk_height), 
                              'color': (139, 69, 19), 'type': 'desk'})
        
        # Cubicle chairs
        cube_chair_size = 10
        # Top row chairs
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 14, cubicle_y_start + 8, cube_chair_size, cube_chair_size), 
                              'color': (101, 67, 33), 'type': 'chair'})
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 74, cubicle_y_start + 8, cube_chair_size, cube_chair_size), 
                              'color': (101, 67, 33), 'type': 'chair'})
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 134, cubicle_y_start + 8, cube_chair_size, cube_chair_size), 
                              'color': (101, 67, 33), 'type': 'chair'})
        
        # Bottom row chairs
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 14, cubicle_y_start + 84, cube_chair_size, cube_chair_size), 
                              'color': (101, 67, 33), 'type': 'chair'})
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 74, cubicle_y_start + 84, cube_chair_size, cube_chair_size), 
                              'color': (101, 67, 33), 'type': 'chair'})
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 134, cubicle_y_start + 84, cube_chair_size, cube_chair_size), 
                              'color': (101, 67, 33), 'type': 'chair'})
        
        # Reception desk in main area (by entrance)
        self.furniture.append({'rect': pygame.Rect(cubicle_x_start + 8, cubicle_y_start + 130, 48, 20), 
                              'color': (160, 82, 45), 'type': 'reception'})
    
    def check_collision(self, player_rect):
        # Check collision with walls
        for wall in self.walls:
            if player_rect.colliderect(wall):
                return True
        
        # Check collision with furniture
        for item in self.furniture:
            if player_rect.colliderect(item['rect']):
                return True
        
        return False
    
    def draw_tiled_floor(self, screen, camera_x, camera_y):
        # Tile settings - reduced for pixel art scale
        tile_size = 16  # Reduced from 32 to better match 16px character
        grout_size = 1  # Reduced grout size
        
        # Colors
        tile_color = (173, 216, 230)  # Light blue
        grout_color = (100, 149, 237)  # Darker blue
        wall_color = (128, 128, 128)  # Gray for wall areas
        
        # Fill screen with wall color first (areas outside office interior)
        screen.fill(wall_color)
        
        # Calculate which tiles are visible on screen
        screen_width = screen.get_width()
        screen_height = screen.get_height()
        
        # Calculate the interior floor area boundaries in tile coordinates
        floor_start_x = int(self.floor_area.left // tile_size)
        floor_start_y = int(self.floor_area.top // tile_size)
        floor_end_x = int((self.floor_area.right - 1) // tile_size) + 1
        floor_end_y = int((self.floor_area.bottom - 1) // tile_size) + 1
        
        # Only draw floor tiles within the interior area
        # First fill the interior with grout color
        interior_screen_rect = pygame.Rect(
            self.floor_area.left - camera_x,
            self.floor_area.top - camera_y,
            self.floor_area.width,
            self.floor_area.height
        )
        
        # Clip the interior rect to screen bounds for performance
        clipped_rect = interior_screen_rect.clip(pygame.Rect(0, 0, screen_width, screen_height))
        if clipped_rect.width > 0 and clipped_rect.height > 0:
            pygame.draw.rect(screen, grout_color, clipped_rect)
        
        # Start and end tile positions based on camera AND floor boundaries
        start_tile_x = max(int(camera_x // tile_size), floor_start_x)
        start_tile_y = max(int(camera_y // tile_size), floor_start_y)
        end_tile_x = min(int((camera_x + screen_width) // tile_size) + 2, floor_end_x)
        end_tile_y = min(int((camera_y + screen_height) // tile_size) + 2, floor_end_y)
        
        # Draw tiles only within the floor area
        for tile_y in range(start_tile_y, end_tile_y):
            for tile_x in range(start_tile_x, end_tile_x):
                # Calculate world position of tile
                world_x = tile_x * tile_size
                world_y = tile_y * tile_size
                
                # Only draw tiles that are within the floor area
                if (world_x >= self.floor_area.left and world_x < self.floor_area.right and
                    world_y >= self.floor_area.top and world_y < self.floor_area.bottom):
                    
                    # Convert to screen position
                    screen_x = world_x - camera_x
                    screen_y = world_y - camera_y
                    
                    # Draw tile (slightly smaller than tile_size to show grout)
                    tile_rect = pygame.Rect(
                        screen_x + grout_size, 
                        screen_y + grout_size, 
                        tile_size - grout_size, 
                        tile_size - grout_size
                    )
                    
                    # Only draw if tile is visible on screen
                    if (tile_rect.right >= 0 and tile_rect.left <= screen_width and 
                        tile_rect.bottom >= 0 and tile_rect.top <= screen_height):
                        pygame.draw.rect(screen, tile_color, tile_rect)
    
    def render(self, screen, camera_x, camera_y):
        # Draw tiled floor with light blue tiles and darker blue grout
        self.draw_tiled_floor(screen, camera_x, camera_y)
        
        # Draw walls using grain line system (like dark dividers)
        for wall in self.walls:
            screen_x = int(wall.x - camera_x)
            screen_y = int(wall.y - camera_y)
            
            # Only draw if wall is visible on screen
            if (screen_x + wall.width >= 0 and screen_x <= screen.get_width() and 
                screen_y + wall.height >= 0 and screen_y <= screen.get_height()):
                
                # Draw walls as dark grain lines
                self.draw_grain_line(screen, screen_x, screen_y, wall.width, wall.height,
                                   base_color=(100, 100, 100), grain_color=(60, 60, 60))  # Dark gray
        
        # Draw furniture
        for item in self.furniture:
            screen_x = int(item['rect'].x - camera_x)
            screen_y = int(item['rect'].y - camera_y)
            
            # Only draw if on screen
            if (screen_x + item['rect'].width >= 0 and screen_x <= screen.get_width() and 
                screen_y + item['rect'].height >= 0 and screen_y <= screen.get_height()):
                
                # Special rendering for dividers and walls - draw as grain lines
                if item['type'] == 'divider':
                    self.draw_grain_line(screen, screen_x, screen_y, item['rect'].width, item['rect'].height, 
                                       base_color=(180, 180, 180), grain_color=(120, 120, 120))  # Light gray
                elif item['type'] == 'wall':
                    self.draw_grain_line(screen, screen_x, screen_y, item['rect'].width, item['rect'].height,
                                       base_color=(100, 100, 100), grain_color=(60, 60, 60))  # Dark gray
                else:
                    # Use sprite manager to render furniture (falls back to rectangle if no sprite file)
                    sprite_manager.render_sprite(screen, item['type'], screen_x, screen_y, 
                                               (item['rect'].width, item['rect'].height))
    
    def draw_grain_line(self, screen, x, y, width, height, base_color, grain_color):
        """Draw a grain line pattern with specified colors"""
        # Fill base color first
        pygame.draw.rect(screen, base_color, (x, y, width, height))
        
        # Draw grain lines
        if width > height:  # Horizontal divider/wall
            # Draw horizontal grain lines
            for i in range(0, width, 4):
                line_x = x + i
                if i % 8 == 0:  # Longer lines every 8 pixels
                    pygame.draw.line(screen, grain_color, (line_x, y + 1), (line_x, y + height - 2), 1)
                else:  # Shorter lines
                    pygame.draw.line(screen, grain_color, (line_x, y + 2), (line_x, y + height - 3), 1)
        else:  # Vertical divider/wall
            # Draw vertical grain lines
            for i in range(0, height, 4):
                line_y = y + i
                if i % 8 == 0:  # Longer lines every 8 pixels
                    pygame.draw.line(screen, grain_color, (x + 1, line_y), (x + width - 2, line_y), 1)
                else:  # Shorter lines
                    pygame.draw.line(screen, grain_color, (x + 2, line_y), (x + width - 3, line_y), 1)
    
    def check_collision(self, player_rect):
        # Check collision with walls
        for wall in self.walls:
            if player_rect.colliderect(wall):
                return True
        
        # Check collision with furniture
        for item in self.furniture:
            if player_rect.colliderect(item['rect']):
                return True
                
        return False