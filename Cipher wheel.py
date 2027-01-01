import math
import tkinter as tk


def rot(text, steps):
    out = []
    for ch in text:
        if ch.isalpha():
            base = "A" if ch.isupper() else "a"
            out.append(chr((ord(ch) - ord(base) + steps) % 26 + ord(base)))
        else:
            out.append(ch)
    return "".join(out)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cipher wheel")
        self.geometry("520x640")
        self.configure(bg="#f4f0e4")
        self.canvas = tk.Canvas(self, width=360, height=360, bg="#f4f0e4", highlightthickness=0)
        self.canvas.pack(pady=8)
        self.spin = tk.Scale(self, from_=0, to=25, orient="horizontal", label="Steps", command=lambda _v: self.update(), bg="#f4f0e4", highlightthickness=0)
        self.spin.pack(fill="x", padx=24)
        self.decode = tk.BooleanVar(value=False)
        tk.Checkbutton(self, text="Decode instead", variable=self.decode, command=self.update, bg="#f4f0e4").pack()
        self.box = tk.Text(self, height=4, font=("Consolas", 13), wrap="word")
        self.box.pack(fill="x", padx=16, pady=6)
        self.box.bind("<KeyRelease>", lambda e: self.update())
        self.out = tk.Label(self, text="", bg="#fff", fg="#222", font=("Consolas", 13), wraplength=470, justify="left", anchor="w")
        self.out.pack(fill="x", padx=16, pady=(0, 12), ipady=8)
        self.update()

    def steps(self):
        n = int(self.spin.get())
        return -n if self.decode.get() else n

    def update(self):
        n = self.steps()
        plain = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        turned = plain[n % 26:] + plain[:n % 26]
        c = self.canvas
        c.delete("all")
        c.create_oval(40, 40, 320, 320, outline="#b08d57", width=10)
        c.create_oval(95, 95, 265, 265, outline="#b08d57", width=8)
        for i, ch in enumerate(plain):
            ang = math.radians(-90 + i * (360 / 26))
            c.create_text(180 + 128 * math.cos(ang), 180 + 128 * math.sin(ang), text=ch, font=("Georgia", 11, "bold"))
            c.create_text(180 + 78 * math.cos(ang), 180 + 78 * math.sin(ang), text=turned[i], font=("Georgia", 11), fill="#6b2d2d")
        self.out.config(text=rot(self.box.get("1.0", "end-1c"), n) or " ")


if __name__ == "__main__":
    App().mainloop()
