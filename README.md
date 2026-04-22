# Python iOS Game

A simple Kivy-based game scaffold for iOS-style deployment.

## Game Overview
- Title: Space Dodge
- Control a ship by dragging or swiping across the screen.
- Dodge falling meteors.
- Score points for each meteor avoided.

## Run Locally
1. Install Python 3.10+.
2. Create a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the game:
   ```bash
   python main.py
   ```

## iOS Packaging Notes
- Kivy apps can be packaged for iOS using `toolchain` on macOS.
- For iOS, install `kivy-ios` and create a project with the same `main.py`.
- Alternatively, use BeeWare/Briefcase if you want a native Python iOS build.

## Files
- `main.py` — game logic and app entry point
- `game.kv` — UI and widget styling
- `requirements.txt` — Python dependency declaration
