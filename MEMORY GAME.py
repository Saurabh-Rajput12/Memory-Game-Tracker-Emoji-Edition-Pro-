import tkinter as tk
from tkinter import messagebox
import numpy as np
import random
import time
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import threading
import winsound  # Windows only


class MemoryGameTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("🧠 Memory Game Tracker (Emoji Edition Pro)")
        self.root.geometry("900x650")
        self.root.configure(bg="#eef2f3")

        # Game state
        self.cards = []
        self.flipped = []
        self.matched = []
        self.start_time = 0
        self.running = False
        self.scores = []
        self.rounds = []
        self.round_number = 0
        self.menu_frame = None
        self.grid_frame = None
        self.sound_on = True
        self.dark_mode = False

        self.colors = {
            "bg": "#eef2f3",
            "fg": "#2b3a67",
            "btn_bg": "#4CAF50",
            "btn_fg": "white",
            "alt_btn": "#2196F3",
            "warn_btn": "#E74C3C",
        }

        self.create_menu()

    # ---------------- MENU SCREEN ----------------
    def create_menu(self):
        if self.menu_frame:
            self.menu_frame.destroy()

        self.menu_frame = tk.Frame(self.root, bg=self.colors["bg"])
        self.menu_frame.pack(expand=True, fill=tk.BOTH)

        title = tk.Label(
            self.menu_frame,
            text="🧠 Memory Game Tracker",
            font=("Comic Sans MS", 36, "bold"),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
        )
        title.pack(pady=60)

        subtitle = tk.Label(
            self.menu_frame,
            text="Sharpen your memory with emojis and track your learning progress!",
            font=("Arial", 16, "italic"),
            bg=self.colors["bg"],
            fg="#444" if not self.dark_mode else "#ddd",
        )
        subtitle.pack(pady=10)

        btn_frame = tk.Frame(self.menu_frame, bg=self.colors["bg"])
        btn_frame.pack(pady=40)

        tk.Button(btn_frame, text="🎮 Start Game", font=("Arial", 16, "bold"),
                  bg=self.colors["btn_bg"], fg=self.colors["btn_fg"],
                  activebackground="#45a049",
                  width=18, height=2,
                  command=self.start_game).grid(row=0, column=0, padx=20, pady=10)

        tk.Button(btn_frame, text="📊 View Progress", font=("Arial", 16, "bold"),
                  bg=self.colors["alt_btn"], fg="white",
                  activebackground="#1976D2",
                  width=18, height=2,
                  command=self.plot_progress).grid(row=1, column=0, padx=20, pady=10)

        tk.Button(btn_frame, text="❌ Exit", font=("Arial", 16, "bold"),
                  bg=self.colors["warn_btn"], fg="white",
                  activebackground="#c0392b",
                  width=18, height=2,
                  command=self.root.destroy).grid(row=2, column=0, padx=20, pady=10)

        # Settings bar
        settings_frame = tk.Frame(self.menu_frame, bg=self.colors["bg"])
        settings_frame.pack(pady=20)
        tk.Button(settings_frame, text=f"{'🔊 Sound ON' if self.sound_on else '🔈 Sound OFF'}",
                  font=("Arial", 12, "bold"),
                  bg="#6C63FF", fg="white", width=14,
                  command=self.toggle_sound).grid(row=0, column=0, padx=10)

        tk.Button(settings_frame, text=f"{'🌙 Dark Mode' if not self.dark_mode else '☀ Light Mode'}",
                  font=("Arial", 12, "bold"),
                  bg="#FFB400", fg="white", width=14,
                  command=self.toggle_theme).grid(row=0, column=1, padx=10)

    # ---------------- SOUND ----------------
    def play_sound(self, freq):
        if self.sound_on:
            threading.Thread(target=lambda: winsound.Beep(freq, 120)).start()

    def toggle_sound(self):
        self.sound_on = not self.sound_on
        messagebox.showinfo("Sound Settings", f"Sound is now {'ON 🔊' if self.sound_on else 'OFF 🔈'}")
        self.create_menu()

    # ---------------- THEME SWITCH ----------------
    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        if self.dark_mode:
            self.colors.update({
                "bg": "#1e1e2f",
                "fg": "#ffffff",
                "btn_bg": "#3CB371",
                "alt_btn": "#4682B4",
                "warn_btn": "#C0392B",
            })
        else:
            self.colors.update({
                "bg": "#eef2f3",
                "fg": "#2b3a67",
                "btn_bg": "#4CAF50",
                "alt_btn": "#2196F3",
                "warn_btn": "#E74C3C",
            })
        self.root.configure(bg=self.colors["bg"])
        self.create_menu()

    # ---------------- GAME ----------------
    def start_game(self):
        if self.menu_frame:
            self.menu_frame.destroy()

        self.game_frame = tk.Frame(self.root, bg=self.colors["bg"])
        self.game_frame.pack(expand=True, fill=tk.BOTH)

        info_frame = tk.Frame(self.game_frame, bg=self.colors["bg"])
        info_frame.pack(pady=10)
        self.round_label = tk.Label(info_frame, text="Round: 0", font=("Arial", 14, "bold"),
                                    bg=self.colors["bg"], fg=self.colors["fg"])
        self.round_label.grid(row=0, column=0, padx=15)
        self.time_label = tk.Label(info_frame, text="Time: 0.0s", font=("Arial", 14, "bold"),
                                   bg=self.colors["bg"], fg=self.colors["fg"])
        self.time_label.grid(row=0, column=1, padx=15)
        self.remaining_label = tk.Label(info_frame, text="Pairs Left: 0", font=("Arial", 14, "bold"),
                                        bg=self.colors["bg"], fg=self.colors["fg"])
        self.remaining_label.grid(row=0, column=2, padx=15)

        self.grid_frame = tk.Frame(self.game_frame, bg=self.colors["bg"])
        self.grid_frame.pack(pady=15)

        btn_frame = tk.Frame(self.game_frame, bg=self.colors["bg"])
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="🔁 Retry Round", font=("Arial", 14, "bold"),
                  bg="#FFA500", fg="white", activebackground="#e69500",
                  command=self.retry_round).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="⬅ Back to Menu", font=("Arial", 14, "bold"),
                  bg="#9B59B6", fg="white", activebackground="#8e44ad",
                  command=self.back_to_menu).grid(row=0, column=1, padx=10)

        self.status_label = tk.Label(
            self.game_frame, text="Click any card to start!",
            font=("Arial", 14, "italic"), bg=self.colors["bg"], fg=self.colors["fg"]
        )
        self.status_label.pack(pady=10)

        self.new_round()

    def new_round(self):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        emoji_set = ['🐶', '🐱', '🐻', '🐸', '🦋', '🐢', '🐙', '🐝']
        self.cards = emoji_set * 2
        random.shuffle(self.cards)

        self.flipped = []
        self.matched = []
        self.round_number += 1
        self.start_time = time.time()
        self.running = True

        self.round_label.config(text=f"Round: {self.round_number}")
        self.remaining_label.config(text="Pairs Left: 8")
        self.update_timer()

        for i in range(4):
            for j in range(4):
                idx = i * 4 + j
                btn = tk.Button(self.grid_frame, text="❓", font=("Arial", 28, "bold"),
                                width=4, height=2,
                                bg="#E3E7F1" if not self.dark_mode else "#333",
                                fg=self.colors["fg"], relief="raised", bd=3,
                                command=lambda i=idx: self.flip_card(i))
                btn.grid(row=i, column=j, padx=12, pady=12)

        self.status_label.config(text=f"Round {self.round_number}: Match all emoji pairs quickly!")

    def retry_round(self):
        self.round_number -= 1
        self.new_round()

    def back_to_menu(self):
        self.game_frame.destroy()
        self.create_menu()

    def update_timer(self):
        if self.running:
            elapsed = time.time() - self.start_time
            self.time_label.config(text=f"Time: {elapsed:.1f}s")
            self.root.after(200, self.update_timer)

    def flip_card(self, idx):
        if idx in self.matched or idx in [x[0] for x in self.flipped]:
            return

        btn = self.grid_frame.grid_slaves()[::-1][idx]
        btn.config(text=self.cards[idx], bg="#FFD700")
        self.play_sound(600)
        self.flipped.append((idx, self.cards[idx]))

        if len(self.flipped) == 2:
            self.root.after(600, self.check_match)

    def check_match(self):
        (i1, c1), (i2, c2) = self.flipped
        btn1 = self.grid_frame.grid_slaves()[::-1][i1]
        btn2 = self.grid_frame.grid_slaves()[::-1][i2]

        if c1 == c2:
            btn1.config(bg="#4CAF50", fg="white", relief="sunken")
            btn2.config(bg="#4CAF50", fg="white", relief="sunken")
            self.play_sound(800)
            self.matched.extend([i1, i2])
        else:
            self.play_sound(400)
            btn1.config(text="❓", bg="#E3E7F1" if not self.dark_mode else "#333")
            btn2.config(text="❓", bg="#E3E7F1" if not self.dark_mode else "#333")

        self.flipped = []
        remaining_pairs = (len(self.cards) - len(self.matched)) // 2
        self.remaining_label.config(text=f"Pairs Left: {remaining_pairs}")

        if len(self.matched) == len(self.cards):
            self.running = False
            elapsed = round(time.time() - self.start_time, 2)
            self.scores.append(elapsed)
            self.rounds.append(self.round_number)
            self.play_sound(1000)
            messagebox.showinfo("🎉 Victory!", f"You finished Round {self.round_number} in {elapsed} seconds!")
            self.status_label.config(text=f"✅ Round {self.round_number} completed in {elapsed} seconds.")

    def plot_progress(self):
        if not self.scores:
            messagebox.showwarning("⚠ No Data", "You haven't completed any rounds yet!")
            return

        rounds = np.array(self.rounds)
        scores = np.array(self.scores)
        fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
        ax.plot(rounds, scores, marker='o', color='#2ecc71', linewidth=2)
        ax.set_title("📈 Learning Improvement Over Time", fontsize=14, color="#2b3a67")
        ax.set_xlabel("Round Number")
        ax.set_ylabel("Time Taken (seconds)")
        ax.grid(True, linestyle="--", alpha=0.6)
        ax.set_facecolor("#f9f9f9")

        plot_window = tk.Toplevel(self.root)
        plot_window.title("Player Progress")
        plot_window.configure(bg=self.colors["bg"])
        canvas = FigureCanvasTkAgg(fig, master=plot_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)


if __name__ == "__main__":
    root = tk.Tk()
    game = MemoryGameTracker(root)
    root.mainloop()
