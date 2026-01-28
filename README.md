# Chess AI

A playable chess game with a graphical user interface and a computer-controlled opponent.

The project focuses on classical search-based AI techniques and handcrafted evaluation heuristics, implemented from scratch and integrated into an interactive application.

## What this project does

- Playable chess GUI built with `pygame`
- AI opponent using Negamax search with alpha-beta pruning
- Position evaluation based on material, piece-square tables and positional heuristics
- AI computation runs in a background thread to keep the GUI responsive

Game rules and move generation are handled using the `python-chess` library.

## Key technical aspects

- **Search:** Negamax with alpha-beta pruning and simple move ordering
- **Evaluation:**
  - material balance
  - piece-square tables
  - pawn structure (doubled, isolated, passed pawns)
  - mobility
  - basic king safety heuristics
- **Architecture:**
  - separation between game logic, AI and rendering
  - thread-safe background worker for AI move computation

## What I learned

- Practical limits of fixed-depth search
- Importance of pruning and move ordering
- Effects of different evaluation components on playing style
- Challenges of multithreading in interactive applications

## How to run

```bash
pip install -r requirements.txt
python main.py
