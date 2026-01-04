import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import random
import os
from style import BG_COLOR, TEXT_COLOR, ACCENT_COLOR 
from ui_helpers import BackgroundImageFrame, BackgroundToplevel
DATA_FILE = os.path.join("data", "dares.json")

class PassingParcelApp(BackgroundImageFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.dares, self.deck, self.discarded = [], [], []
        self.reset_game()

        top_frame = ttk.Frame(self, style="Transparent.TFrame")
        top_frame.pack(fill="x", padx=10, pady=10)
        
        btn_home = ttk.Button(top_frame, text="< Back to Home", command=lambda: controller.show_frame("HomePage"))
        btn_home.pack(side="left")

        btn_settings = ttk.Button(top_frame, text="Settings", command=self.open_settings)
        btn_settings.pack(side="right")

        content_frame = ttk.Frame(self, style="Transparent.TFrame")
        content_frame.pack(expand=True)

        lbl_title = ttk.Label(content_frame, text="Passing the Parcel", style="Header.TLabel")
        lbl_title.pack(pady=(10, 20))

        self.dare_label = ttk.Label(content_frame, text="Press 'Draw a Dare' to start!", style="CardTaboo.TLabel", justify="center", wraplength=500)
        self.dare_label.pack(pady=40, padx=20)

        btn_draw = ttk.Button(content_frame, text="Draw a Dare", command=self.draw_dare)
        btn_draw.pack(pady=10, ipady=10, ipadx=10)

        btn_shuffle = ttk.Button(content_frame, text="Shuffle Discarded Dares Back", command=self.shuffle_back)
        btn_shuffle.pack(pady=10)

    def load_dares(self):
        try:
            with open(DATA_FILE, "r") as f: return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return ["Sample Dare: Do a dance!"]

    def save_dares(self):
        with open(DATA_FILE, "w") as f: json.dump(self.dares, f, indent=4)

    def draw_dare(self):
        if not self.deck:
            messagebox.showwarning("No Dares Left", "No dares left! Please shuffle the discarded dares back in.")
            return
        
        dare = random.choice(self.deck)
        self.deck.remove(dare); self.discarded.append(dare)
        self.dare_label.config(text=f"🎯\n\n{dare}")

    def shuffle_back(self):
        self.deck.extend(self.discarded); self.discarded.clear()
        self.dare_label.config(text="Dares have been reshuffled!\nReady for the next draw.")
        messagebox.showinfo("Reshuffled!", "All discarded dares are back in the deck.")

    def open_settings(self):
        settings_win = BackgroundToplevel(self)
        settings_win.title("Manage Dares")
        settings_win.geometry("600x500")
        settings_win.grab_set()

        main_settings_frame = ttk.Frame(settings_win, padding=10, style="TFrame")
        main_settings_frame.pack(fill="both", expand=True, padx=20, pady=20)

        listbox = tk.Listbox(settings_win, bg=BG_COLOR, fg=TEXT_COLOR, selectbackground=ACCENT_COLOR, selectforeground=BG_COLOR, borderwidth=0, highlightthickness=0, font=("Helvetica", 12))
        listbox.pack(pady=10, padx=10, fill="both", expand=True)
        for dare in self.dares: listbox.insert(tk.END, dare)

        def add_dare():
            new_dare = simpledialog.askstring("Add Dare", "Enter the new dare:", parent=settings_win)
            if new_dare and new_dare.strip():
                self.dares.append(new_dare.strip()); self.save_dares()
                listbox.insert(tk.END, new_dare.strip()); self.reset_game()
        
        def delete_dare():
            selected = listbox.curselection()
            if not selected:
                messagebox.showerror("Error", "Please select a dare to delete.", parent=settings_win); return
            self.dares.remove(listbox.get(selected[0])); self.save_dares()
            listbox.delete(selected[0]); self.reset_game()

        btn_frame = ttk.Frame(settings_win)
        btn_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(btn_frame, text="Add Dare", command=add_dare).pack(side="left", expand=True, padx=5)
        ttk.Button(btn_frame, text="Delete Selected", command=delete_dare).pack(side="right", expand=True, padx=5)

    def reset_game(self):
        self.dares = self.load_dares()
        self.deck = self.dares.copy()
        self.discarded = []