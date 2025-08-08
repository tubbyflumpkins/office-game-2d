# Office Game - Development Documentation

This file contains comprehensive documentation about the 2D top-down office game built with Python and Pygame.

## Project Overview

**Game Type**: 2D top-down pixel art office exploration game  
**Engine**: Python + Pygame  
**Platform**: Cross-platform (intended for Steam distribution)  
**Art Style**: Cute indie pixel graphics with simple geometric shapes  

## Game Features

### Core Gameplay
- **Player Character**: Blue 16x16 pixel character you control
- **Movement**: 8-directional movement with WASD or Arrow keys
- **Speed**: 200 pixels/second with diagonal normalization
- **Collision Detection**: Cannot walk through furniture or walls
- **Camera System**: Smoothly follows player around larger office space
- **Pause System**: Press ESC to pause/unpause game

### Visual Features
- **Tiled Floor**: Light blue tiles (32x32px) with darker blue grout lines (2px)
- **Office Environment**: Desks, chairs, reception desk, water cooler, plants, meeting table, filing cabinets
- **Smart Sprite System**: Automatic fallback from custom art to colored rectangles

## Technical Architecture

### File Structure
```
game_1/
├── main.py              # Game entry point and window setup (800x600, 60 FPS)
├── game.py              # Core game logic and state management
├── player.py            # Player character with movement and rendering
├── office.py            # Office environment with furniture and collision
├── camera.py            # Camera system that follows player
├── sprite_manager.py    # Sprite loading system with fallbacks
├── run_game.py          # Convenient launcher script
├── requirements.txt     # Dependencies (pygame>=2.5.0)
├── sprites/             # Art assets directory
│   ├── sprites.json     # Sprite configuration file
│   ├── README.md        # Art guide for artists
│   ├── player/          # Player sprite directory
│   ├── furniture/       # Furniture sprite directory
│   └── tiles/           # Floor/wall tile directory
└── CLAUDE.md           # This documentation file
```

### Core Classes

#### Game Class (`game.py`)
- **Purpose**: Main game loop and state management
- **World Size**: 1200x800 pixels (larger than screen for scrolling)
- **Responsibilities**: Update logic, render coordination, event handling
- **Features**: Pause system, UI rendering, camera management

#### Player Class (`player.py`)
- **Size**: 16x16 pixels
- **Movement**: WASD/Arrow keys with smooth 8-directional movement
- **Physics**: Collision detection with office furniture and walls
- **Rendering**: Uses sprite system with rectangle fallback

#### Office Class (`office.py`)
- **Layout**: Procedurally created office with various furniture types
- **Collision**: Rectangle-based collision detection for all furniture
- **Rendering**: Tiled floor system + sprite-based furniture rendering
- **Furniture Types**: Desks, chairs, reception desk, water cooler, plants, meeting table, filing cabinets

#### Camera Class (`camera.py`)
- **Type**: Follow camera that smoothly tracks player
- **Speed**: Configurable follow speed (default: 5.0)
- **Boundaries**: Clamped to world boundaries
- **Centering**: Keeps player centered on screen

#### SpriteManager Class (`sprite_manager.py`)
- **Purpose**: Centralized sprite loading and rendering system
- **Fallback System**: Automatically creates colored rectangles when sprite files missing
- **Caching**: Loads and caches sprites for performance
- **Configuration**: JSON-based sprite path configuration
- **Hot-swapping**: Can reload sprites during development

### Art System

#### Smart Sprite System Features
- **Automatic Fallbacks**: Game works with or without art files
- **Hot-swappable Art**: Drop PNG files in sprites/ folder for instant use
- **No Code Changes**: Artists can work independently without touching code
- **Mixed Rendering**: Can use sprites for some objects, rectangles for others
- **Professional Workflow**: Standard game development practice

#### Sprite Configuration
- **Config File**: `sprites/sprites.json` maps object types to file paths
- **Default Paths**: Built-in paths for common sprite locations
- **Flexible**: Easy to reorganize or rename art files

#### Recommended Sprite Sizes
- Player: 16x16 pixels
- Desk: 80x40 pixels  
- Chair: 20x20 pixels
- Reception: 120x60 pixels
- Water cooler: 30x30 pixels
- Plant: 20x20 pixels
- Meeting table: 100x60 pixels
- Filing cabinet: 40x30 pixels

## Installation and Setup

### Dependencies
- Python 3.x
- Pygame 2.5.0+

### Installation Commands
```bash
# Install dependencies
pip3 install pygame

# Or use requirements file
pip3 install -r requirements.txt
```

### Running the Game
```bash
# Using launcher script (recommended)
python3 run_game.py

# Direct execution
python3 main.py
```

## Controls

- **WASD** or **Arrow Keys**: Move character
- **ESC**: Pause/unpause game
- **Close Window**: Exit game

## Development Notes

### Performance Optimizations
- Only renders tiles/objects visible on screen
- Efficient collision detection using pygame.Rect
- Sprite caching to avoid repeated file loads
- 60 FPS target with delta time physics

### Extensibility
- Modular class structure makes adding features easy
- Sprite system ready for animations (future)
- JSON configuration for easy tweaking
- Clear separation between game logic and rendering

### Future Enhancement Ready
- Player interactions with furniture
- NPCs and dialogue system  
- Inventory system
- Quest/objective system
- Sound effects and music
- Multiple office levels/rooms
- Steam integration (achievements, cloud saves)

## Build and Distribution

### For Steam Distribution
The game can be packaged for Steam using PyInstaller:

```bash
# Install PyInstaller
pip install pyinstaller

# Create executable
pyinstaller --onefile --add-data "sprites:sprites" main.py

# Results in dist/main.exe (Windows) or dist/main (Mac/Linux)
```

### Cross-Platform Notes
- Pygame provides cross-platform compatibility
- Game tested on macOS, should work on Windows/Linux
- All file paths use os.path.join for compatibility
- No platform-specific dependencies

## Art Asset Guidelines

### For Artists
1. **File Format**: PNG with transparency support
2. **Pixel Art Style**: Low resolution, crisp pixels work best
3. **Color Palette**: Consider office environment theme
4. **Consistency**: Maintain consistent lighting and perspective
5. **File Organization**: Use provided directory structure

### Art Workflow
1. Create PNG files in appropriate sprites/ subdirectories
2. Game automatically detects and uses new sprites
3. Test in-game to ensure proper scaling and appearance
4. Iterate without needing to restart game (hot-reload ready)

## Known Limitations

- Single-threaded (suitable for simple 2D game)
- Fixed resolution rendering (scales well on modern displays)
- Rectangle-based collision (suitable for office furniture)
- No animation system yet (sprites are static)

## Version History

### Current Version
- Complete sprite system with fallbacks
- Tiled office floor with blue theme
- Smooth camera following
- All core gameplay systems functional
- Ready for custom art integration

This documentation serves as a complete reference for understanding, modifying, and extending the office game.