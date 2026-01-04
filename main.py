import tkinter as tk
from tkinter import ttk
from ui_helpers import BackgroundImageFrame 
from taboo_gui import TabooApp
from passing_parcel_gui import PassingParcelApp
from style import apply_styles

class MainApplication(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Party Games Hub")
        self.geometry("1024x768")

        apply_styles()

        container = BackgroundImageFrame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        
        for F in (HomePage, TabooApp, PassingParcelApp):
            page_name = F.__name__

            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("HomePage")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()

class HomePage(BackgroundImageFrame): 
    def __init__(self, parent, controller):
        super().__init__(parent) 
        self.controller = controller
        
        main_frame = ttk.Frame(self, style="Transparent.TFrame") 
        main_frame.pack(expand=True)

        lbl_title = ttk.Label(main_frame, text="Robothon Games Hub", style="TransparentHeader.TLabel")
        lbl_title.pack(pady=(0, 60))

        btn_taboo = ttk.Button(main_frame, text="Play Taboo", command=lambda: controller.show_frame("TabooApp"))
        btn_taboo.pack(pady=20)

        btn_parcel = ttk.Button(main_frame, text="Play Passing the Parcel", command=lambda: controller.show_frame("PassingParcelApp"))
        btn_parcel.pack(pady=20)
        
        btn_exit = ttk.Button(main_frame, text="Exit", command=self.controller.destroy)
        btn_exit.pack(pady=(40, 0))


if __name__ == "__main__":
    app = MainApplication()
    app.mainloop()