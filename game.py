import pygame
from player import Player
from office import Office
from camera import Camera

class Game:
    def __init__(self, screen, screen_width, screen_height):
        self.screen = screen
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # World dimensions (compact office for intimate feel)
        self.world_width = 480  # Further reduced from 640 for smaller office
        self.world_height = 360  # Further reduced from 480 for smaller office
        
        # Initialize game objects
        self.office = Office(self.world_width, self.world_height)
        
        # Create player at center of office
        player_start_x = self.world_width // 2
        player_start_y = self.world_height // 2
        self.player = Player(player_start_x, player_start_y)
        
        # Initialize camera
        self.camera = Camera(screen_width, screen_height, self.world_width, self.world_height)
        
        # Game state
        self.paused = False
        
        # Developer mode
        self.dev_mode = False
        self.edit_world_mode = False
        self.selected_furniture = None
        self.dragging = False
        self.drag_offset_x = 0
        self.drag_offset_y = 0
        
        # Resize mode
        self.resizing = False
        self.resize_handle = None  # Which handle: 'tl', 'tr', 'bl', 'br', 't', 'b', 'l', 'r'
        self.original_rect = None  # Store original rect for resizing
        
        # Palette mode
        self.dragging_from_palette = False
        self.palette_item_type = None
        self.palette_rects = {}  # Store palette item rectangles for click detection
        
        # UI elements
        self.edit_button_rect = None
        self.save_button_rect = None
        
        # Try to load saved world layout
        self.load_world_layout()
    
    def transform_mouse_pos(self, window_pos, scale, offset):
        """Transform mouse position from window coordinates to game coordinates"""
        window_x, window_y = window_pos
        offset_x, offset_y = offset
        
        # Subtract offset and divide by scale
        game_x = (window_x - offset_x) / scale
        game_y = (window_y - offset_y) / scale
        
        return (int(game_x), int(game_y))

    def handle_event(self, event, scale=1.0, offset=(0, 0)):
        # Handle dev mode and other controls
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.paused = not self.paused
            elif event.key == pygame.K_SLASH:  # Forward slash key
                self.dev_mode = not self.dev_mode
                if not self.dev_mode:
                    # Exit all dev modes when leaving dev mode
                    self.edit_world_mode = False
                    self.selected_furniture = None
                    self.dragging = False
        
        # Handle dev mode UI clicks first (using window coordinates)
        if self.dev_mode and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Check palette clicks first (in edit world mode)
            if self.edit_world_mode:
                # Transform window coordinates to game coordinates for palette
                game_pos = self.transform_mouse_pos(event.pos, scale, offset)
                clicked_palette_item = self.get_palette_item_at_pos(game_pos)
                if clicked_palette_item:
                    # Start dragging from palette
                    self.dragging_from_palette = True
                    self.palette_item_type = clicked_palette_item
                    self.selected_furniture = None
                    self.dragging = False
                    self.resizing = False
                    return  # Don't process other events
            
            # Check dev panel clicks (not in edit world mode)
            if not self.edit_world_mode:
                # Transform coordinates for dev panel (which is in window space)
                game_pos = self.transform_mouse_pos(event.pos, scale, offset)
                # Ensure button rectangles are up to date before checking clicks
                self.update_button_rects()
                # Check if click was handled by dev panel
                if self.handle_dev_panel_click(game_pos):
                    return  # Don't process other events if dev panel handled it
        
        # Handle mouse up for palette dragging (global)
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.dragging_from_palette and self.palette_item_type:
                # Create new furniture item at mouse position
                game_pos = self.transform_mouse_pos(event.pos, scale, offset)
                camera_x, camera_y = self.camera.get_offset()
                world_x = game_pos[0] + camera_x
                world_y = game_pos[1] + camera_y
                self.create_furniture_from_palette(world_x, world_y, self.palette_item_type)
                self.dragging_from_palette = False
                self.palette_item_type = None
                return  # Don't process other mouse up events
        
        # Handle world editing events (only if not handled by dev panel)
        if self.edit_world_mode:
            self.handle_world_edit_event(event, scale, offset)
    
    def handle_dev_panel_click(self, pos):
        """Handle clicks on dev panel buttons. Returns True if click was handled."""
        if self.edit_button_rect and self.edit_button_rect.collidepoint(pos):
            self.edit_world_mode = not self.edit_world_mode
            if not self.edit_world_mode:
                self.selected_furniture = None
                self.dragging = False
                self.resizing = False
                self.resize_handle = None
                self.original_rect = None
                self.dragging_from_palette = False
                self.palette_item_type = None
            return True  # Click was handled
        
        if self.save_button_rect and self.save_button_rect.collidepoint(pos):
            self.save_world_layout()
            # Auto-exit dev mode after saving
            self.dev_mode = False
            self.edit_world_mode = False
            self.selected_furniture = None
            self.dragging = False
            self.resizing = False
            self.resize_handle = None
            self.original_rect = None
            self.dragging_from_palette = False
            self.palette_item_type = None
            return True  # Click was handled
            
        return False  # Click was not handled
    
    def handle_world_edit_event(self, event, scale, offset):
        """Handle events when in world edit mode"""
        camera_x, camera_y = self.camera.get_offset()
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                # Transform mouse coordinates from window to game space
                game_pos = self.transform_mouse_pos(event.pos, scale, offset)
                # Convert screen coordinates to world coordinates for world interaction
                world_x = game_pos[0] + camera_x
                world_y = game_pos[1] + camera_y
                
                # First check if we're clicking on a resize handle of selected wall/divider
                if (self.selected_furniture and 
                    self.selected_furniture['type'] in ['wall', 'divider']):
                    
                    resize_handle = self.get_resize_handle_at_pos(world_x, world_y, self.selected_furniture['rect'])
                    if resize_handle:
                        # Start resizing
                        self.resizing = True
                        self.resize_handle = resize_handle
                        self.original_rect = self.selected_furniture['rect'].copy()
                        self.dragging = False
                        return
                
                # If not clicking on resize handle, check if clicking on furniture
                clicked_furniture = self.get_furniture_at_position(world_x, world_y)
                if clicked_furniture:
                    self.selected_furniture = clicked_furniture
                    self.dragging = True
                    self.resizing = False
                    # Calculate offset for smooth dragging
                    self.drag_offset_x = world_x - clicked_furniture['rect'].x
                    self.drag_offset_y = world_y - clicked_furniture['rect'].y
                else:
                    self.selected_furniture = None
                    self.dragging = False
                    self.resizing = False
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:  # Left click release
                self.dragging = False
                self.resizing = False
                self.resize_handle = None
                self.original_rect = None
        
        elif event.type == pygame.MOUSEMOTION:
            # Transform mouse coordinates from window to game space
            game_pos = self.transform_mouse_pos(event.pos, scale, offset)
            # Convert screen coordinates to world coordinates
            world_x = game_pos[0] + camera_x
            world_y = game_pos[1] + camera_y
            
            if self.resizing and self.selected_furniture:
                # Handle resizing
                self.resize_furniture(world_x, world_y)
            elif self.dragging and self.selected_furniture:
                # Handle dragging
                new_x = world_x - self.drag_offset_x
                new_y = world_y - self.drag_offset_y
                self.selected_furniture['rect'].x = new_x
                self.selected_furniture['rect'].y = new_y
    
    def get_furniture_at_position(self, world_x, world_y):
        """Find furniture item at given world coordinates"""
        point = pygame.Rect(world_x, world_y, 1, 1)
        for furniture in self.office.furniture:
            if furniture['rect'].colliderect(point):
                return furniture
        return None
    
    def save_world_layout(self):
        """Save current furniture positions to file"""
        import json
        furniture_data = []
        for furniture in self.office.furniture:
            furniture_data.append({
                'type': furniture['type'],
                'x': furniture['rect'].x,
                'y': furniture['rect'].y,
                'width': furniture['rect'].width,
                'height': furniture['rect'].height,
                'color': furniture['color']
            })
        
        with open('world_layout.json', 'w') as f:
            json.dump(furniture_data, f, indent=2)
        print("World layout saved to world_layout.json")
    
    def load_world_layout(self):
        """Load furniture positions from file if it exists"""
        import json
        import os
        
        if not os.path.exists('world_layout.json'):
            return False
        
        try:
            with open('world_layout.json', 'r') as f:
                furniture_data = json.load(f)
            
            # Clear existing furniture
            self.office.furniture.clear()
            
            # Recreate furniture from saved data
            import pygame
            for item in furniture_data:
                furniture = {
                    'type': item['type'],
                    'rect': pygame.Rect(item['x'], item['y'], item['width'], item['height']),
                    'color': item['color']
                }
                self.office.furniture.append(furniture)
            
            print("World layout loaded from world_layout.json")
            return True
        except Exception as e:
            print(f"Error loading world layout: {e}")
            return False
    
    def update(self, dt):
        if not self.paused:
            # Update player (only if not in dev mode)
            if not self.dev_mode:
                self.player.update(dt, self.office)
                # Update camera to follow player
                self.camera.follow_player(self.player, dt)
            else:
                # In dev mode, handle camera movement with WASD
                self.handle_dev_camera_movement(dt)
    
    def handle_dev_camera_movement(self, dt):
        """Handle camera movement in dev mode using WASD"""
        import pygame
        keys = pygame.key.get_pressed()
        
        # Camera movement speed (pixels per second)
        camera_speed = 300
        
        # Calculate movement
        move_x = 0
        move_y = 0
        
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move_x -= camera_speed * dt
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move_x += camera_speed * dt
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            move_y -= camera_speed * dt
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            move_y += camera_speed * dt
        
        # Apply movement to camera
        if move_x != 0 or move_y != 0:
            self.camera.move(move_x, move_y)
    
    def render(self):
        # Get camera offset
        camera_x, camera_y = self.camera.get_offset()
        
        # Render office (background)
        self.office.render(self.screen, camera_x, camera_y)
        
        # Render player (unless in edit mode)
        if not self.edit_world_mode:
            self.player.render(self.screen, camera_x, camera_y)
        
        # Render edit mode visual feedback
        if self.edit_world_mode:
            self.render_edit_mode_feedback(camera_x, camera_y)
            
            # Render palette drag preview
            if self.dragging_from_palette:
                self.render_palette_drag_preview()
        
        # Render UI elements
        self.render_ui()
    
    def render_edit_mode_feedback(self, camera_x, camera_y):
        """Render visual feedback for edit mode"""
        # Highlight selected furniture
        if self.selected_furniture:
            screen_rect = pygame.Rect(
                self.selected_furniture['rect'].x - camera_x - 2,
                self.selected_furniture['rect'].y - camera_y - 2,
                self.selected_furniture['rect'].width + 4,
                self.selected_furniture['rect'].height + 4
            )
            pygame.draw.rect(self.screen, (255, 255, 0), screen_rect, 3)  # Yellow highlight
            
            # Show resize handles for walls and dividers
            if self.selected_furniture['type'] in ['wall', 'divider']:
                actual_screen_rect = pygame.Rect(
                    self.selected_furniture['rect'].x - camera_x,
                    self.selected_furniture['rect'].y - camera_y,
                    self.selected_furniture['rect'].width,
                    self.selected_furniture['rect'].height
                )
                self.render_resize_handles(actual_screen_rect)
        
        # Show all furniture outlines for easier selection
        for furniture in self.office.furniture:
            screen_rect = pygame.Rect(
                furniture['rect'].x - camera_x,
                furniture['rect'].y - camera_y,
                furniture['rect'].width,
                furniture['rect'].height
            )
            pygame.draw.rect(self.screen, (0, 255, 0), screen_rect, 1)  # Green outlines
    
    def render_resize_handles(self, rect):
        """Render resize handles around a rectangle"""
        handle_size = 6
        handle_color = (255, 0, 0)  # Red handles
        
        # Corner handles
        corners = [
            (rect.left, rect.top),           # Top-left
            (rect.right, rect.top),          # Top-right
            (rect.left, rect.bottom),        # Bottom-left
            (rect.right, rect.bottom)        # Bottom-right
        ]
        
        for corner_x, corner_y in corners:
            handle_rect = pygame.Rect(
                corner_x - handle_size // 2, 
                corner_y - handle_size // 2,
                handle_size, handle_size
            )
            pygame.draw.rect(self.screen, handle_color, handle_rect)
            pygame.draw.rect(self.screen, (255, 255, 255), handle_rect, 1)  # White border
        
        # Side handles
        sides = [
            (rect.centerx, rect.top),        # Top middle
            (rect.centerx, rect.bottom),     # Bottom middle
            (rect.left, rect.centery),       # Left middle
            (rect.right, rect.centery)       # Right middle
        ]
        
        for side_x, side_y in sides:
            handle_rect = pygame.Rect(
                side_x - handle_size // 2,
                side_y - handle_size // 2,
                handle_size, handle_size
            )
            pygame.draw.rect(self.screen, handle_color, handle_rect)
            pygame.draw.rect(self.screen, (255, 255, 255), handle_rect, 1)  # White border
    
    def get_resize_handle_at_pos(self, world_x, world_y, furniture_rect):
        """Check if position is on a resize handle and return which handle"""
        if not furniture_rect:
            return None
            
        handle_size = 6
        tolerance = 3  # Extra pixels for easier clicking
        
        # Define handle positions
        handles = {
            'tl': (furniture_rect.left, furniture_rect.top),           # Top-left
            'tr': (furniture_rect.right, furniture_rect.top),          # Top-right
            'bl': (furniture_rect.left, furniture_rect.bottom),        # Bottom-left
            'br': (furniture_rect.right, furniture_rect.bottom),       # Bottom-right
            't': (furniture_rect.centerx, furniture_rect.top),         # Top middle
            'b': (furniture_rect.centerx, furniture_rect.bottom),      # Bottom middle
            'l': (furniture_rect.left, furniture_rect.centery),        # Left middle
            'r': (furniture_rect.right, furniture_rect.centery)        # Right middle
        }
        
        # Check each handle
        for handle_id, (handle_x, handle_y) in handles.items():
            handle_rect = pygame.Rect(
                handle_x - handle_size // 2 - tolerance,
                handle_y - handle_size // 2 - tolerance,
                handle_size + 2 * tolerance,
                handle_size + 2 * tolerance
            )
            if handle_rect.collidepoint(world_x, world_y):
                return handle_id
        
        return None
    
    def resize_furniture(self, world_x, world_y):
        """Resize the selected furniture based on mouse position and active handle"""
        if not self.selected_furniture or not self.resize_handle or not self.original_rect:
            return
            
        rect = self.selected_furniture['rect']
        handle = self.resize_handle
        
        # Minimum size constraints
        min_size = 8
        
        if handle == 'tl':  # Top-left corner
            new_width = max(min_size, self.original_rect.right - world_x)
            new_height = max(min_size, self.original_rect.bottom - world_y)
            rect.x = self.original_rect.right - new_width
            rect.y = self.original_rect.bottom - new_height
            rect.width = new_width
            rect.height = new_height
        elif handle == 'tr':  # Top-right corner
            rect.width = max(min_size, world_x - self.original_rect.left)
            new_height = max(min_size, self.original_rect.bottom - world_y)
            rect.y = self.original_rect.bottom - new_height
            rect.height = new_height
        elif handle == 'bl':  # Bottom-left corner
            new_width = max(min_size, self.original_rect.right - world_x)
            rect.x = self.original_rect.right - new_width
            rect.width = new_width
            rect.height = max(min_size, world_y - self.original_rect.top)
        elif handle == 'br':  # Bottom-right corner
            rect.width = max(min_size, world_x - self.original_rect.left)
            rect.height = max(min_size, world_y - self.original_rect.top)
        elif handle == 't':  # Top middle
            new_height = max(min_size, self.original_rect.bottom - world_y)
            rect.y = self.original_rect.bottom - new_height
            rect.height = new_height
        elif handle == 'b':  # Bottom middle
            rect.height = max(min_size, world_y - self.original_rect.top)
        elif handle == 'l':  # Left middle
            new_width = max(min_size, self.original_rect.right - world_x)
            rect.x = self.original_rect.right - new_width
            rect.width = new_width
        elif handle == 'r':  # Right middle
            rect.width = max(min_size, world_x - self.original_rect.left)
    
    def get_palette_item_at_pos(self, pos):
        """Check if position is on a palette item and return the item type"""
        for item_type, rect in self.palette_rects.items():
            if rect.collidepoint(pos):
                return item_type
        return None
    
    def create_furniture_from_palette(self, world_x, world_y, furniture_type):
        """Create a new furniture item from palette at specified world coordinates"""
        # Define furniture sizes and colors
        furniture_data = {
            'desk': {'size': (48, 24), 'color': (139, 69, 19)},
            'chair': {'size': (14, 14), 'color': (101, 67, 33)},
            'filing_cabinet': {'size': (24, 20), 'color': (105, 105, 105)},
            'plant': {'size': (12, 12), 'color': (34, 139, 34)},
            'water_cooler': {'size': (16, 20), 'color': (70, 130, 180)},
            'meeting_table': {'size': (40, 24), 'color': (139, 69, 19)},
            'reception': {'size': (48, 20), 'color': (160, 82, 45)},
            'wall': {'size': (60, 8), 'color': (100, 100, 100)},
            'divider': {'size': (60, 8), 'color': (160, 160, 160)}
        }
        
        if furniture_type in furniture_data:
            data = furniture_data[furniture_type]
            # Center the furniture on the mouse position
            furniture_rect = pygame.Rect(
                world_x - data['size'][0] // 2,
                world_y - data['size'][1] // 2,
                data['size'][0],
                data['size'][1]
            )
            
            # Create new furniture item
            new_furniture = {
                'rect': furniture_rect,
                'color': data['color'],
                'type': furniture_type
            }
            
            # Add to office furniture list
            self.office.furniture.append(new_furniture)
            
            # Select the newly created item
            self.selected_furniture = new_furniture
    
    def render_ui(self):
        # Draw simple UI elements
        font = pygame.font.Font(None, 36)
        
        # Show controls
        if self.dev_mode:
            controls_text = font.render("DEV MODE: / to exit", True, (255, 255, 0))
        else:
            controls_text = font.render("WASD/Arrows: Move | ESC: Pause | /: Dev Mode", True, (0, 0, 0))
        self.screen.blit(controls_text, (10, 10))
        
        # Show pause overlay if paused
        if self.paused:
            overlay = pygame.Surface((self.screen_width, self.screen_height))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            pause_text = font.render("PAUSED - Press ESC to continue", True, (255, 255, 255))
            text_rect = pause_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            self.screen.blit(pause_text, text_rect)
        
        # Show dev mode panel (only when not in edit world mode)
        if self.dev_mode and not self.edit_world_mode:
            self.render_dev_panel()
        
        # Show save button when in edit world mode
        if self.edit_world_mode:
            self.render_save_button()
            self.render_furniture_palette()
    
    def update_button_rects(self):
        """Update button rectangle positions"""
        # Panel dimensions
        panel_width = 200
        panel_height = 150
        panel_x = self.screen_width - panel_width - 10
        panel_y = 50
        
        # Edit World button
        button_y = panel_y + 40
        self.edit_button_rect = pygame.Rect(panel_x + 10, button_y, panel_width - 20, 30)
        
        # Save button (only when in edit mode) - positioned in top-left for easy access
        if self.edit_world_mode:
            self.save_button_rect = pygame.Rect(10, 50, 80, 30)
        else:
            self.save_button_rect = None

    def render_dev_panel(self):
        """Render the developer mode panel"""
        # Ensure button rectangles are up to date
        self.update_button_rects()
        
        font = pygame.font.Font(None, 24)
        
        # Semi-transparent background
        panel_width = 200
        panel_height = 150
        panel_x = self.screen_width - panel_width - 10
        panel_y = 50
        
        panel_surface = pygame.Surface((panel_width, panel_height))
        panel_surface.set_alpha(200)
        panel_surface.fill((50, 50, 50))
        self.screen.blit(panel_surface, (panel_x, panel_y))
        
        # Panel border
        pygame.draw.rect(self.screen, (255, 255, 255), (panel_x, panel_y, panel_width, panel_height), 2)
        
        # Title
        title_text = font.render("Developer Panel", True, (255, 255, 255))
        self.screen.blit(title_text, (panel_x + 10, panel_y + 10))
        
        # Edit World button
        button_color = (100, 200, 100) if self.edit_world_mode else (100, 100, 100)
        button_text_color = (0, 0, 0) if self.edit_world_mode else (255, 255, 255)
        
        pygame.draw.rect(self.screen, button_color, self.edit_button_rect)
        pygame.draw.rect(self.screen, (255, 255, 255), self.edit_button_rect, 1)
        
        button_text = font.render("Edit World", True, button_text_color)
        text_rect = button_text.get_rect(center=self.edit_button_rect.center)
        self.screen.blit(button_text, text_rect)
        
        # Save button (only show when in edit mode)
        if self.edit_world_mode and self.save_button_rect:
            pygame.draw.rect(self.screen, (200, 100, 100), self.save_button_rect)
            pygame.draw.rect(self.screen, (255, 255, 255), self.save_button_rect, 1)
            
            save_text = font.render("Save", True, (255, 255, 255))
            text_rect = save_text.get_rect(center=self.save_button_rect.center)
            self.screen.blit(save_text, text_rect)
            
            # Edit mode instructions
            button_y = panel_y + 40
            instruction_text = font.render("Click & drag furniture", True, (255, 255, 255))
            self.screen.blit(instruction_text, (panel_x + 10, button_y + 40))
    
    def render_save_button(self):
        """Render the save button when in edit world mode"""
        font = pygame.font.Font(None, 24)
        
        # Ensure save button rect is updated
        if self.edit_world_mode:
            self.save_button_rect = pygame.Rect(10, 50, 80, 30)
        
        if self.save_button_rect:
            # Draw save button
            pygame.draw.rect(self.screen, (200, 100, 100), self.save_button_rect)
            pygame.draw.rect(self.screen, (255, 255, 255), self.save_button_rect, 1)
            
            save_text = font.render("Save", True, (255, 255, 255))
            text_rect = save_text.get_rect(center=self.save_button_rect.center)
            self.screen.blit(save_text, text_rect)
            
            # Add instructions
            instruction_text = font.render("Click & drag furniture/walls", True, (255, 255, 255))
            self.screen.blit(instruction_text, (10, 90))
    
    def render_furniture_palette(self):
        """Render the furniture palette dock at bottom of screen"""
        # Palette dimensions
        palette_height = 60
        palette_y = self.screen_height - palette_height
        
        # Semi-transparent background
        palette_surface = pygame.Surface((self.screen_width, palette_height))
        palette_surface.set_alpha(220)
        palette_surface.fill((40, 40, 40))
        self.screen.blit(palette_surface, (0, palette_y))
        
        # Border
        pygame.draw.rect(self.screen, (255, 255, 255), (0, palette_y, self.screen_width, palette_height), 2)
        
        # Define available furniture types with their info
        furniture_types = [
            {'type': 'desk', 'size': (48, 24), 'color': (139, 69, 19)},
            {'type': 'chair', 'size': (14, 14), 'color': (101, 67, 33)},
            {'type': 'filing_cabinet', 'size': (24, 20), 'color': (105, 105, 105)},
            {'type': 'plant', 'size': (12, 12), 'color': (34, 139, 34)},
            {'type': 'water_cooler', 'size': (16, 20), 'color': (70, 130, 180)},
            {'type': 'meeting_table', 'size': (40, 24), 'color': (139, 69, 19)},
            {'type': 'reception', 'size': (48, 20), 'color': (160, 82, 45)},
            {'type': 'wall', 'size': (60, 8), 'color': (100, 100, 100)},
            {'type': 'divider', 'size': (60, 8), 'color': (160, 160, 160)}
        ]
        
        # Calculate item spacing
        item_margin = 8
        total_items = len(furniture_types)
        available_width = self.screen_width - (item_margin * 2)
        item_width = min(50, available_width // total_items - item_margin)
        item_height = 40
        
        # Clear previous palette rects
        self.palette_rects = {}
        
        # Draw each furniture type
        font = pygame.font.Font(None, 16)
        for i, furniture in enumerate(furniture_types):
            # Calculate position
            x = item_margin + i * (item_width + item_margin)
            y = palette_y + 10
            
            # Create item rect for click detection
            item_rect = pygame.Rect(x, y, item_width, item_height)
            self.palette_rects[furniture['type']] = item_rect
            
            # Draw item background
            pygame.draw.rect(self.screen, (60, 60, 60), item_rect)
            pygame.draw.rect(self.screen, (200, 200, 200), item_rect, 1)
            
            # Draw miniature furniture representation
            mini_size = (min(furniture['size'][0]//2, 30), min(furniture['size'][1]//2, 15))
            mini_x = x + (item_width - mini_size[0]) // 2
            mini_y = y + 5
            
            # Import sprite manager for rendering
            from sprite_manager import sprite_manager
            
            # Special rendering for walls and dividers
            if furniture['type'] == 'wall':
                # Draw as dark grain lines
                mini_rect = pygame.Rect(mini_x, mini_y, mini_size[0], mini_size[1])
                pygame.draw.rect(self.screen, (100, 100, 100), mini_rect)
                # Simple grain effect
                for j in range(0, mini_rect.width, 3):
                    pygame.draw.line(self.screen, (60, 60, 60), 
                                   (mini_rect.x + j, mini_rect.y + 1), 
                                   (mini_rect.x + j, mini_rect.bottom - 2))
            elif furniture['type'] == 'divider':
                # Draw as light grain lines
                mini_rect = pygame.Rect(mini_x, mini_y, mini_size[0], mini_size[1])
                pygame.draw.rect(self.screen, (180, 180, 180), mini_rect)
                # Simple grain effect
                for j in range(0, mini_rect.width, 3):
                    pygame.draw.line(self.screen, (120, 120, 120), 
                                   (mini_rect.x + j, mini_rect.y + 1), 
                                   (mini_rect.x + j, mini_rect.bottom - 2))
            else:
                # Use sprite manager to render miniature furniture 
                sprite_manager.render_sprite(self.screen, furniture['type'], mini_x, mini_y, mini_size)
            
            # Draw label
            label_text = font.render(furniture['type'].replace('_', ' ').title(), True, (255, 255, 255))
            label_rect = label_text.get_rect(centerx=x + item_width // 2, y=y + item_height - 12)
            self.screen.blit(label_text, label_rect)
    
    def render_palette_drag_preview(self):
        """Render a preview of the palette item being dragged"""
        if not self.palette_item_type:
            return
            
        # Get mouse position
        mouse_pos = pygame.mouse.get_pos()
        
        # Get furniture data
        furniture_data = {
            'desk': {'size': (48, 24), 'color': (139, 69, 19)},
            'chair': {'size': (14, 14), 'color': (101, 67, 33)},
            'filing_cabinet': {'size': (24, 20), 'color': (105, 105, 105)},
            'plant': {'size': (12, 12), 'color': (34, 139, 34)},
            'water_cooler': {'size': (16, 20), 'color': (70, 130, 180)},
            'meeting_table': {'size': (40, 24), 'color': (139, 69, 19)},
            'reception': {'size': (48, 20), 'color': (160, 82, 45)},
            'wall': {'size': (60, 8), 'color': (100, 100, 100)},
            'divider': {'size': (60, 8), 'color': (160, 160, 160)}
        }
        
        if self.palette_item_type in furniture_data:
            data = furniture_data[self.palette_item_type]
            
            # Create preview rectangle centered on mouse
            preview_rect = pygame.Rect(
                mouse_pos[0] - data['size'][0] // 2,
                mouse_pos[1] - data['size'][1] // 2,
                data['size'][0],
                data['size'][1]
            )
            
            # Create semi-transparent surface for preview
            preview_surface = pygame.Surface((data['size'][0], data['size'][1]))
            preview_surface.set_alpha(128)  # Semi-transparent
            
            # Import sprite manager
            from sprite_manager import sprite_manager
            
            # Render preview based on type
            if self.palette_item_type == 'wall':
                # Draw as dark grain lines
                preview_surface.fill((100, 100, 100))
                for j in range(0, data['size'][0], 3):
                    pygame.draw.line(preview_surface, (60, 60, 60), 
                                   (j, 1), (j, data['size'][1] - 2))
            elif self.palette_item_type == 'divider':
                # Draw as light grain lines  
                preview_surface.fill((180, 180, 180))
                for j in range(0, data['size'][0], 3):
                    pygame.draw.line(preview_surface, (120, 120, 120), 
                                   (j, 1), (j, data['size'][1] - 2))
            else:
                # Use sprite manager for regular furniture
                sprite_manager.render_sprite(preview_surface, self.palette_item_type, 0, 0, data['size'])
            
            # Blit the preview surface to the screen
            self.screen.blit(preview_surface, preview_rect.topleft)
            
            # Draw preview outline
            pygame.draw.rect(self.screen, (255, 255, 255), preview_rect, 2)