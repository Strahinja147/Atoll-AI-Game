# Atoll AI – Strategic Hexagonal Board Game (Python, AI, Tkinter)

## Overview

A strategic hexagonal board game "Atoll" implemented in Python, featuring an intelligent AI agent.  
The project demonstrates advanced Artificial Intelligence concepts, including state-space search, heuristic evaluation, and graph-based connectivity algorithms.

The game supports Human vs Human and Human vs AI modes, with adjustable difficulty levels and dynamic board sizes.

---

## Features

### AI Engine (Minimax Agent)
- **Minimax Algorithm** implementation for optimal decision making.
- **Alpha-Beta Pruning** to significantly reduce the search space and improve performance.
- **Move Ordering** optimization: Prioritizes moves near the center and existing pieces to increase the pruning rate.
- **Adjustable Depth:** Users can set the AI "difficulty" (search depth) from the menu.

### Hexagonal Game Logic
- Full implementation of the **Axial Coordinate System** for efficient hexagonal grid manipulation.
- **BFS-based Connectivity:** Graph traversal algorithms used to detect winning chains and island connections.
- Support for dynamic board sizes (odd numbers from 5x5 to 9x9).

### Heuristic Evaluation Function
Dynamic scoring system that evaluates board states based on:
- **Path Distances:** Calculating the minimum moves required to connect player islands.
- **Early-Game Strategy:** Prioritizing central control and mobility.
- **Late-Game Strategy:** Focusing on blocking opponent paths and completing terminal chains.

### User Interface & Experience
- **Asynchronous Execution:** AI thinking process runs in a separate **thread** to keep the GUI responsive.
- **Interactive GUI:** Built with Tkinter, featuring hexagonal rendering, move labels, and real-time game status updates.

---

## Architecture Overview

The project is modular and organized into specific components:

- `main.py` – Entry point of the application.
- `atoll_gui.py` – Menu system, game loop, and Tkinter canvas rendering.
- `atoll_state.py` – Core game logic, state representation, and AI implementation.

**Execution flow:**

User Input (Click) → State Update → Win Condition Check → AI Thread Activation (Minimax) → Heuristic Evaluation → UI Update

---

## Core Algorithms Used

- **Minimax with Alpha-Beta Pruning:** The primary search algorithm for selecting the best move.
- **Breadth-First Search (BFS):** Used for verifying connections between non-adjacent islands.
- **Dijkstra-like Pathfinding:** Used within the heuristic to estimate the "cost" to reach a victory state.
- **Memoization (`lru_cache`):** Caching pathfinding results to speed up the evaluation of recurring board patterns.

---

## Performance & Optimization

The project utilizes several techniques to ensure smooth gameplay even at higher search depths:

- **Multithreading:** Prevents GUI "freezing" during complex AI calculations.
- **Symmetry & Proximity Filtering:** The AI only considers moves within a specific radius of active tiles to prune irrelevant branches early.
- **Efficient State Management:** Uses an `undo_move` pattern instead of deep-copying objects to conserve memory and CPU cycles.

---

## Build & Run

### Requirements
- Python 3.8+
- Tkinter (standard Python library)

---

## Example Usage

### Starting a Game
1. Select **Human vs AI** in the main menu.
2. Set board size to **7** (or any odd number between 5 and 9).
3. Set AI depth (difficulty) to **3**.
4. Click **"Započni igru"**.

### Gameplay Controls
- **Left Click:** Place a piece on an empty hexagonal cell.
- **Restart Button:** Reset the current board state to play again.
- **Back to Menu:** Return to settings to change difficulty or game mode.

---

## Purpose

This project was developed as part of the **Artificial Intelligence** course at the Faculty.  
The goal was to apply theoretical concepts of game theory, heuristic search, and graph algorithms into a fully functional, interactive software solution.

**Developed by:**
- [Pavle Milosevic]
- [Luka Nikolov]
- [Strahinja Vuckovic]
