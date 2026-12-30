import math
import tkinter as tk

FIELDS = ["#9e2b2b", "#1f4e8c", "#1f7a46", "#4a235a", "#1b1b1b", "#b8860b"]
METALS = ["#f4e4b4", "#f7f7f2", "#f2d16b"]
MOTTOS = [
    "Hold fast", "Steady light", "Truth before ease", "Quiet courage",
    "From the root", "Still I rise", "Keep the gate", "Open hands",
    "No borrowed fire", "The long road", "Salt and star", "Begin again",
]


def mix(name):
    value = 0
    for ch in name.lower():
        value = (value * 33 + ord(ch)) & 0xFFFFFFFF
    return value


def star(canvas, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        rad = r if i % 2 == 0 else r * 0.42
        pts.extend((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    canvas.create_polygon(pts, fill=fill, outline="")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Coat of arms")
        self.geometry("460x560")
        self.configure(bg="#f6f1e4")
        row = tk.Frame(self, bg="#f6f1e4")
        row.pack(pady=10)
        tk.Label(row, text="Name", bg="#f6f1e4").pack(side="left")
        self.entry = tk.Entry(row, font=("Georgia", 14), width=22)
        self.entry.pack(side="left", padx=8)
        self.entry.insert(0, "Your name")
        tk.Button(row, text="Bear it", command=self.draw, bg="#6b2d2d", fg="white", relief="flat").pack(side="left")
        self.canvas = tk.Canvas(self, width=420, height=470, bg="#f6f1e4", highlightthickness=0)
        self.canvas.pack()
        self.draw()

    def draw(self):
        name = self.entry.get().strip() or "Anonymous"
        h = mix(name)
        field = FIELDS[h % len(FIELDS)]
        metal = METALS[(h // 7) % len(METALS)]
        second = FIELDS[(h // 3) % len(FIELDS)]
        if second == field:
            second = METALS[0]
        motto = MOTTOS[(h // 11) % len(MOTTOS)]
        c = self.canvas
        c.delete("all")
        c.create_text(210, 24, text=name, font=("Georgia", 18, "bold"))
        c.create_polygon(80, 50, 340, 50, 340, 250, 210, 400, 80, 250, fill=field, outline="#222", width=3)
        kind = (h // 13) % 5
        if kind == 0:
            c.create_rectangle(190, 50, 230, 330, fill=second, outline="")
        elif kind == 1:
            c.create_polygon(80, 140, 340, 140, 340, 190, 80, 190, fill=second, outline="")
        elif kind == 2:
            c.create_polygon(80, 50, 150, 50, 340, 280, 340, 250, 200, 400, 150, 250, fill=second, outline="")
        elif kind == 3:
            c.create_polygon(80, 200, 210, 120, 340, 200, 300, 200, 210, 160, 120, 200, fill=second, outline="")
        else:
            c.create_rectangle(80, 140, 340, 176, fill=second, outline="")
            c.create_rectangle(188, 50, 232, 300, fill=second, outline="")
        charge = (h // 17) % 5
        if charge == 0:
            star(c, 210, 210, 48, metal)
        elif charge == 1:
            c.create_oval(176, 176, 250, 250, outline=metal, width=14)
            c.create_oval(196, 168, 270, 242, outline=field, fill=field, width=0)
        elif charge == 2:
            c.create_polygon(210, 150, 250, 230, 170, 230, fill=metal)
            c.create_rectangle(202, 230, 218, 268, fill=metal, outline="")
        elif charge == 3:
            c.create_oval(188, 170, 232, 214, outline=metal, width=6)
            c.create_rectangle(206, 214, 222, 270, fill=metal, outline="")
            c.create_rectangle(222, 236, 248, 250, fill=metal, outline="")
        else:
            c.create_oval(186, 176, 234, 224, fill=metal, outline="")
            for i in range(8):
                ang = math.radians(i * 45)
                c.create_line(210, 200, 210 + 58 * math.cos(ang), 200 + 58 * math.sin(ang), fill=metal, width=4)
        c.create_rectangle(70, 420, 350, 458, fill="#f4e4b4", outline="#222")
        c.create_text(210, 439, text=motto, font=("Georgia", 13, "italic"))


if __name__ == "__main__":
    App().mainloop()
