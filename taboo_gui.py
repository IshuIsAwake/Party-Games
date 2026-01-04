import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import random
import os
from style import BG_COLOR, TEXT_COLOR, ACCENT_COLOR
from ui_helpers import BackgroundImageFrame, BackgroundToplevel

DATA_FILE = os.path.join("data", "taboo_cards.json")
TIMER_DURATION = 60

class TabooApp(BackgroundImageFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.timer_duration = TIMER_DURATION
        
        self.game_data, self.deck, self.discarded = {}, [], []
        self.remaining_time, self.is_paused, self.timer_id = 0, False, None

        self.setup_frame = ttk.Frame(self, style="Transparent.TFrame")
        self.game_frame = ttk.Frame(self, style="TFrame")
        
        self.create_setup_widgets()
        self.create_game_widgets()
        
        self.show_setup_frame()

    def show_setup_frame(self):
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None
        self.game_frame.pack_forget()
        self.setup_frame.pack(fill="both", expand=True, padx=20, pady=20)

    def show_game_frame(self):
        self.setup_frame.pack_forget()
        self.game_frame.pack(fill="both", expand=True, padx=20, pady=20)

    def load_cards(self):
        try:
            with open(DATA_FILE, "r") as f: return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return [{"word": "Sample", "taboo": ["example", "card", "test", "demo", "start"]}]

    def save_cards(self, cards):
        with open(DATA_FILE, "w") as f: json.dump(cards, f, indent=4)

    def create_setup_widgets(self):
        ttk.Label(self.setup_frame, text="Taboo Game Setup", style="TransparentHeader.TLabel").pack(pady=(0, 40))
        btn_home = ttk.Button(self.setup_frame, text="< Back to Home", command=lambda: self.controller.show_frame("HomePage"))
        btn_home.place(x=10, y=10)
        
        ttk.Label(self.setup_frame, text="How many teams? (2-6)").pack()
        self.num_teams_entry = ttk.Entry(self.setup_frame, width=5, justify="center")
        self.num_teams_entry.pack(pady=(5, 20))
        
        self.team_details_frame = ScrollableFrame(self.setup_frame, height=350)
        self.team_details_frame.pack(pady=10, fill="both", expand=True)
        
        btn_frame = ttk.Frame(self.setup_frame)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Set Teams", command=self.create_team_entries).grid(row=0, column=0, padx=10)
        ttk.Button(btn_frame, text="Start Game", command=self.start_game).grid(row=0, column=1, padx=10)

    def create_team_entries(self):
        for widget in self.team_details_frame.inner.winfo_children(): widget.destroy()
        try:
            num_teams = int(self.num_teams_entry.get())
            if not 1 < num_teams <= 6:
                messagebox.showerror("Error", "Please enter a number of teams between 2 and 6.")
                return
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number.")
            return
        def remove_player(index, player_data):
            player_data['frame'].destroy()
            self.player_entries[index].remove(player_data)

        def add_player(index, container):
            player_frame = ttk.Frame(container, style="TFrame")
            player_frame.pack(fill="x", padx=2, pady=2)
            entry = ttk.Entry(player_frame, width=18)
            entry.pack(side="left", fill="x", expand=True, padx=(0, 5))

            player_data = {'frame': player_frame, 'entry': entry}
            # Use lambda here to capture the correct index and player_data
            remove_btn = ttk.Button(player_frame, text="X", width=3,
                                    command=lambda idx=index, p_data=player_data: remove_player(idx, p_data))
            player_data['button'] = remove_btn
            remove_btn.pack(side="right")
            self.player_entries[index].append(player_data)

        self.team_name_entries, self.player_entries = [], {}
        for i in range(num_teams):
            team_frame = ttk.LabelFrame(self.team_details_frame.inner, text=f"Team {i+1}")
            team_frame.pack(fill="x", pady=10, padx=15, expand=True)
            team_frame.columnconfigure(1, weight=1)

            ttk.Label(team_frame, text="Team Name:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
            name_entry = ttk.Entry(team_frame)
            name_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
            self.team_name_entries.append(name_entry)

            players_container = ttk.Frame(team_frame, style="TFrame")
            players_container.grid(row=1, column=0, columnspan=2, pady=10, sticky="ew")
            self.player_entries[i] = []

            add_player(i, players_container)
            add_player(i, players_container)

            ttk.Button(team_frame, text="Add Player",
                    command=lambda index=i, container=players_container: add_player(index, container)).grid(row=2, column=0, columnspan=2, pady=5)

        self.team_details_frame.canvas.update_idletasks()
        self.team_details_frame.canvas.configure(scrollregion=self.team_details_frame.canvas.bbox("all"))

    def start_game(self):
        team_names = [e.get().strip() for e in self.team_name_entries]
        if any(not name for name in team_names):
            messagebox.showerror("Error", "All teams must have a name.")
            return
        players_map = {name: [p['entry'].get().strip() for p in self.player_entries.get(i, []) if p['entry'].get().strip()] for i, name in enumerate(team_names)}
        if any(not players for players in players_map.values()):
            messagebox.showerror("Error", "Each team must have at least one player.")
            return

        self.game_data = {'teams': team_names, 'players': players_map, 'scores': {t: 0 for t in team_names},
                          'current_team_index': 0, 'current_player_indices': {t: 0 for t in team_names},
                          'round': 1, 'points_this_round': 0}
        self.deck, self.discarded = self.load_cards().copy(), []
        self.update_scores_display()
        self.show_game_frame()
        self.prepare_next_round()

    def create_game_widgets(self):
        main_game_content = ttk.Frame(self.game_frame)
        main_game_content.pack(side="left", fill="both", expand=True, padx=(0, 10))
        scores_sidebar = ttk.Frame(self.game_frame, width=250)
        scores_sidebar.pack(side="right", fill="y")
        scores_sidebar.pack_propagate(False)

        top_bar = ttk.Frame(main_game_content)
        top_bar.pack(fill="x", pady=10)
        self.btn_end_game = ttk.Button(top_bar, text="End Game", command=self.end_game)
        self.btn_end_game.pack(side="left")
        self.btn_settings = ttk.Button(top_bar, text="Settings", command=self.open_settings)
        self.btn_settings.pack(side="right")
        
        self.info_label = ttk.Label(main_game_content, text="", style="Subheader.TLabel", anchor="center")
        self.info_label.pack(pady=10, fill="x")

        timer_frame = ttk.Frame(main_game_content)
        timer_frame.pack(pady=10)
        self.timer_label = ttk.Label(timer_frame, text="", font=("Helvetica", 20, "bold"))
        self.timer_label.pack(side="left", padx=10)
        self.pause_resume_button = ttk.Button(timer_frame, text="⏸️ Pause", command=self.toggle_pause)
        
        self.score_label = ttk.Label(main_game_content, text="", font=("Helvetica", 16))
        self.score_label.pack()

        card_frame = ttk.Frame(main_game_content, relief="solid", borderwidth=1)
        card_frame.pack(pady=20, padx=20, fill="both", expand=True)
        self.word_label = ttk.Label(card_frame, text="", style="CardWord.TLabel")
        self.word_label.pack(pady=(20, 10), expand=True)
        self.taboo_label = ttk.Label(card_frame, text="", style="CardTaboo.TLabel", wraplength=550)
        self.taboo_label.pack(pady=(10, 20), expand=True)

        self.controls_frame = ttk.Frame(main_game_content)
        self.controls_frame.pack(pady=20)
        self.btn_start = ttk.Button(self.controls_frame, text="Start Round", command=self.run_round)
        self.btn_start.grid(row=0, column=0, columnspan=3, pady=10)
        self.game_buttons = {
            "correct": ttk.Button(self.controls_frame, text="✅ Guessed!", command=self.on_correct, style="Success.TButton"),
            "caught": ttk.Button(self.controls_frame, text="🚫 Caught!", command=self.on_caught, style="Danger.TButton"),
            "skip": ttk.Button(self.controls_frame, text="🔁 Skip", command=self.on_skip, style="Warning.TButton")}
        self.game_buttons["correct"].grid(row=1, column=0, padx=10)
        self.game_buttons["caught"].grid(row=1, column=1, padx=10)
        self.game_buttons["skip"].grid(row=1, column=2, padx=10)
        
        scores_frame = ttk.LabelFrame(scores_sidebar, text="Scores")
        scores_frame.pack(pady=10, padx=5, fill="both", expand=True)
        self.scores_display_label = ttk.Label(scores_frame, text="", style="Scores.TLabel")
        self.scores_display_label.pack(pady=10, padx=10, anchor="nw")

    def update_scores_display(self):
        if not self.game_data: return
        scores_text = "\n".join([f"{team:<12}: {score}" for team, score in self.game_data['scores'].items()])
        self.scores_display_label.config(text=scores_text)

    def prepare_next_round(self):
        self.pause_resume_button.pack_forget()
        team = self.game_data['teams'][self.game_data['current_team_index']]
        players = self.game_data['players'][team]
        player = players[self.game_data['current_player_indices'][team]]
        self.info_label.config(text=f"Up Next: {team} (Player: {player})")
        self.timer_label.config(text=f"Time: {self.timer_duration}s")
        self.score_label.config(text="")
        self.word_label.config(text="Press 'Start Round'")
        self.taboo_label.config(text="")
        self.btn_start.grid()
        for btn in self.game_buttons.values(): btn.grid_remove()

    def run_round(self):
        self.game_data['points_this_round'] = 0
        self.is_paused = False
        self.remaining_time = self.timer_duration
        self.info_label.config(text=f"Team: {self.game_data['teams'][self.game_data['current_team_index']]}")
        self.btn_start.grid_remove()
        for btn in self.game_buttons.values():
            btn.grid()
            btn.config(state="normal")
        self.pause_resume_button.config(text="⏸️ Pause")
        self.pause_resume_button.pack(side="left")
        self.draw_card()
        self.countdown()

    def toggle_pause(self):
        self.is_paused = not self.is_paused
        btn_state = "disabled" if self.is_paused else "normal"
        btn_text = "▶️ Resume" if self.is_paused else "⏸️ Pause"
        self.pause_resume_button.config(text=btn_text)
        for btn in self.game_buttons.values(): btn.config(state=btn_state)
        if not self.is_paused: self.countdown()
            
    def countdown(self):
        if self.is_paused: return
        if self.remaining_time >= 0:
            self.timer_label.config(text=f"Time left: {self.remaining_time}s")
            self.remaining_time -= 1
            self.timer_id = self.after(1000, self.countdown)
        else:
            self.end_round("Time's Up!")

    def draw_card(self):
        if not self.deck:
            if not self.discarded:
                messagebox.showerror("No Cards", "There are no cards to play!"); self.end_game(); return
            self.deck.extend(self.discarded); self.discarded.clear()
            messagebox.showinfo("Reshuffled", "Discard pile has been reshuffled.")
        card = random.choice(self.deck)
        self.deck.remove(card); self.discarded.append(card)
        self.word_label.config(text=card['word'])
        self.taboo_label.config(text="Taboo: " + ", ".join(card['taboo']))
        self.update_score_label()

    def update_score_label(self):
        self.score_label.config(text=f"Round Score: {self.game_data['points_this_round']}")

    def on_correct(self):
        self.game_data['points_this_round'] += 1; self.draw_card()

    def on_skip(self): self.draw_card()
    def on_caught(self): self.end_round("Taboo word used!")

    def end_round(self, reason):
        if self.timer_id: self.after_cancel(self.timer_id); self.timer_id = None
        team = self.game_data['teams'][self.game_data['current_team_index']]
        points = self.game_data['points_this_round']
        self.game_data['scores'][team] += points
        self.update_scores_display()
        players = self.game_data['players'][team]
        self.game_data['current_player_indices'][team] = (self.game_data['current_player_indices'][team] + 1) % len(players)
        messagebox.showinfo("Round Over", f"{reason}\n{team} scored {points} points this round.")
        self.game_data['current_team_index'] = (self.game_data['current_team_index'] + 1) % len(self.game_data['teams'])
        self.prepare_next_round()

    def end_game(self):
        if self.timer_id: self.after_cancel(self.timer_id); self.timer_id = None
        scores = self.game_data.get('scores', {})
        scores_text = "\n".join([f"{team}: {score}" for team, score in scores.items()])
        messagebox.showinfo("Final Scores", f"🎉 Game Over! 🎉\n\n{scores_text}")
        self.show_setup_frame()

    def open_settings(self):
        settings_win = BackgroundToplevel(self) 
        settings_win.title("Settings")
        settings_win.geometry("700x600")
        settings_win.grab_set()

        main_settings_frame = ttk.Frame(settings_win, padding=10, style="TFrame")
        main_settings_frame.pack(fill="both", expand=True, padx=20, pady=20)
        timer_frame = ttk.LabelFrame(settings_win, text="Timer Duration (seconds)")
        timer_frame.pack(pady=10, padx=10, fill="x")
        timer_spin = ttk.Spinbox(timer_frame, from_=10, to=300, increment=5, width=5)
        timer_spin.set(self.timer_duration); timer_spin.pack(side="left", padx=5, pady=5)
        
        def save_timer():
            try:
                self.timer_duration = int(timer_spin.get())
                messagebox.showinfo("Saved", f"Timer set to {self.timer_duration}s.", parent=settings_win)
            except ValueError:
                messagebox.showerror("Invalid", "Please enter a valid number.", parent=settings_win)
        ttk.Button(timer_frame, text="Save", command=save_timer).pack(side="left", padx=5)

        cards_frame = ttk.LabelFrame(settings_win, text="Manage Taboo Cards")
        cards_frame.pack(pady=10, padx=10, fill="both", expand=True)

        self.cards_listbox = tk.Listbox(cards_frame, bg=BG_COLOR, fg=TEXT_COLOR, selectbackground=ACCENT_COLOR, selectforeground=BG_COLOR, borderwidth=0, highlightthickness=0)
        self.cards_listbox.pack(pady=5, padx=5, fill="both", expand=True)
        self.load_cards_to_listbox()

        btns_frame = ttk.Frame(cards_frame)
        btns_frame.pack(pady=5)
        ttk.Button(btns_frame, text="Add New Card", command=self.add_card_popup).grid(row=0, column=0, padx=5)
        ttk.Button(btns_frame, text="Delete Selected", command=self.delete_selected_card).grid(row=0, column=1, padx=5)

    def load_cards_to_listbox(self):
        if hasattr(self, 'cards_listbox') and self.cards_listbox.winfo_exists():
            self.cards_listbox.delete(0, tk.END)
            for card in self.load_cards():
                self.cards_listbox.insert(tk.END, f"{card['word']} -> {', '.join(card['taboo'])}")

    def add_card_popup(self):
        popup = tk.Toplevel(self); popup.title("Add Taboo Card"); popup.geometry("400x300"); popup.configure(bg=BG_COLOR); popup.grab_set()
        ttk.Label(popup, text="Main Word:").pack(pady=5)
        main_word_entry = ttk.Entry(popup, width=40); main_word_entry.pack()
        ttk.Label(popup, text="Taboo Words (comma-separated):").pack(pady=5)
        taboo_entry = ttk.Entry(popup, width=40); taboo_entry.pack()
        def save_new_card():
            word = main_word_entry.get().strip()
            taboo = [t.strip() for t in taboo_entry.get().split(',') if t.strip()]
            if not word or not taboo:
                messagebox.showerror("Invalid Input", "Both fields are required.", parent=popup); return
            cards = self.load_cards()
            cards.append({"word": word, "taboo": taboo}); self.save_cards(cards)
            self.load_cards_to_listbox(); popup.destroy(); messagebox.showinfo("Added", "New card added.")
        ttk.Button(popup, text="Save Card", command=save_new_card).pack(pady=20)

    def delete_selected_card(self):
        selected = self.cards_listbox.curselection()
        if not selected:
            messagebox.showerror("No Selection", "Please select a card to delete."); return
        if messagebox.askyesno("Confirm Delete", "Are you sure?"):
            cards = self.load_cards(); cards.pop(selected[0]); self.save_cards(cards)
            self.load_cards_to_listbox(); messagebox.showinfo("Deleted", "Card deleted.")

class ScrollableFrame(ttk.Frame):
    def __init__(self, parent, height=200, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.canvas = tk.Canvas(self, borderwidth=0, highlightthickness=0, height=height, bg=BG_COLOR)
        self.vsb = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.vsb.set)
        self.vsb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = ttk.Frame(self.canvas, style="TFrame")
        self.inner_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.inner_id, width=e.width))
        self.bind('<Enter>', lambda e: self.canvas.bind_all('<MouseWheel>', lambda ev: self.canvas.yview_scroll(int(-1*(ev.delta/120)), "units")))
        self.bind('<Leave>', lambda e: self.canvas.unbind_all('<MouseWheel>'))