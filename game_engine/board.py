import numpy as np
from stack import Stack

WHITE, BLACK = 0, 1

P, N, B, R, Q, K = 1, 2, 3, 4, 5, 6

WK, WQ, BK, BQ = 1, 2, 4, 8

FLAG_CAPTURE = 1
FLAG_PROMO   = 2
FLAG_EP      = 4
FLAG_CASTLE  = 8
FLAG_DBL_PAWN = 16

class Move():
    def __init__(self, prev_pos, pos, promo, flags):
        self.prev_pos = prev_pos
        self.pos = pos
        self.promo = promo
        self.flags = flags


class State:
    def __init__(self, captured, castling, king_w, king_b):
        self.captured = captured
        self.castling = castling
        self.king_w = king_w
        self.king_b = king_b

class Position():
    def __init__(self):

        self.board = [
            -R, -N, -B, -Q, -K, -B, -N, -R,
            -P, -P, -P, -P, -P, -P, -P, -P,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            P, P, P, P, P, P, P, P,
            R, N, B, Q, K, B, N, R
        ]

        self.side = 0
        self.castling = WK | WQ | BK | BQ
        self.king_sq = [60, 4]

        self.stack = Stack()


    def make_move(self, move):
        piece = self.board[move.prev_pos]
        captured = self.board[move.pos]

        state = State(captured, self.castling, self.king_sq[0], self.king_sq[1])

        self.stack.push(state)

        self.board[move.pos] = piece
        self.board[move.prev_pos] = 0

        flag = move.flags
        if flag == FLAG_PROMO:
            promo_piece = move.promo
            self.board[move.pos] = promo_piece

        if piece == 6:
            self.king_sq[0] = move.pos
        elif piece == -6:
            self.king_sq[1] = move.pos

        self.side ^= 1


    def unmove(self, move):
        state = self.stack.pop()

        flag = move.flags
        if flag != FLAG_PROMO:
            piece = self.board[move.pos]
        else:
            piece = P

        self.board[move.prev_pos] = piece
        self.board[move.pos] = state.captured

        self.castling = state.castling

        self.king_sq[0] = state.king_w
        self.king_sq[1] = state.king_b

        self.side ^= 1

    def show_board(self):
        board = np.array(self.board).reshape(8,8)
        return board

    def generate_pseudo_legal_moves(self):

        moves = []

        for pos, piece in enumerate(self.board):

            if piece == 0:
                continue
            if self.side == WHITE and piece < 0:
                continue
            if self.side == BLACK and piece > 0:
                continue

            if piece == 1 or piece == -1:
                moves.extend(self._pawn_gen(pos))
            elif piece == 2 or piece == -2:
                moves.extend(self._knight_gen(pos))
            elif piece == 3 or piece == -3:
                moves.extend(self._bishop_gen(pos))
            elif piece == 4 or piece == -4:
                moves.extend(self._rook_gen(pos))
            elif piece == 5 or piece == -5:
                moves.extend(self._queen_gen(pos))
            elif piece == 6 or piece == -6:
                moves.extend(self._king_gen(pos))

        return moves


    def calculate_axis(self, pos):
        y_axis = pos // 8
        x_axis = pos % 8
        return x_axis, y_axis

    def calculate_pos(self, x_axis, y_axis):
        pos = y_axis * 8 + x_axis
        return pos

    def _king_gen(self, pos):
        piece = self.board[pos]

        pseudolegal_moves = []
        king_moves = [(0,1), (0,-1), (1,0), (1,1), (1,-1), (-1, 0), (-1,1), (-1,-1)]

        x,y = self.calculate_axis(pos)

        for x_ax, y_ax in king_moves:
            temp_x = x + x_ax
            temp_y = y + y_ax
            if 0 <= temp_x < 8 and 0 <= temp_y < 8:
                temp_pos = self.calculate_pos(temp_x, temp_y)
                target = self.board[temp_pos]

                if piece > 0 and target > 0:
                    continue
                if piece < 0 and target < 0:
                    continue

                flags = 0
                if target != 0:
                    flags |= FLAG_CAPTURE

                pseudolegal_moves.append(Move(pos, temp_pos, promo=0, flags=flags))

        # for castling in (WK, WQ, BK, BQ):
        #     if piece > 0 and pos != 60:
        #         break
        #     if piece < 0 and pos != 4:
        #         break
        #
        #     dirs = [(-1,0), (1,0)]
        #     x,y = self.calculate_axis(pos)
        #
        #     for x_ax, y_ax in dirs:
        #         temp_x = x + x_ax
        #         temp_y = y + y_ax
        #         while 1 <= temp_x < 7:
        #             temp_pos = self.calculate_pos(temp_x, temp_y)
        #             target = self.board[temp_pos]
        #
        #             if target != 0:
        #                 break
        #
        #         flag = FLAG_CASTLE
        #
        #         pseudolegal_moves.append(Move())
        #

        return pseudolegal_moves

    def _knight_gen(self, pos):
        piece = self.board[pos]

        pseudolegal_moves = []
        knight_moves = [(-2,-1), (-2,1), (2,1), (2,-1), (-1,-2), (-1,2), (1,-2), (1,2)]

        x,y = self.calculate_axis(pos)

        for x_ax, y_ax in knight_moves:
            temp_x = x + x_ax
            temp_y = y + y_ax
            if 0 <= temp_x < 8 and 0 <= temp_y < 8:
                temp_pos = self.calculate_pos(temp_x, temp_y)
                target = self.board[temp_pos]

                if piece > 0 and target > 0:
                    continue
                if piece < 0 and target < 0:
                    continue

                flags = 0
                if target != 0:
                    flags |= FLAG_CAPTURE

                pseudolegal_moves.append(Move(pos, temp_pos, promo=0, flags=flags))

        return pseudolegal_moves


    def _bishop_gen(self, pos):
        bishop_dirs = [(-1,1), (-1,-1), (1,1),(1,-1)]

        pseudolegal_moves = self._sliding_pieces(bishop_dirs, pos)

        return pseudolegal_moves


    def _rook_gen(self, pos):
        rook_dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]

        pseudolegal_moves = self._sliding_pieces(rook_dirs, pos)

        return pseudolegal_moves


    def _queen_gen(self, pos):
        queen_dirs = [(1, 0), (-1, 0), (0, 1), (0, -1),
                    (-1, 1), (-1, -1), (1, 1), (1, -1)]

        pseudolegal_moves = self._sliding_pieces(queen_dirs, pos)

        return pseudolegal_moves

    def _sliding_pieces(self, dirs, pos):
        piece = self.board[pos]

        pseudolegal_moves = []
        x, y = self.calculate_axis(pos)

        for x_ax, y_ax in dirs:
            temp_x = x + x_ax
            temp_y = y + y_ax

            while 0 <= temp_x < 8 and 0 <= temp_y < 8:
                temp_pos = self.calculate_pos(temp_x, temp_y)
                target = self.board[temp_pos]

                if piece > 0 and target > 0:
                    break
                if piece < 0 and target < 0:
                    break

                flags = 0

                if target != 0:
                    flags |= FLAG_CAPTURE

                pseudolegal_moves.append(Move(pos, temp_pos, promo=0, flags=flags))

                if target != 0:
                    break

                temp_x += x_ax
                temp_y += y_ax

        return pseudolegal_moves

    def _pawn_gen(self, pos):
        piece = self.board[pos]
        moves = []

        x, y = self.calculate_axis(pos)

        if piece > 0:
            forward = -1
            start_rank = 6
            promo_rank = 0
            enemy_sign = -1
        else:
            forward = 1
            start_rank = 1
            promo_rank = 7
            enemy_sign = 1

        one_step_y = y + forward
        if 0 <= one_step_y < 8:
            one_step = self.calculate_pos(x, one_step_y)
            if self.board[one_step] == 0:
                if one_step_y == promo_rank:
                    for promo_piece in (Q, R, B, N):
                        moves.append(Move(pos, one_step, promo=promo_piece, flags=FLAG_PROMO))
                else:
                    moves.append(Move(pos, one_step, promo=0, flags=0))

                if y == start_rank:
                    two_step_y = y + 2 * forward
                    two_step = self.calculate_pos(x, two_step_y)
                    if self.board[two_step] == 0:
                        moves.append(Move(pos, two_step, promo=0, flags=FLAG_DBL_PAWN))

        for dx in (-1, 1):
            cx = x + dx
            cy = y + forward
            if 0 <= cx < 8 and 0 <= cy < 8:
                target_pos = self.calculate_pos(cx, cy)
                target = self.board[target_pos]

                if target != 0 and ((piece > 0 and target < 0) or (piece < 0 and target > 0)):
                    flags = FLAG_CAPTURE

                    if cy == promo_rank:
                        for promo_piece in (Q, R, B, N):
                            moves.append(Move(pos, target_pos, promo=promo_piece, flags=flags | FLAG_PROMO))
                    else:
                        moves.append(Move(pos, target_pos, promo=0, flags=flags))

        return moves

    def generate_legal_moves(self):
        legal_moves = []

        for move in self.generate_pseudo_legal_moves():
            moving_side = self.side
            self.make_move(move)

            if not self.in_check(moving_side):
                legal_moves.append(move)

            self.unmove(move)

        return legal_moves

    def in_check(self, side):
        king_pos = self.king_sq[side]
        enemy = BLACK if side == WHITE else WHITE
        return self.is_square_attacked(king_pos, enemy)

    def is_square_attacked(self, sq, by_side):
        x, y = self.calculate_axis(sq)

        if by_side == WHITE:
            pawn_offsets = [(-1, 1), (1, 1)]
            pawn_piece = P
        else:
            pawn_offsets = [(-1, -1), (1, -1)]
            pawn_piece = -P

        for dx, dy in pawn_offsets:
            tx, ty = x + dx, y + dy
            if 0 <= tx < 8 and 0 <= ty < 8:
                pos = self.calculate_pos(tx, ty)
                if self.board[pos] == pawn_piece:
                    return True

        knight_piece = N if by_side == WHITE else -N
        knight_offsets = [
            (-2, -1), (-2, 1), (2, 1), (2, -1),
            (-1, -2), (-1, 2), (1, -2), (1, 2)
        ]

        for dx, dy in knight_offsets:
            tx, ty = x + dx, y + dy
            if 0 <= tx < 8 and 0 <= ty < 8:
                pos = self.calculate_pos(tx, ty)
                if self.board[pos] == knight_piece:
                    return True

        bishop_piece = B if by_side == WHITE else -B
        queen_piece = Q if by_side == WHITE else -Q
        bishop_dirs = [(-1, 1), (-1, -1), (1, 1), (1, -1)]

        for dx, dy in bishop_dirs:
            tx, ty = x + dx, y + dy
            while 0 <= tx < 8 and 0 <= ty < 8:
                pos = self.calculate_pos(tx, ty)
                piece = self.board[pos]

                if piece != 0:
                    if piece == bishop_piece or piece == queen_piece:
                        return True
                    break

                tx += dx
                ty += dy

        rook_piece = R if by_side == WHITE else -R
        rook_dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]

        for dx, dy in rook_dirs:
            tx, ty = x + dx, y + dy
            while 0 <= tx < 8 and 0 <= ty < 8:
                pos = self.calculate_pos(tx, ty)
                piece = self.board[pos]

                if piece != 0:
                    if piece == rook_piece or piece == queen_piece:
                        return True
                    break

                tx += dx
                ty += dy

        king_piece = K if by_side == WHITE else -K
        king_offsets = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1), (0, 1),
            (1, -1), (1, 0), (1, 1)
        ]

        for dx, dy in king_offsets:
            tx, ty = x + dx, y + dy
            if 0 <= tx < 8 and 0 <= ty < 8:
                pos = self.calculate_pos(tx, ty)
                if self.board[pos] == king_piece:
                    return True

        return False













