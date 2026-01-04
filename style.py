from tkinter import ttk

BG_COLOR = "#0f172a"
PRIMARY_COLOR = "#0f172a"
ACCENT_COLOR = "#64ffda"
TEXT_COLOR = "#e2e8f0"
SUCCESS_COLOR = "#22c55e"
DANGER_COLOR = "#ef4444"
WARNING_COLOR = "#f59e0b"

HEADER_FONT = ("Helvetica", 36, "bold")
SUBHEADER_FONT = ("Helvetica", 22, "bold")
NORMAL_FONT = ("Helvetica", 20)
BUTTON_FONT = ("Helvetica", 18, "bold")
CARD_WORD_FONT = ("Helvetica", 48, "bold")
CARD_TABOO_FONT = ("Helvetica", 24)
SCORES_FONT = ("Consolas", 18)
LISTBOX_FONT = ("Helvetica", 14)

def apply_styles():
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(".",
                    background=BG_COLOR,
                    foreground=TEXT_COLOR,
                    font=NORMAL_FONT,
                    borderwidth=0,
                    focuscolor='none')

    style.configure("TFrame", background=BG_COLOR)
    style.configure("Transparent.TFrame", background=BG_COLOR)

    style.configure("TLabel", background=PRIMARY_COLOR, foreground=TEXT_COLOR)
    style.configure("Transparent.TLabel", background=BG_COLOR, foreground=TEXT_COLOR)
    style.configure("TransparentHeader.TLabel", background=BG_COLOR, font=HEADER_FONT, foreground=ACCENT_COLOR)
    style.configure("TransparentSubheader.TLabel", background=BG_COLOR, font=SUBHEADER_FONT, foreground=TEXT_COLOR)
    style.configure("CardWord.TLabel", background=PRIMARY_COLOR, font=CARD_WORD_FONT, foreground=ACCENT_COLOR, anchor="center")
    style.configure("CardTaboo.TLabel", background=PRIMARY_COLOR, font=CARD_TABOO_FONT, foreground=TEXT_COLOR, anchor="center")
    style.configure("Scores.TLabel", background=PRIMARY_COLOR, foreground=TEXT_COLOR, font=SCORES_FONT, justify="left", padding=(10, 5))

    style.configure("TButton",
                    background=PRIMARY_COLOR,
                    foreground=TEXT_COLOR,
                    font=BUTTON_FONT,
                    padding=(25, 15))
    style.map("TButton",
              background=[("active", ACCENT_COLOR), ("pressed", ACCENT_COLOR)],
              foreground=[("active", PRIMARY_COLOR), ("pressed", PRIMARY_COLOR)],
              bordercolor=[("focus", ACCENT_COLOR)])

    style.configure("Success.TButton", background=SUCCESS_COLOR, foreground="white")
    style.map("Success.TButton", background=[("active", "#16a34a"), ("pressed", "#16a34a")])
    style.configure("Danger.TButton", background=DANGER_COLOR, foreground="white")
    style.map("Danger.TButton", background=[("active", "#dc2626"), ("pressed", "#dc2626")])
    style.configure("Warning.TButton", background=WARNING_COLOR, foreground=PRIMARY_COLOR)
    style.map("Warning.TButton", background=[("active", "#d97706"), ("pressed", "#d97706")])
    style.configure("TEntry",
                    fieldbackground=PRIMARY_COLOR,
                    foreground=TEXT_COLOR,
                    insertcolor=TEXT_COLOR,
                    padding=5)
    style.map("TEntry",
              bordercolor=[("focus", ACCENT_COLOR)])
    style.configure("TLabelFrame",
                    background=PRIMARY_COLOR,
                    padding=10)
    style.configure("TLabelFrame.Label",
                    background=PRIMARY_COLOR,
                    foreground=ACCENT_COLOR,
                    font=("Helvetica", 18, "bold"))
    style.configure("TSpinbox",
                    fieldbackground=PRIMARY_COLOR,
                    background=PRIMARY_COLOR,
                    foreground=TEXT_COLOR,
                    arrowsize=20,
                    padding=5)
    style.map("TSpinbox",
              bordercolor=[("focus", ACCENT_COLOR)])