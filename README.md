# Angel's Journey — Pygame Adventure Game

A 2D side-scrolling adventure game built with Python and Pygame as the final project for **Introduction to Programming 2** at Astana IT University.

---

## Description

You play as a winged angel navigating through a dark cave and an open world, until you encounter a powerful enemy. Defeat it in a fast-typing battle mini-game or face your fate.

## Features

- Animated main menu with sliding text
- Story slideshow introduction
- Two scrollable zones: Cave → Open World
- Turn-based battle system with a typing challenge
- Enemy HP and player HP tracking
- Score system (1 point per second survived)
- **High score saved to `data/scores.json`** across sessions
- Background music per zone (intro / cave / fight)
- Game Over screen showing current score and all-time best

## Technologies Used

| Tool | Purpose |
|------|---------|
| Python 3.11 | Core language |
| Pygame 2.x | Game loop, rendering, audio |
| `json` (stdlib) | Score persistence |
| `unittest` (stdlib) | Unit testing |

## Project Structure

```
Pro_2/
├── main.py              # Entry point — game loop & state machine
├── requirements.txt
├── README.md
├── data/
│   └── scores.json      # Persistent high scores
├── game/
│   ├── entity.py        # Base Entity class (OOP)
│   ├── player.py        # Player(Entity) — movement, damage
│   └── enemy.py         # Enemy(Entity) — animation, alive flag
├── utils/
│   ├── settings.py      # Global constants (WIDTH, HEIGHT, FPS, GROUND_Y)
│   └── helpers.py       # load_scores / save_score / get_high_score
├── tests/
│   └── test_helpers.py  # Unit tests for helpers.py
├── PNGS/                # All sprite sheets and map images
└── SOUNDS/              # Background music tracks
```

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/<your-repo>/Pro_2.git
cd Pro_2

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate      # Mac / Linux
venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt
```

## How to Run

```bash
python main.py
```

## Running Tests

```bash
python -m unittest discover
# or
pytest tests/
```

## Controls

| Key | Action |
|-----|--------|
| ← / → | Move left / right |
| Z | Interact with enemy (when close) |
| Space / Enter | Advance slideshow |
| Backspace | Go back (Credits screen) |
| Escape | Quit |

## Team Member Roles

| Member | Role |
|--------|------|
| theHanDos | Lead developer — game loop, battle system, OOP architecture, art |

---

*Astana IT University · Department of Software Engineering · 2026*
