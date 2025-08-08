#!/usr/bin/env python3

import subprocess
import sys
import os

def check_pygame():
    try:
        import pygame
        print(f"✓ Pygame {pygame.version.ver} found")
        return True
    except ImportError:
        print("✗ Pygame not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pygame>=2.5.0"])
        print("✓ Pygame installed successfully")
        return True

def main():
    print("Office Game Launcher")
    print("=" * 20)
    
    if check_pygame():
        print("Starting game...")
        print("\nControls:")
        print("- WASD or Arrow Keys: Move")
        print("- ESC: Pause/Unpause")
        print("- Close window to exit")
        print()
        
        # Change to game directory and run
        os.chdir(os.path.dirname(os.path.abspath(__file__)))
        subprocess.run([sys.executable, "main.py"])

if __name__ == "__main__":
    main()