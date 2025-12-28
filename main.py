import os
import sys
import time
import threading
import pygame
import chess

BOARD_SIZE = 8
SQUARE_SIZE = 88
MARGIN = 40
WIDTH = SQUARE_SIZE * BOARD_SIZE
HEIGHT = MARGIN + SQUARE_SIZE * BOARD_SIZE

LIGHT = (240, 217, 181)
DARK = (181, 136, 99)
HIGHLIGHT = (246, 246, 105)
MOVE_HINT = (110, 170, 255)
LAST_MOVE = (255, 230, 140)
TEXT_COLOR = (20, 20, 20)
BG = (248, 248, 248)

ASSET_DIR = os.path.join(os.path.dirname(__file__), "pieces")

SYMBOL_TO_FILE = {
    "P": "pa_w.png",
    "N": "kn_w.png",
    "B": "bi_w.png",
    "R": "ro_w.png",
    "Q": "qu_w.png",
    "K": "ki_w.png",
    "p": "pa_b.png",
    "n": "kn_b.png",
    "b": "bi_b.png",
    "r": "ro_b.png",
    "q": "qu_b.png",
    "k": "ki_b.png",
}

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

SEARCH_DEPTH = 3

PST_PAWN = [
     0,  0,  0,  0,  0,  0,  0,  0,
    50, 50, 50, 50, 50, 50, 50, 50,
    10, 10, 20, 30, 30, 20, 10, 10,
     5,  5, 10, 25, 25, 10,  5,  5,
     0,  0,  0, 20, 20,  0,  0,  0,
     5, -5,-10,  0,  0,-10, -5,  5,
     5, 10, 10,-20,-20, 10, 10,  5,
     0,  0,  0,  0,  0,  0,  0,  0,
]

PST_KNIGHT = [
   -50,-40,-30,-30,-30,-30,-40,-50,
   -40,-20,  0,  0,  0,  0,-20,-40,
   -30,  0, 10, 15, 15, 10,  0,-30,
   -30,  5, 15, 20, 20, 15,  5,-30,
   -30,  0, 15, 20, 20, 15,  0,-30,
   -30,  5, 10, 15, 15, 10,  5,-30,
   -40,-20,  0,  5,  5,  0,-20,-40,
   -50,-40,-30,-30,-30,-30,-40,-50,
]

PST_BISHOP = [
   -20,-10,-10,-10,-10,-10,-10,-20,
   -10,  5,  0,  0,  0,  0,  5,-10,
   -10, 10, 10, 10, 10, 10, 10,-10,
   -10,  0, 10, 10, 10, 10,  0,-10,
   -10,  5,  5, 10, 10,  5,  5,-10,
   -10,  0,  5, 10, 10,  5,  0,-10,
   -10,  0,  0,  0,  0,  0,  0,-10,
   -20,-10,-10,-10,-10,-10,-10,-20,
]

PST_ROOK = [
     0,  0,  5, 10, 10,  5,  0,  0,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
     5, 10, 10, 10, 10, 10, 10,  5,
     0,  0,  0,  0,  0,  0,  0,  0,
]

PST_QUEEN = [
   -20,-10,-10, -5, -5,-10,-10,-20,
   -10,  0,  0,  0,  0,  0,  0,-10,
   -10,  0,  5,  5,  5,  5,  0,-10,
    -5,  0,  5,  5,  5,  5,  0, -5,
     0,  0,  5,  5,  5,  5,  0, -5,
   -10,  5,  5,  5,  5,  5,  0,-10,
   -10,  0,  5,  0,  0,  0,  0,-10,
   -20,-10,-10, -5, -5,-10,-10,-20,
]

PST_KING = [
     20, 30, 10,  0,  0, 10, 30, 20,
     20, 20,  0,  0,  0,  0, 20, 20,
    -10,-20,-20,-20,-20,-20,-20,-10,
    -20,-30,-30,-40,-40,-30,-30,-20,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
]

PST = {
    chess.PAWN: PST_PAWN,
    chess.KNIGHT: PST_KNIGHT,
    chess.BISHOP: PST_BISHOP,
    chess.ROOK: PST_ROOK,
    chess.QUEEN: PST_QUEEN,
    chess.KING: PST_KING,
}

def load_images(square_size):
    images = {}
    for sym, filename in SYMBOL_TO_FILE.items():
        path = os.path.join(ASSET_DIR, filename)
        img = pygame.image.load(path).convert_alpha()
        img = pygame.transform.smoothscale(img, (square_size, square_size))
        images[sym] = img
    return images

def draw_board(screen, board, images, selected_square=None, legal_targets=None, last_move=None, font=None, bot_thinking=False):
    screen.fill(BG)
    status = "Weiß am Zug" if board.turn == chess.WHITE else "Schwarz am Zug"
    if board.is_checkmate():
        status = "Schachmatt! " + ("Schwarz gewinnt" if board.turn == chess.WHITE else "Weiß gewinnt")
    elif board.is_stalemate():
        status = "Patt!"
    elif board.is_insufficient_material():
        status = "Unzureichendes Material – Remis"
    if bot_thinking and board.turn == chess.BLACK:
        status += "  |  Bot denkt ..."
    text = font.render(status, True, TEXT_COLOR)
    screen.blit(text, (10, 10))
    for rank in range(BOARD_SIZE):
        for file in range(BOARD_SIZE):
            x = file * SQUARE_SIZE
            y = MARGIN + rank * SQUARE_SIZE
            color = DARK if (file + rank) % 2 else LIGHT
            pygame.draw.rect(screen, color, (x, y, SQUARE_SIZE, SQUARE_SIZE))
    if last_move is not None:
        for sq in [last_move.from_square, last_move.to_square]:
            f = chess.square_file(sq)
            r = 7 - chess.square_rank(sq)
            x = f * SQUARE_SIZE
            y = MARGIN + r * SQUARE_SIZE
            s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
            s.fill((*LAST_MOVE, 90))
            screen.blit(s, (x, y))
    if selected_square is not None:
        f = chess.square_file(selected_square)
        r = 7 - chess.square_rank(selected_square)
        x = f * SQUARE_SIZE
        y = MARGIN + r * SQUARE_SIZE
        s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
        s.fill((*HIGHLIGHT, 80))
        screen.blit(s, (x, y))
        if legal_targets:
            for target in legal_targets:
                tf = chess.square_file(target)
                tr = 7 - chess.square_rank(target)
                cx = tf * SQUARE_SIZE + SQUARE_SIZE // 2
                cy = MARGIN + tr * SQUARE_SIZE + SQUARE_SIZE // 2
                pygame.draw.circle(screen, MOVE_HINT, (cx, cy), 10)
    for square, piece in board.piece_map().items():
        sym = piece.symbol() if piece.color == chess.BLACK else piece.symbol().upper()
        img = images.get(sym)
        if img:
            f = chess.square_file(square)
            r = 7 - chess.square_rank(square)
            x = f * SQUARE_SIZE
            y = MARGIN + r * SQUARE_SIZE
            screen.blit(img, (x, y))
    files = "abcdefgh"
    ranks = "12345678"
    small = pygame.font.SysFont(None, 18)
    for i in range(8):
        label = small.render(files[i], True, TEXT_COLOR)
        screen.blit(label, (i * SQUARE_SIZE + 4, MARGIN + 8 * SQUARE_SIZE - 18))
        label2 = small.render(ranks[7 - i], True, TEXT_COLOR)
        screen.blit(label2, (2, MARGIN + i * SQUARE_SIZE + 2))

def screen_to_square(mx, my):
    if my < MARGIN:
        return None
    file = mx // SQUARE_SIZE
    rank = (my - MARGIN) // SQUARE_SIZE
    if 0 <= file < 8 and 0 <= rank < 8:
        board_rank = 7 - rank
        return chess.square(file, board_rank)
    return None

def pst_score(board, piece_type, color):
    arr = PST[piece_type]
    s = 0
    for sq in board.pieces(piece_type, color):
        idx = sq if color == chess.WHITE else chess.square_mirror(sq)
        s += arr[idx]
    return s

def pawn_structure(board, color):
    files = [0]*8
    for sq in board.pieces(chess.PAWN, color):
        files[chess.square_file(sq)] += 1
    score = 0
    for f in range(8):
        c = files[f]
        if c >= 2:
            score -= 20*(c-1)
        if c >= 1:
            left = files[f-1] if f-1 >= 0 else 0
            right = files[f+1] if f+1 <= 7 else 0
            if left == 0 and right == 0:
                score -= 15
    opp = not color
    for sq in board.pieces(chess.PAWN, color):
        rank = chess.square_rank(sq)
        f = chess.square_file(sq)
        passed = True
        rng = range(rank+1, 8) if color == chess.WHITE else range(rank-1, -1, -1)
        for r in rng:
            if board.piece_at(chess.square(f, r)) == chess.Piece(chess.PAWN, not color):
                passed = False
                break
            if f-1 >= 0 and board.piece_at(chess.square(f-1, r)) == chess.Piece(chess.PAWN, opp):
                passed = False
                break
            if f+1 <= 7 and board.piece_at(chess.square(f+1, r)) == chess.Piece(chess.PAWN, opp):
                passed = False
                break
        if passed:
            bonus = 20 + (rank if color==chess.WHITE else (7-rank))*2
            score += bonus
    return score

def mobility(board):
    current = board.turn
    board.turn = chess.WHITE
    w = board.legal_moves.count()
    board.turn = chess.BLACK
    b = board.legal_moves.count()
    board.turn = current
    return 2*(w - b)

def king_safety(board, color):
    ksq = board.king(color)
    if ksq is None:
        return 0
    rank = chess.square_rank(ksq)
    file = chess.square_file(ksq)
    center = file in (3,4) and rank in (0,1,6,7)
    no_castle = not (board.has_kingside_castling_rights(color) or board.has_queenside_castling_rights(color))
    return -20 if (center and no_castle) else 0

def evaluate(board):
    s = 0
    for pt in PIECE_VALUES:
        s += len(board.pieces(pt, chess.WHITE)) * PIECE_VALUES[pt]
        s -= len(board.pieces(pt, chess.BLACK)) * PIECE_VALUES[pt]
        s += pst_score(board, pt, chess.WHITE)
        s -= pst_score(board, pt, chess.BLACK)
    s += pawn_structure(board, chess.WHITE)
    s -= pawn_structure(board, chess.BLACK)
    s += mobility(board)
    s += king_safety(board, chess.WHITE)
    s -= king_safety(board, chess.BLACK)
    return s

def order_moves(board, moves):
    def key(m):
        return board.is_capture(m), m.promotion is not None
    return sorted(moves, key=key, reverse=True)

def negamax(board, depth, alpha, beta):
    if depth == 0 or board.is_game_over():
        return evaluate(board) if board.turn == chess.WHITE else -evaluate(board)
    max_eval = -10**9
    for move in order_moves(board, list(board.legal_moves)):
        board.push(move)
        val = -negamax(board, depth - 1, -beta, -alpha)
        board.pop()
        if val > max_eval:
            max_eval = val
        if max_eval > alpha:
            alpha = max_eval
        if alpha >= beta:
            break
    return max_eval

def bot_move(board, depth=SEARCH_DEPTH):
    best_move = None
    best_score = -10**9
    alpha = -10**9
    beta = 10**9
    for move in order_moves(board, list(board.legal_moves)):
        board.push(move)
        score = -negamax(board, depth - 1, -beta, -alpha)
        board.pop()
        if score > best_score:
            best_score = score
            best_move = move
        if score > alpha:
            alpha = score
    return best_move or next(iter(board.legal_moves))

def add_promotion_if_needed(board, move):
    if board.piece_type_at(move.from_square) == chess.PAWN:
        rank = chess.square_rank(move.to_square)
        if rank == 7 and board.turn == chess.WHITE:
            return chess.Move(move.from_square, move.to_square, promotion=chess.QUEEN)
        if rank == 0 and board.turn == chess.BLACK:
            return chess.Move(move.from_square, move.to_square, promotion=chess.QUEEN)
    return move

class BotWorker:
    def __init__(self, depth):
        self.depth = depth
        self.thread = None
        self.lock = threading.Lock()
        self.pending_move = None
        self.thinking = False
        self.stop_flag = False

    def _search(self, fen):
        local_board = chess.Board(fen)
        mv = bot_move(local_board, self.depth)
        mv = add_promotion_if_needed(local_board, mv)
        with self.lock:
            self.pending_move = mv
            self.thinking = False

    def start(self, board):
        with self.lock:
            if self.thinking or self.thread is not None and self.thread.is_alive():
                return
            self.thinking = True
            self.pending_move = None
        fen = board.fen()
        self.thread = threading.Thread(target=self._search, args=(fen,), daemon=True)
        self.thread.start()

    def get_move_if_ready(self):
        with self.lock:
            return self.pending_move

    def is_thinking(self):
        with self.lock:
            return self.thinking

def main():
    pygame.init()
    pygame.display.set_caption("Schach: Du vs. Bot")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 28)
    images = load_images(SQUARE_SIZE)
    board = chess.Board()
    selected = None
    legal_targets = []
    last_move = None
    running = True

    human_color = chess.WHITE
    bot = BotWorker(SEARCH_DEPTH)

    if board.turn != human_color:
        bot.start(board)

    while running:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not board.is_game_over():
                if board.turn == human_color:
                    sq = screen_to_square(*event.pos)
                    if sq is None:
                        continue
                    piece = board.piece_at(sq)
                    if selected is None:
                        if piece is not None and piece.color == human_color:
                            selected = sq
                            legal_targets = [m.to_square for m in board.legal_moves if m.from_square == sq]
                    else:
                        candidate = chess.Move(selected, sq)
                        candidate = add_promotion_if_needed(board, candidate)
                        if candidate in board.legal_moves:
                            board.push(candidate)
                            last_move = candidate
                            selected = None
                            legal_targets = []
                            if board.turn != human_color and not board.is_game_over():
                                bot.start(board)
                        else:
                            if piece is not None and piece.color == human_color:
                                selected = sq
                                legal_targets = [m.to_square for m in board.legal_moves if m.from_square == sq]
                            else:
                                selected = None
                                legal_targets = []

        if running and not board.is_game_over() and board.turn != human_color:
            ready = bot.get_move_if_ready()
            if ready is not None:
                move = add_promotion_if_needed(board, ready)
                if move in board.legal_moves:
                    board.push(move)
                    last_move = move
            else:
                bot.start(board)

        draw_board(screen, board, images, selected, legal_targets, last_move, font, bot_thinking=bot.is_thinking())
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()