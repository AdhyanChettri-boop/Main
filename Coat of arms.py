import math
import tkinter as tk
from tkinter import messagebox

# THE BEARING — a small, name-inspired coat-of-arms generator

FIELDS = [
    ("Gules", "#9e2b2b"),       # red
    ("Azure", "#1f4e8c"),       # blue
    ("Vert", "#1f7a46"),        # green
    ("Purpure", "#4a235a"),     # purple
    ("Sable", "#252525"),       # black
    ("Or", "#b8860b"),          # gold
]
METALS = [
    ("Old gold", "#e7c66a"),
    ("Silver", "#f4f2e9"),
    ("Pale gold", "#f1d98a"),
]
MOTTOS = [
    "Hold fast", "Steady light", "Truth before ease", "Quiet courage",
    "From the root", "Still I rise", "Keep the gate", "Open hands",
    "No borrowed fire", "The long road", "Salt and star", "Begin again",
]
CHARGES = ["Star", "Moon", "Mountain", "Key", "Sun"]


def name_seed(name):
    """Return a stable 32-bit value for a name (independent of Python hash randomisation)."""
    value = 0
    for character in name.casefold():
        value = (value * 33 + ord(character)) & 0xFFFFFFFF
    return value


def star_points(cx, cy, outer_radius, inner_radius, points=5):
    coords = []
    for index in range(points * 2):
        angle = math.radians(-90 + index * 180 / points)
        radius = outer_radius if index % 2 == 0 else inner_radius
        coords.extend((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return coords


class CoatOfArmsApp(tk.Tk):
    BG = "#f4efe3"
    INK = "#29251f"
    MUTED = "#756d60"
    ACCENT = "#713333"

    def __init__(self):
        super().__init__()
        self.title("The Bearing — Coat of Arms")
        self.geometry("520x690")
        self.minsize(390, 560)
        self.configure(bg=self.BG)

        self.name_var = tk.StringVar(value="Your name")
        self.result_var = tk.StringVar(value="A personal emblem, shaped by your name.")

        self._build_interface()
        self.bind("<Return>", lambda _event: self.generate())
        self.after_idle(self.generate)

    def _build_interface(self):
        header = tk.Frame(self, bg=self.BG)
        header.pack(fill="x", padx=24, pady=(20, 8))

        tk.Label(
            header, text="THE BEARING", bg=self.BG, fg=self.INK,
            font=("Georgia", 22, "bold")
        ).pack()
        tk.Label(
            header, text="A PERSONAL COAT OF ARMS", bg=self.BG, fg=self.MUTED,
            font=("Georgia", 9, "bold")
        ).pack(pady=(3, 0))

        controls = tk.Frame(self, bg=self.BG)
        controls.pack(fill="x", padx=24, pady=(15, 8))

        tk.Label(
            controls, text="BEARER'S NAME", bg=self.BG, fg=self.MUTED,
            font=("Georgia", 8, "bold")
        ).pack(anchor="w")

        entry_row = tk.Frame(controls, bg=self.BG)
        entry_row.pack(fill="x", pady=(5, 0))

        self.entry = tk.Entry(
            entry_row, textvariable=self.name_var, font=("Georgia", 13),
            relief="solid", bd=1, bg="#fffdf7", fg=self.INK,
            insertbackground=self.INK
        )
        self.entry.pack(side="left", fill="x", expand=True, ipady=7)
        self.entry.bind("<FocusIn>", self._clear_default)

        self.generate_button = tk.Button(
            entry_row, text="BEAR IT", command=self.generate,
            bg=self.ACCENT, fg="white", activebackground="#552525",
            activeforeground="white", relief="flat", bd=0,
            font=("Georgia", 9, "bold"), padx=15, pady=9,
            cursor="hand2"
        )
        self.generate_button.pack(side="left", padx=(8, 0))

        self.canvas = tk.Canvas(
            self, bg=self.BG, highlightthickness=0,
            height=450, width=460
        )
        self.canvas.pack(fill="both", expand=True, padx=12, pady=(2, 0))
        self.canvas.bind("<Configure>", lambda _event: self.generate())

        tk.Label(
            self, textvariable=self.result_var, bg=self.BG, fg=self.MUTED,
            font=("Georgia", 9, "italic"), wraplength=460
        ).pack(fill="x", padx=20, pady=(0, 14))

    def _clear_default(self, _event=None):
        if self.name_var.get() == "Your name":
            self.name_var.set("")

    def _draw_shield(self, c, cx, top, width, height, field):
        left, right = cx - width / 2, cx + width / 2
        bottom = top + height
        points = [
            left, top, right, top, right, top + height * .58,
            cx, bottom, left, top + height * .58
        ]
        c.create_polygon(
            points, fill=field, outline=self.INK, width=3,
            joinstyle="round"
        )
        # Inner engraved border
        inset = 10
        inner = [
            left + inset, top + inset, right - inset, top + inset,
            right - inset, top + height * .56, cx, bottom - inset,
            left + inset, top + height * .56
        ]
        c.create_line(inner, fill="#e9d9ad", width=1.5, smooth=False)

    def _draw_charge(self, c, kind, cx, cy, radius, metal, field):
        if kind == 0:  # star
            c.create_polygon(
                star_points(cx, cy, radius, radius * .43),
                fill=metal, outline=self.INK, width=1
            )
        elif kind == 1:  # crescent
            c.create_oval(cx-radius, cy-radius, cx+radius, cy+radius,
                          fill=metal, outline=self.INK, width=1)
            cut = radius * .78
            c.create_oval(cx-radius*.18, cy-radius*1.08,
                          cx+radius*1.35, cy+radius*.45,
                          fill=field, outline=field)
        elif kind == 2:  # mountain
            c.create_polygon(
                cx-radius*1.1, cy+radius*.8, cx-radius*.15, cy-radius,
                cx+radius*.25, cy-radius*.25, cx+radius*.55, cy-radius*.65,
                cx+radius*1.15, cy+radius*.8,
                fill=metal, outline=self.INK, width=1
            )
            c.create_line(cx-radius*.15, cy-radius, cx+radius*.1, cy-radius*.35,
                          fill="#fff8df", width=3)
        elif kind == 3:  # key
            c.create_oval(cx-radius*.9, cy-radius, cx+radius*.15, cy+radius*.05,
                          outline=metal, width=max(5, int(radius*.18)))
            c.create_line(cx-radius*.2, cy-radius*.1, cx+radius*.95, cy+radius*.9,
                          fill=metal, width=max(5, int(radius*.16)))
            c.create_line(cx+radius*.55, cy+radius*.55, cx+radius*.85, cy+radius*.25,
                          fill=metal, width=max(4, int(radius*.13)))
        else:  # sun
            for index in range(8):
                angle = math.radians(index * 45)
                c.create_line(
                    cx, cy,
                    cx + radius*1.35*math.cos(angle),
                    cy + radius*1.35*math.sin(angle),
                    fill=metal, width=4
                )
            c.create_oval(cx-radius*.42, cy-radius*.42,
                          cx+radius*.42, cy+radius*.42,
                          fill=metal, outline=self.INK, width=1)

    def generate(self):
        name = self.name_var.get().strip() or "Anonymous"
        # Keep the displayed name tidy without changing the seed's identity.
        shown_name = name[:28]
        seed = name_seed(name)

        field_name, field = FIELDS[seed % len(FIELDS)]
        metal_name, metal = METALS[(seed // 7) % len(METALS)]
        second_name, second = FIELDS[(seed // 3) % len(FIELDS)]
        if second == field:
            second_name, second = METALS[0]
        motto = MOTTOS[(seed // 11) % len(MOTTOS)]
        charge = (seed // 17) % len(CHARGES)
        division = (seed // 13) % 5

        c = self.canvas
        c.delete("all")
        width = max(c.winfo_width(), 360)
        height = max(c.winfo_height(), 380)
        cx = width / 2
        scale = min(width / 460, height / 450, 1.15)

        c.create_text(
            cx, 20*scale, text=shown_name.upper(),
            font=("Georgia", max(13, int(17*scale)), "bold"),
            fill=self.INK
        )
        c.create_text(
            cx, 43*scale, text="✦  HOUSE EMBLEM  ✦",
            font=("Georgia", max(7, int(8*scale))), fill=self.MUTED
        )

        shield_w, shield_h = 260*scale, 320*scale
        top = 62*scale
        left, right = cx-shield_w/2, cx+shield_w/2
        bottom = top+shield_h

        # Shadow and shield base
        c.create_polygon(
            cx-shield_w/2+5*scale, top+7*scale,
            cx+shield_w/2+5*scale, top+7*scale,
            cx+shield_w/2+5*scale, top+shield_h*.58+7*scale,
            cx+5*scale, bottom+7*scale,
            cx-shield_w/2+5*scale, top+shield_h*.58+7*scale,
            fill="#d8cfbd", outline=""
        )
        self._draw_shield(c, cx, top, shield_w, shield_h, field)

        # Heraldic divisions, clipped visually to the shield silhouette.
        if division == 0:
            c.create_rectangle(cx-20*scale, top, cx+20*scale,
                               bottom-shield_h*.15, fill=second, outline="")
        elif division == 1:
            c.create_rectangle(left, top+shield_h*.36, right,
                               top+shield_h*.52, fill=second, outline="")
        elif division == 2:
            c.create_polygon(
                left, top, left+shield_w*.28, top,
                right, top+shield_h*.72, cx, bottom,
                left+shield_w*.28, top+shield_h*.72,
                fill=second, outline=""
            )
        elif division == 3:
            c.create_polygon(
                left, top+shield_h*.47, cx, top+shield_h*.23,
                right, top+shield_h*.47, cx, top+shield_h*.7,
                fill=second, outline=""
            )
        else:
            c.create_rectangle(left, top+shield_h*.34, right,
                               top+shield_h*.46, fill=second, outline="")
            c.create_rectangle(cx-18*scale, top, cx+18*scale,
                               top+shield_h*.72, fill=second, outline="")

        # Charge and a small central roundel for visual focus.
        charge_y = top + shield_h*.49
        charge_r = 43*scale
        self._draw_charge(c, charge, cx, charge_y, charge_r, metal, field)

        # Fine border on top of the heraldic design.
        c.create_polygon(
            left+7*scale, top+7*scale, right-7*scale, top+7*scale,
            right-7*scale, top+shield_h*.56, cx, bottom-9*scale,
            left+7*scale, top+shield_h*.56,
            fill="", outline="#e9d9ad", width=1.5
        )

        # Motto ribbon
        ribbon_y = min(height-48*scale, bottom+22*scale)
        ribbon_w = min(width-36*scale, 300*scale)
        c.create_polygon(
            cx-ribbon_w/2, ribbon_y,
            cx-ribbon_w/2+13*scale, ribbon_y-12*scale,
            cx+ribbon_w/2-13*scale, ribbon_y-12*scale,
            cx+ribbon_w/2, ribbon_y,
            cx+ribbon_w/2-13*scale, ribbon_y+12*scale,
            cx-ribbon_w/2+13*scale, ribbon_y+12*scale,
            fill="#ead9ae", outline=self.INK, width=1
        )
        c.create_text(
            cx, ribbon_y, text=motto,
            font=("Georgia", max(10, int(12*scale)), "italic"),
            fill=self.INK
        )

        self.result_var.set(
            f"{field_name} field  ·  {metal_name} charge  ·  {CHARGES[charge]}  ·  “{motto}”"
        )


if __name__ == "__main__":
    app = CoatOfArmsApp()
    app.mainloop()
