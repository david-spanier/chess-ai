This project implements a playable chess application with a graphical user interface and a computer-controlled opponent.

The focus is on implementing classical search algorithms and evaluation heuristics rather than relying on external chess engines. The game logic is based on python-chess, while rendering and interaction are handled with Pygame.

The AI opponent uses a Negamax search algorithm with alpha–beta pruning. Positions are evaluated heuristically, taking into account material balance, piece-square tables, pawn structure, mobility and king safety. Moves are ordered to improve search efficiency.

The AI runs in a separate thread so that the graphical interface remains responsive while the computer is calculating its move.

This project was created as an exploration of game-tree search, heuristic evaluation and the integration of algorithms into an interactive application.