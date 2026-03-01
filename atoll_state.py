import copy
from collections import deque
import math
import random
from functools import lru_cache

PLAYER_X = 'X'  
PLAYER_O = 'O'  

@lru_cache(maxsize=65536)
def cached_path_finding(board_tuple, player, start_coords_tuple, target_coords_tuple, n):
    occupied = dict(board_tuple)
    queue = deque([(pos, 0) for pos in start_coords_tuple])
    visited_cost = {pos: 0 for pos in start_coords_tuple}
    targets = set(target_coords_tuple)

    def get_neighbors(q, r):
        return [(q+1, r), (q+1, r-1), (q, r-1), (q-1, r), (q-1, r+1), (q, r+1)]

    while queue:
        curr_pos, cost = queue.popleft()
        for neighbor in get_neighbors(*curr_pos):
            if neighbor in targets: return cost
            if not (abs(neighbor[0]) < n and abs(neighbor[1]) < n and abs(neighbor[0] + neighbor[1]) < n):
                continue
            val = occupied.get(neighbor)
            step_cost = -1
            if val is None: step_cost = 1
            elif val == player: step_cost = 0
            
            if step_cost != -1:
                new_cost = cost + step_cost
                if neighbor not in visited_cost or new_cost < visited_cost[neighbor]:
                    visited_cost[neighbor] = new_cost
                    if step_cost == 0: queue.appendleft((neighbor, new_cost))
                    else: queue.append((neighbor, new_cost))
    return 999

class AtollState:
    def __init__(self, n, parent=None):
        self.n = n
        self.game_over = False
        self.winner = None
        self.last_move = None
        if parent:
            self.board = copy.deepcopy(parent.board)
            self.islands = parent.islands  
            self.current_player = parent.current_player
        else:
            self.board = {} 
            self.islands = [] 
            self.current_player = PLAYER_X 
            self._init_board()
            self._init_islands()

    def _init_board(self):
        limit = self.n
        for q in range(-limit + 1, limit):
            for r in range(-limit + 1, limit):
                if abs(q + r) < limit:
                    self.board[(q, r)] = None

    def _init_islands(self):
        N = self.n
        directions = [(+1, -1), (+1, 0), (0, +1), (-1, +1), (-1, 0), (0, -1)]
        q, r = -N, 0
        island_len = (N - 1) // 2
        for i in range(6):
            dq, dr = directions[i]
            island_1_coords, island_2_coords = [], []
            for step in range(N):
                if step != 0:
                    if (step - 1) < island_len: island_1_coords.append((q, r))
                    else: island_2_coords.append((q, r))
                q += dq
                r += dr
            self.islands.append({'owner': PLAYER_O, 'coords': island_1_coords, 'side': i})
            self.islands.append({'owner': PLAYER_X, 'coords': island_2_coords, 'side': i})

    def get_neighbors(self, q, r):
        return [(q+1, r), (q+1, r-1), (q, r-1), (q-1, r), (q-1, r+1), (q, r+1)]

    def make_move(self, q, r):
        if self.game_over: return False
        if (q, r) in self.board and self.board[(q, r)] is None:
            self.board[(q, r)] = self.current_player
            if self.check_victory(self.current_player):
                self.game_over = True
                self.winner = self.current_player
                return True
            self.current_player = PLAYER_O if self.current_player == PLAYER_X else PLAYER_X
            return True
        return False
    
    def undo_move(self, q, r, prev_player):
        if (q, r) in self.board: self.board[(q, r)] = None
        self.current_player = prev_player
        self.game_over = False
        self.winner = None

    def check_victory(self, player):
        m = len(self.islands)
        min_dist_required = m // 2 + 1
        player_indices = [i for i, isl in enumerate(self.islands) if isl['owner'] == player]
        if len(player_indices) < 2: return False
        island_coords_set = set()
        for i in player_indices: island_coords_set.update(self.islands[i]['coords'])
        for i in range(len(player_indices)):
            for j in range(i + 1, len(player_indices)):
                idx1, idx2 = player_indices[i], player_indices[j]
                if min((idx2-idx1)%m+1, (idx1-idx2)%m+1) < min_dist_required: continue
                if self._bfs_connected(self.islands[idx1]['coords'], self.islands[idx2]['coords'], player, island_coords_set):
                    return True
        return False

    def _bfs_connected(self, start_coords, target_coords, player, island_set):
        queue, visited, targets = deque(start_coords), set(start_coords), set(target_coords)
        while queue:
            curr = queue.popleft()
            for n in self.get_neighbors(*curr):
                if n in targets: return True
                if (n in self.board and self.board[n] == player or n in island_set) and n not in visited:
                    visited.add(n)
                    queue.append(n)
        return False

    def calculate_min_moves_to_connect(self, player):
        m = len(self.islands)
        min_dist_required = m // 2 + 1
        player_indices = [i for i, isl in enumerate(self.islands) if isl['owner'] == player]
        if len(player_indices) < 2: return 999
        board_items = tuple(sorted([(k, v) for k, v in self.board.items() if v is not None]))
        best_cost_global = 999
        for i in range(len(player_indices)):
            for j in range(i + 1, len(player_indices)):
                idx1, idx2 = player_indices[i], player_indices[j]
                if min((idx2-idx1)%m+1, (idx1-idx2)%m+1) < min_dist_required: continue 
                cost = cached_path_finding(board_items, player, tuple(self.islands[idx1]['coords']), tuple(self.islands[idx2]['coords']), self.n)
                if cost < best_cost_global:
                    best_cost_global = cost
                    if cost == 0: return 0
        return best_cost_global

    def evaluate_state(self, max_player):
        if self.game_over:
            if self.winner == max_player: return 100000
            return -100000
        my_moves = self.calculate_min_moves_to_connect(max_player)
        op_moves = self.calculate_min_moves_to_connect(PLAYER_O if max_player == PLAYER_X else PLAYER_X)
        attack = (20 - my_moves) * 110 if my_moves < 900 else 0
        defense = (20 - op_moves) * 200 if op_moves < 900 else 0
        return attack - defense

    def get_possible_moves(self):
        occupied_count = sum(1 for v in self.board.values() if v is not None)

        hot_points = [k for k, v in self.board.items() if v is not None]
        for island in self.islands:
            hot_points.extend(island['coords'])

        candidate_set = set()
        for (q, r) in hot_points:
            for dq in range(-2, 3):
                for dr in range(-2, 3):
                    if abs(dq + dr) <= 2:
                        neighbor = (q + dq, r + dr)
                        if neighbor in self.board and self.board[neighbor] is None:
                            candidate_set.add(neighbor)

        moves = list(candidate_set) if candidate_set else [k for k, v in self.board.items() if v is None]

        
        def quick_score(pos):
            q, r = pos
            score = 0

            
            for n in self.get_neighbors(q, r):
                if n in self.board and self.board[n] is not None:
                    if self.board[n] == self.current_player:
                        score += 20 
                    else:
                        score += 25 

            
            dist_to_center = (abs(q) + abs(r) + abs(-q-r)) / 2

            
            min_dist_to_island = 999
            for island in self.islands:
                if island['owner'] == self.current_player:
                    for i_coords in island['coords']:
                        d = (abs(q - i_coords[0]) + abs(r - i_coords[1]) + abs(-(q+r) - (-(i_coords[0]+i_coords[1])))) / 2
                        if d < min_dist_to_island: min_dist_to_island = d

            
            
            
            total_board_size = len(self.board)
            is_early_game = (occupied_count < total_board_size * 0.2)

            if is_early_game:
                
                score += (10 - dist_to_center) * 5
                score += (10 - min_dist_to_island) * 1
            else:
                
                score += (10 - dist_to_center) * 1
                score += (10 - min_dist_to_island) * 8

            score += random.random() * 5
            return score

        moves.sort(key=quick_score, reverse=True)

        return moves[:40]


def minimax_alpha_beta(state, depth, alpha, beta, maximizing_player, player_color):
    if depth == 0 or state.game_over:
        return state.evaluate_state(player_color), None
    possible_moves = state.get_possible_moves()
    if not possible_moves:
        return state.evaluate_state(player_color), None
    best_move, original_player = possible_moves[0], state.current_player
    if maximizing_player:
        max_eval = -math.inf
        for move in possible_moves:
            state.make_move(move[0], move[1])
            eval_val, _ = minimax_alpha_beta(state, depth - 1, alpha, beta, False, player_color)
            state.undo_move(move[0], move[1], original_player)
            if eval_val > max_eval:
                max_eval, best_move = eval_val, move
            alpha = max(alpha, eval_val)
            if beta <= alpha: break
        return max_eval, best_move
    else:
        min_eval = math.inf
        for move in possible_moves:
            state.make_move(move[0], move[1])
            eval_val, _ = minimax_alpha_beta(state, depth - 1, alpha, beta, True, player_color)
            state.undo_move(move[0], move[1], original_player)
            if eval_val < min_eval:
                min_eval, best_move = eval_val, move
            beta = min(beta, eval_val)
            if beta <= alpha: break
        return min_eval, best_move