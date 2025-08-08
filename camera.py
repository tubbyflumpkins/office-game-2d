class Camera:
    def __init__(self, screen_width, screen_height, world_width, world_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.world_width = world_width
        self.world_height = world_height
        
        # Camera position
        self.x = 0
        self.y = 0
        
        # Smooth following parameters - increased for smaller screen and closer view
        self.follow_speed = 12.0  # Increased for more responsive following with smaller viewport
    
    def follow_player(self, player, dt):
        # Target camera position (center player on screen, accounting for player size)
        target_x = player.x + player.width // 2 - self.screen_width // 2
        target_y = player.y + player.height // 2 - self.screen_height // 2
        
        # Smooth camera movement
        self.x += (target_x - self.x) * self.follow_speed * dt
        self.y += (target_y - self.y) * self.follow_speed * dt
        
        # Clamp camera to world boundaries
        self.x = max(0, min(self.x, self.world_width - self.screen_width))
        self.y = max(0, min(self.y, self.world_height - self.screen_height))
    
    def move(self, dx, dy):
        """Move camera by specified amounts"""
        self.x += dx
        self.y += dy
        
        # Clamp camera to world boundaries
        self.x = max(0, min(self.x, self.world_width - self.screen_width))
        self.y = max(0, min(self.y, self.world_height - self.screen_height))
    
    def get_offset(self):
        return int(self.x), int(self.y)