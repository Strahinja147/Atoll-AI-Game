import tkinter as tk
from tkinter import messagebox
import math
import time
import threading
from atoll_state import AtollState, PLAYER_X, PLAYER_O, minimax_alpha_beta


COLOR_RED_PLAYER = "#F44336"    
COLOR_GREEN_PLAYER = "#7CB342"  
COLOR_EMPTY = "#E0E0E0"         
COLOR_TEXT = "#333333"          

class AtollMenu:
    def __init__(self, root):
        self.root = root
        self.root.title("Atol (Atoll) - Podešavanja")
        self.root.geometry("400x550") 
        self.root.resizable(False, False)

        self.mode_var = tk.StringVar(value="PvP")
        self.starter_var = tk.StringVar(value="Human")
        self.first_color_var = tk.StringVar(value="X")
        self.board_size_var = tk.StringVar(value="5")
        
        self.depth_var = tk.IntVar(value=3) 

        self._create_widgets()

    def _create_widgets(self):
        tk.Label(self.root, text="Atol (Atoll) - Postavke", font=("Helvetica", 16, "bold"), pady=15).pack()

        frame_mode = tk.LabelFrame(self.root, text="1. Mod igre", padx=10, pady=5)
        frame_mode.pack(fill="x", padx=20, pady=5)
        tk.Radiobutton(frame_mode, text="Čovek vs Čovek", variable=self.mode_var, value="PvP", command=self._update_state).pack(anchor="w")
        tk.Radiobutton(frame_mode, text="Čovek vs Računar", variable=self.mode_var, value="PvAI", command=self._update_state).pack(anchor="w")

        self.frame_starter = tk.LabelFrame(self.root, text="2. Ko igra prvi?", padx=10, pady=5)
        self.frame_starter.pack(fill="x", padx=20, pady=5)
        self.rb_human = tk.Radiobutton(self.frame_starter, text="Čovek", variable=self.starter_var, value="Human")
        self.rb_ai = tk.Radiobutton(self.frame_starter, text="Računar", variable=self.starter_var, value="AI")
        self.rb_human.pack(anchor="w")
        self.rb_ai.pack(anchor="w")

        frame_color = tk.LabelFrame(self.root, text="3. Boja prvog igrača", padx=10, pady=5)
        frame_color.pack(fill="x", padx=20, pady=5)
        tk.Radiobutton(frame_color, text="Zeleni (X)", variable=self.first_color_var, value="X", fg="green").pack(anchor="w")
        tk.Radiobutton(frame_color, text="Crveni (O)", variable=self.first_color_var, value="O", fg="red").pack(anchor="w")

        frame_size = tk.LabelFrame(self.root, text="4. Veličina table (n)", padx=10, pady=5)
        frame_size.pack(fill="x", padx=20, pady=5)
        tk.Label(frame_size, text="Neparan broj (5-9):").pack(side="left")
        tk.Entry(frame_size, textvariable=self.board_size_var, width=5).pack(side="left", padx=10)
     
        self.frame_depth = tk.LabelFrame(self.root, text="5. Težina AI (Dubina)", padx=10, pady=5)
        self.frame_depth.pack(fill="x", padx=20, pady=5)
        tk.Scale(self.frame_depth, from_=1, to=4, orient=tk.HORIZONTAL, variable=self.depth_var).pack(fill="x")

        tk.Button(self.root, text="Započni igru", bg="#DDDDDD", font=("Arial", 10, "bold"), command=self.start_game).pack(pady=20, ipadx=20)
        self._update_state()

    def _update_state(self):
        state = "normal" if self.mode_var.get() == "PvAI" else "disabled"
        self.rb_human.config(state=state)
        self.rb_ai.config(state=state)
        
        for child in self.frame_depth.winfo_children():
            child.configure(state=state)

    def start_game(self):
        try:
            n = int(self.board_size_var.get())
            depth = self.depth_var.get()
        except ValueError:
            messagebox.showerror("Greška", "Unesite ispravne brojeve.")
            return

        if n < 5 or n > 9 or n % 2 == 0:
            messagebox.showerror("Greška", "Veličina n mora biti neparan broj između 5 i 9.")
            return

        config = {
            "mode": self.mode_var.get(),          
            "starter": self.starter_var.get(),    
            "first_color": self.first_color_var.get(), 
            "n": n,
            "ai_depth": depth
        }

        self.root.destroy()
        game_root = tk.Tk()
        AtollGame(game_root, config)
        game_root.mainloop()


class AtollGame:
    def __init__(self, root, config):
        self.root = root
        self.config = config
        
        self.state = AtollState(config["n"])
        self.state.current_player = config["first_color"]
        self.is_thinking = False 
        
        self.root.title(f"Atol - Igra (Mod: {config['mode']})")

        if self.state.n >= 9:
            self.hex_radius = 16  
        elif self.state.n >= 7:
            self.hex_radius = 20
        else:
            self.hex_radius = 25  

        self.padding_x = 100
        self.padding_y = 100

        width = int(self.hex_radius * 3 * self.state.n + self.padding_x * 2)
        height = int(self.hex_radius * 1.732 * 2 * self.state.n + self.padding_y * 2)

        self.button_frame = tk.Frame(self.root, bg="#f0f0f0", pady=10)
        self.button_frame.pack(side="top", fill="x")

        self.btn_restart = tk.Button(self.button_frame, text="Restartuj igru", 
                                     command=self.restart_game, bg="#E1F5FE", width=15)
        self.btn_restart.pack(side="left", padx=50)

        self.btn_menu = tk.Button(self.button_frame, text="Nazad na meni", 
                                  command=self.back_to_menu, bg="#FFEBEE", width=15)
        self.btn_menu.pack(side="right", padx=50)

        self.canvas = tk.Canvas(self.root, width=width, height=height, bg="white")
        self.canvas.pack(side="bottom", expand=True)
        
        self.center_x = width // 2
        self.center_y = height // 2
        self.col_labels = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        
        self.draw_board()
        self.canvas.bind("<Button-1>", self.on_click)

        if self.config["mode"] == "PvAI" and self.config["starter"] == "AI":
            self.root.after(500, self.run_ai_move)

    def restart_game(self):
        if self.is_thinking: return 
        
        if messagebox.askyesno("Restart", "Da li želite da restartujete igru?"):
            self.state = AtollState(self.config["n"])
            self.state.current_player = self.config["first_color"]
            self.draw_board()
            
            if self.config["mode"] == "PvAI" and self.config["starter"] == "AI":
                self.root.after(500, self.run_ai_move)

    def back_to_menu(self):
        if self.is_thinking: return 
        
        if messagebox.askyesno("Meni", "Povratak na glavni meni?"):
            self.root.destroy()
            main_root = tk.Tk()
            AtollMenu(main_root)
            main_root.mainloop()

    def get_readable_coord(self, q, r):
        N = self.state.n
        col_idx = q + N - 1
        if 0 <= col_idx < len(self.col_labels):
            letter = self.col_labels[col_idx]
        else:
            letter = "?"
            
        number = r + q + N
        
        return f"{letter}{number}"

    def hex_to_pixel(self, q, r):
        x = self.hex_radius * 1.5 * q
        y = self.hex_radius * math.sqrt(3) * (r + q / 2)
        return x + self.center_x, y + self.center_y

    def pixel_to_hex(self, x, y):
        x = x - self.center_x
        y = y - self.center_y
        q = (2./3 * x) / self.hex_radius
        r = (-1./3 * x + math.sqrt(3)/3 * y) / self.hex_radius
        return self.axial_round(q, r)

    def axial_round(self, q, r):
        s = -q - r
        rq, rr, rs = round(q), round(r), round(s)
        q_diff, r_diff, s_diff = abs(rq - q), abs(rr - r), abs(rs - s)
        if q_diff > r_diff and q_diff > s_diff:
            rq = -rr - rs
        elif r_diff > s_diff:
            rr = -rq - rs
        return int(rq), int(rr)

    def draw_circle(self, x, y, color, outline=None, radius_scale=0.85):
        r = self.hex_radius * radius_scale
        if outline is None: outline = color
        self.canvas.create_oval(x - r, y - r, x + r, y + r, fill=color, outline=outline, width=2)

    def draw_labels(self):
        N = self.state.n
        for q in range(-N + 1, N):
            letter = self.col_labels[q + N - 1]
            x_pos, _ = self.hex_to_pixel(q, 0)
            board_h = self.hex_radius * math.sqrt(3) * (N - 0.5)
            self.canvas.create_text(x_pos, self.center_y - board_h - 35, text=letter, font=("Arial", 12, "bold"), fill=COLOR_TEXT)
            self.canvas.create_text(x_pos, self.center_y + board_h + 35, text=letter, font=("Arial", 12, "bold"), fill=COLOR_TEXT)
    
        num = 1
        for r in range(0, N):
            x, y = self.hex_to_pixel(-(N - 1), r-1)
            self.canvas.create_text(x - 80, y + 80, text=str(num), font=("Arial", 12, "bold"), fill=COLOR_TEXT)
            num += 1
        
        num = N
        for r in range(-(N - 1), 1):
            x, y = self.hex_to_pixel((N - 1), r+1)
            self.canvas.create_text(x + 80, y - 80, text=str(num), font=("Arial", 12, "bold"), fill=COLOR_TEXT)
            num += 1
        
        cp = self.state.current_player
        player_name = "Zeleni (X)" if cp == PLAYER_X else "Crveni (O)"
        color = COLOR_GREEN_PLAYER if cp == PLAYER_X else COLOR_RED_PLAYER
        
        status_text = f"Na potezu: {player_name}"
        if self.is_thinking:
            status_text = f"AI ({player_name}) razmišlja..."
        elif self.state.game_over:
            status_text = f"KRAJ IGRE! Pobednik: {self.state.winner}"
            
        self.canvas.create_text(self.center_x, 30, text=status_text, font=("Helvetica", 14, "bold"), fill=color)

    def draw_board(self):
        self.canvas.delete("all")
        for (q, r), val in self.state.board.items():
            color = COLOR_EMPTY
            if val == PLAYER_X: color = COLOR_GREEN_PLAYER
            elif val == PLAYER_O: color = COLOR_RED_PLAYER
            cx, cy = self.hex_to_pixel(q, r)
            self.draw_circle(cx, cy, color, outline="#BDBDBD")

        for island in self.state.islands:
            color = COLOR_GREEN_PLAYER if island['owner'] == PLAYER_X else COLOR_RED_PLAYER
            for (iq, ir) in island['coords']:
                cx, cy = self.hex_to_pixel(iq, ir)
                self.draw_circle(cx, cy, color, radius_scale=0.85)
        self.draw_labels()

    def run_ai_move(self):
        if self.state.game_over: return

        self.is_thinking = True
        self.root.config(cursor="watch")
        self.draw_board() 
        self.root.update() 
        
        threading.Thread(target=self._ai_worker, daemon=True).start()

    def _ai_worker(self):
        ai_color = self.state.current_player
        depth = self.config["ai_depth"]
        
        print(f"AI ({ai_color}) razmišlja na dubini {depth}...")
        start_time = time.time()
        
        score, move = minimax_alpha_beta(self.state, depth, -math.inf, math.inf, True, ai_color)
        
        end_time = time.time()
        
        move_str = "None"
        if move:
            move_str = self.get_readable_coord(move[0], move[1])
            
        print(f"AI odigrao: {move_str} (Skor: {score}, Vreme: {end_time-start_time:.2f}s)")

        self.root.after(0, lambda: self._apply_ai_move(move))

    def _apply_ai_move(self, move):
        if move:
            self.state.make_move(move[0], move[1])
        
        self.is_thinking = False
        self.root.config(cursor="")
        self.draw_board()
        self.check_game_over()

    def on_click(self, event):
        if self.state.game_over or self.is_thinking: return

        if self.config["mode"] == "PvAI":
            human_on_turn = (self.state.current_player == self.config["first_color"]) if self.config["starter"] == "Human" else (self.state.current_player != self.config["first_color"])
            if not human_on_turn: return 

        q, r = self.pixel_to_hex(event.x, event.y)
        moving_player = self.state.current_player
        
        if self.state.make_move(q, r):
            if self.config["mode"] == "PvP":
                p_label = "Covek 1" if moving_player == self.config["first_color"] else "Covek 2"
            else:
                p_label = "Covek"
                
            readable_move = self.get_readable_coord(q, r)
            print(f"{p_label} odigrao: {readable_move}")
            
            self.draw_board()
            if self.check_game_over(): return
            if self.config["mode"] == "PvAI": self.root.after(100, self.run_ai_move)

    def check_game_over(self):
        if self.state.game_over:
            winner_text = "Zeleni (X)" if self.state.winner == PLAYER_X else "Crveni (O)"
            messagebox.showinfo("Kraj igre", f"Pobednik je {winner_text}!")
            return True
        return False