import re
import tkinter as tk

VOWELS = "aeiouy"


def syllables(line):
    total = 0
    for word in re.findall(r"[A-Za-z']+", line):
        w = word.lower()
        count = 0
        prev = False
        for ch in w:
            now = ch in VOWELS
            if now and not prev:
                count += 1
            prev = now
        if w.endswith("e") and count > 1 and not w.endswith("le"):
            count -= 1
        total += max(1, count)
    return total


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Haiku desk")
        self.geometry("560x360")
        self.configure(bg="#f7f3ea")
        tk.Label(self, text="Syllables are estimated, so a few words will be off.", bg="#f7f3ea", fg="#666").pack(pady=(12, 4))
        self.rows = []
        for need in (5, 7, 5):
            frame = tk.Frame(self, bg="#f7f3ea")
            frame.pack(fill="x", padx=16, pady=6)
            count = tk.Label(frame, text="0", width=3, bg="#f7f3ea", font=("Georgia", 16))
            count.pack(side="left")
            entry = tk.Entry(frame, font=("Georgia", 16), bg="white")
            entry.pack(side="left", fill="x", expand=True, ipady=4)
            entry.bind("<KeyRelease>", lambda e: self.refresh())
            self.rows.append((need, entry, count))
        self.refresh()

    def refresh(self):
        for need, entry, count in self.rows:
            got = syllables(entry.get())
            count.config(text=str(got), fg="#2e7d32" if got == need else "#a33b24")


if __name__ == "__main__":
    App().mainloop()
