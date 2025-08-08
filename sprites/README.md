# Game Sprites Directory

This directory contains all sprite images for the game. The game will automatically use these images when they're present, and fall back to colored rectangles when they're not.

## Directory Structure

```
sprites/
├── sprites.json           # Configuration file (optional)
├── player/
│   ├── player.png        # Player idle sprite (16x16 recommended)
│   ├── player_walk_1.png # Walking animation frame 1 (16x16)
│   └── player_walk_2.png # Walking animation frame 2 (16x16)
├── furniture/
│   ├── desk.png          # Office desk sprite
│   ├── chair.png         # Office chair sprite
│   ├── reception.png     # Reception desk sprite
│   ├── water_cooler.png  # Water cooler sprite
│   ├── plant.png         # Plant sprite
│   ├── meeting_table.png # Meeting table sprite
│   └── filing_cabinet.png # Filing cabinet sprite
└── tiles/
    ├── wall.png          # Wall tile sprite
    └── floor_tile.png    # Floor tile sprite (optional)
```

## How to Add Your Own Art

1. **Create PNG files** in the appropriate directories
2. **Recommended sizes**:
   - Player: 16x16 pixels
   - Desk: 80x40 pixels
   - Chair: 20x20 pixels
   - Reception: 120x60 pixels
   - Water cooler: 30x30 pixels
   - Plant: 20x20 pixels
   - Meeting table: 100x60 pixels
   - Filing cabinet: 40x30 pixels

3. **The game will automatically**:
   - Use your PNG files when present
   - Fall back to colored rectangles when files are missing
   - Scale sprites to fit the expected sizes

## Configuration

Edit `sprites.json` to:
- Change file paths
- Add new sprite types
- Organize files differently

## Animation System

The player character supports 2-frame walking animation:
- **player.png**: Idle/standing sprite (shown when not moving)
- **player_walk_1.png**: Walking frame 1 
- **player_walk_2.png**: Walking frame 2

Animation automatically plays when moving (0.3 seconds per frame) and stops when idle.

## Tips

- Use pixel art style for best results
- Keep file sizes reasonable (under 1KB each)
- PNG format with transparency support
- For animations, ensure all frames are the same size (16x16 for player)
- Test in-game to ensure proper scaling and animation timing