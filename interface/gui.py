"""Tkinter interfejs"""

import json
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

from game.game_status import get_game_status
from game.initialization import create_initial_state
from game.moves import apply_move
from game.persistence import load_game, save_game
from game.rules import legal_colors, validate_color_choice
from game.state import PLAYER_1, PLAYER_2, GameState


class TerritoryWindow:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Borba za teritoriju")
        self.root.minsize(900, 620)
        self.state: GameState | None = None

        self.n_value = tk.StringVar(value="10")
        self.k_value = tk.StringVar(value="8")
        self.first_player = tk.StringVar(value="P1")
        self.game_mode = tk.StringVar(value="PvP")
        self.first_actor = tk.StringVar(value="Čovek")
        self.status_text = tk.StringVar(value="Unesite parametre i napravite tablu.")
        self.selected_color: int | None = None
        self.color_buttons: list[tk.Button] = []

        self._create_controls()
        self._create_board_and_info()

    def _create_controls(self) -> None:
        controls = ttk.LabelFrame(self.root, text="Početni parametri", padding=8)
        controls.pack(fill="x", padx=10, pady=10)

        ttk.Label(controls, text="N (2–30):").grid(row=0, column=0, padx=4)
        ttk.Entry(controls, textvariable=self.n_value, width=8).grid(row=0, column=1, padx=4)
        ttk.Label(controls, text="K (2–15):").grid(row=0, column=2, padx=4)
        ttk.Entry(controls, textvariable=self.k_value, width=8).grid(row=0, column=3, padx=4)

        ttk.Label(controls, text="Režim igre:").grid(row=0, column=4, padx=(12, 4))
        ttk.Radiobutton(
            controls,
            text="PvP",
            variable=self.game_mode,
            value="PvP",
        ).grid(row=0, column=5, padx=4)
        ttk.Radiobutton(
            controls,
            text="PvE",
            variable=self.game_mode,
            value="PvE",
            state="disabled",
        ).grid(row=0, column=6, padx=4)

        ttk.Label(controls, text="Prvi igrač u PvP:").grid(row=1, column=0, padx=4, pady=(8, 0))
        ttk.Combobox(
            controls,
            textvariable=self.first_player,
            values=("P1", "P2"),
            state="readonly",
            width=5,
        ).grid(row=1, column=1, padx=4, pady=(8, 0))

        ttk.Label(controls, text="Ko prvi igra:").grid(
            row=1, column=2, padx=(12, 4), pady=(8, 0)
        )
        ttk.Combobox(
            controls,
            textvariable=self.first_actor,
            values=("Čovek", "Računar"),
            state="disabled",
            width=10,
        ).grid(row=1, column=3, padx=4, pady=(8, 0))

        ttk.Label(controls, text="PvP: P1 protiv P2").grid(
            row=1, column=4, columnspan=2, padx=4, pady=(8, 0)
        )
        ttk.Button(controls, text="Napravi tablu", command=self.create_game).grid(
            row=1, column=6, padx=(12, 4), pady=(8, 0)
        )

    def _create_board_and_info(self) -> None:
        content = ttk.Frame(self.root)
        content.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        content.columnconfigure(0, weight=1)
        content.rowconfigure(0, weight=1)

        board_frame = ttk.LabelFrame(content, text="Tabla", padding=5)
        board_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        board_frame.columnconfigure(0, weight=1)
        board_frame.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(board_frame, background="white", highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.horizontal_scroll = ttk.Scrollbar(
            board_frame, orient="horizontal", command=self.canvas.xview
        )
        self.vertical_scroll = ttk.Scrollbar(
            board_frame, orient="vertical", command=self.canvas.yview
        )
        self.horizontal_scroll.grid(row=1, column=0, sticky="ew")
        self.vertical_scroll.grid(row=0, column=1, sticky="ns")
        self.canvas.configure(
            xscrollcommand=self.horizontal_scroll.set,
            yscrollcommand=self.vertical_scroll.set,
        )

        info = ttk.LabelFrame(content, text="Provera poteza", padding=10)
        info.grid(row=0, column=1, sticky="ns")
        ttk.Label(info, textvariable=self.status_text, wraplength=240).pack(anchor="w", pady=(0, 10))
        ttk.Label(info, text="Dozvoljene boje:").pack(anchor="w")
        self.legal_text = ttk.Label(info, text="—", wraplength=240)
        self.legal_text.pack(anchor="w", pady=(2, 12))
        ttk.Label(
            info,
            text="Ako se regioni dodiruju, izbor protivničke boje osvaja njegov region.",
            wraplength=240,
        ).pack(anchor="w", pady=(0, 12))

        ttk.Label(info, text="Izaberi boju, pa odigraj potez:").pack(anchor="w")
        self.palette_frame = ttk.Frame(info)
        self.palette_frame.pack(anchor="w", pady=4)
        self.play_button = ttk.Button(info, text="Odigraj potez", command=self.play_move)
        self.play_button.pack(anchor="w", pady=4)
        game_file_buttons = ttk.Frame(info)
        game_file_buttons.pack(anchor="w", pady=(8, 0))
        ttk.Button(game_file_buttons, text="Save Game", command=self.save_game).pack(side="left", padx=(0, 4))
        ttk.Button(game_file_buttons, text="Load Game", command=self.load_game).pack(side="left")
        self.result_text = ttk.Label(info, text="", wraplength=240)
        self.result_text.pack(anchor="w", pady=(6, 0))

    def create_game(self) -> None:
        if self.game_mode.get() != "PvP":
            messagebox.showinfo(
                "Režim nije dostupan",
                "PvE će biti dostupan u III fazi projekta.",
                parent=self.root,
            )
            return

        try:
            n = int(self.n_value.get())
            k = int(self.k_value.get())
            player = PLAYER_1 if self.first_player.get() == "P1" else PLAYER_2
            self.state = create_initial_state(n, k, player, "human")
        except ValueError as error:
            messagebox.showerror("Neispravni parametri", str(error), parent=self.root)
            return

        self.draw_board()
        self.update_game_info()
        self.selected_color = None
        self.result_text.configure(text="")

    def draw_board(self) -> None:
        if self.state is None:
            return

        self.canvas.delete("all")
        cell_size = min(32, max(18, 640 // self.state.size))
        for row_index, row in enumerate(self.state.board):
            for column_index, cell in enumerate(row):
                x1 = column_index * cell_size
                y1 = row_index * cell_size
                x2 = x1 + cell_size
                y2 = y1 + cell_size
                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=self.state.palette[cell.color],
                    outline="white",
                )
                if cell.owner != 0:
                    dot = "black" if cell.owner == PLAYER_1 else "white"
                    margin = cell_size // 3
                    self.canvas.create_oval(
                        x1 + margin, y1 + margin, x2 - margin, y2 - margin,
                        fill=dot,
                        outline="black" if cell.owner == PLAYER_2 else dot,
                    )

        board_size = cell_size * self.state.size
        self.canvas.configure(scrollregion=(0, 0, board_size, board_size))

    def update_game_info(self) -> None:
        """Osvežava tekst i dugmad nakon što se napravi tabla"""
        if self.state is None:
            return

        state = self.state
        status = get_game_status(state)
        if status.is_over:
            self.status_text.set(status.message)
        else:
            self.status_text.set(
                f"Na potezu je P{state.current_player}. "
                f"Regioni: P1 {state.region_size(PLAYER_1)}, "
                f"P2 {state.region_size(PLAYER_2)}."
            )

        allowed = () if status.is_over else legal_colors(state, state.current_player)
        if allowed:
            self.legal_text.configure(text=", ".join(str(color + 1) for color in allowed)) #
        else:
            self.legal_text.configure(text="Nema dozvoljenih boja.")

        for button in self.color_buttons:
            button.destroy()
        self.color_buttons.clear()
        for index, color in enumerate(state.palette):
            button = tk.Button(
                self.palette_frame,
                text=str(index + 1),
                background=color,
                foreground="black",
                activebackground=color,
                width=5,
                relief="raised",
                borderwidth=2,
                command=lambda choice=index: self.select_color(choice), # prosleđuje funkciju za izbor boje sa indeksom dugmeta kao parametrom
            )
            button.grid(row=index // 3, column=index % 3, padx=2, pady=2)
            self.color_buttons.append(button)
            if status.is_over:
                button.configure(state="disabled")

        self.play_button.configure(state="disabled" if status.is_over else "normal")

    def select_color(self, color: int) -> None:
        self.selected_color = color
        for index, button in enumerate(self.color_buttons): # Prikaz izabranog dugmeta
            button.configure(
                relief="sunken" if index == color else "raised", 
                borderwidth=4 if index == color else 2,
            )
        self.result_text.configure(text=f"Izabrana boja: {color + 1}.")

    def play_move(self) -> None:
        """Proverava izabranu boju i odigrava potez ako je dozvoljen."""
        if self.state is None:
            self.result_text.configure(text="Najpre napravi tablu.")
            return

        if self.selected_color is None:
            self.result_text.configure(text="Izaberi boju.")
            return

        valid, message = validate_color_choice(
            self.state, self.state.current_player, self.selected_color
        )
        if not valid:
            self.result_text.configure(text=message)
            return

        self.state = apply_move(
            self.state, self.state.current_player, self.selected_color
        )
        self.selected_color = None
        self.draw_board()
        self.update_game_info()
        self.result_text.configure(text="Potez je odigran.")

    def save_game(self) -> None:
        if self.state is None:
            messagebox.showwarning("Nema igre", "Prvo napravite tablu.", parent=self.root)
            return

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Sačuvaj igru",
            initialfile=f"sacuvana_igra_{timestamp}.json",
            defaultextension=".json",
            filetypes=(("JSON datoteke", "*.json"), ("Sve datoteke", "*.*")),
        )
        if not path:
            return

        try:
            save_game(self.state, path)
        except (OSError, TypeError) as error:
            messagebox.showerror("Greška pri čuvanju", str(error), parent=self.root)
            return

        self.result_text.configure(text="Igra je sačuvana.")

    def load_game(self) -> None:
        """Bira JSON datoteku i prikazuje učitano stanje igre."""
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Učitaj igru",
            filetypes=(("JSON datoteke", "*.json"), ("Sve datoteke", "*.*")),
        )
        if not path:
            return

        try:
            state = load_game(path)
        except (OSError, json.JSONDecodeError, ValueError) as error:
            messagebox.showerror("Greška pri učitavanju", str(error), parent=self.root)
            return

        self.state = state
        self.n_value.set(str(state.size))
        self.k_value.set(str(len(state.palette)))
        self.selected_color = None
        self.draw_board()
        self.update_game_info()
        self.result_text.configure(text="Igra je učitana.")


def open_window() -> None:
    root = tk.Tk()
    TerritoryWindow(root)
    root.mainloop()
