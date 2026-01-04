import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

try:
    ORIGINAL_BG_IMAGE = Image.open("background.png")
except FileNotFoundError:
    ORIGINAL_BG_IMAGE = None

class BackgroundImageFrame(tk.Frame):
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)

        self.bg_photo_image = None 

        if ORIGINAL_BG_IMAGE:
            self.bg_label = tk.Label(self)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            self.bind("<Configure>", self._on_resize)
        else:
            self.configure(background="#0f172a")

    def _on_resize(self, event):

        resized_image = ORIGINAL_BG_IMAGE.resize(
            (event.width, event.height), Image.LANCZOS
        )
        self.bg_photo_image = ImageTk.PhotoImage(resized_image)
        self.bg_label.configure(image=self.bg_photo_image)

class BackgroundToplevel(tk.Toplevel):
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)

        self.bg_photo_image = None 
        if ORIGINAL_BG_IMAGE:
            self.bg_label = tk.Label(self)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            self.bind("<Configure>", self._on_resize)
        else:
            self.configure(background="#0f172a")

    def _on_resize(self, event):
        resized_image = ORIGINAL_BG_IMAGE.resize(
            (event.width, event.height), Image.LANCZOS
        )
        self.bg_photo_image = ImageTk.PhotoImage(resized_image)
        self.bg_label.configure(image=self.bg_photo_image)