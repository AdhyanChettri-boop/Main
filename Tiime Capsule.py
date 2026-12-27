import base64
import tkinter as tk
from datetime import date, datetime
from pathlib import Path

FILE = Path(__file__).with_name("capsules.txt")


def load():
    items = []
    if not FILE.exists():
        return items
    for line in FILE.read_text(encoding="utf-8").splitlines():
        if "||" not in line:
            continue
        stamp, coded = line.split("||", 1)
        try:
            datetime.strptime(stamp, "%Y-%m-%d")
            text = base64.b64decode(coded.encode()).decode("utf-8")
        except (ValueError, UnicodeError):
            continue
        items.append((stamp, text))
    return items


def store(items):
    lines = []
    for stamp, text in items:
        coded = base64.b64encode(text.encode("utf-8")).decode("ascii")
        lines.append(f"{stamp}||{coded}")
    FILE.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Time capsule")
        self.geometry("640x460")
        self.configure(bg="#e7eef8")
        self.items = load()
        left = tk.Frame(self, bg="#e7eef8")
        left.pack(side="left", fill="y", padx=12, pady=12)
        self.listbox = tk.Listbox(left, width=28, font=("Segoe UI", 11), bg="white")
        self.listbox.pack(fill="both", expand=True)
        self.listbox.bind("<<ListboxSelect>>", lambda e: self.show())
        tk.Button(left, text="Delete", command=self.delete).pack(fill="x", pady=(8, 0))
        right = tk.Frame(self, bg="#e7eef8")
        right.pack(side="left", fill="both", expand=True, padx=(0, 12), pady=12)
        tk.Label(right, text="Open on (YYYY-MM-DD)", bg="#e7eef8").pack(anchor="w")
        self.when = tk.Entry(right, font=("Segoe UI", 12))
        self.when.pack(fill="x", ipady=3, pady=(0, 8))
        self.when.insert(0, str(date.today()))
        self.body = tk.Text(right, font=("Georgia", 13), wrap="word", bg="white", height=12)
        self.body.pack(fill="both", expand=True)
        row = tk.Frame(right, bg="#e7eef8")
        row.pack(fill="x", pady=(8, 0))
        tk.Button(row, text="Seal it", command=self.seal, bg="#1d4e89", fg="white", relief="flat", padx=10, pady=4).pack(side="left")
        self.hint = tk.Label(row, text="", bg="#e7eef8", fg="#333")
        self.hint.pack(side="left", padx=8)
        self.refresh()

    def refresh(self):
        self.listbox.delete(0, "end")
        today = str(date.today())
        for stamp, _ in self.items:
            state = "open" if stamp <= today else "sealed"
            self.listbox.insert("end", f"{stamp}   {state}")

    def show(self):
        pick = self.listbox.curselection()
        if not pick:
            return
        stamp, text = self.items[pick[0]]
        self.body.delete("1.0", "end")
        if stamp <= str(date.today()):
            self.body.insert("1.0", text)
            self.hint.config(text="This one is open")
        else:
            self.body.insert("1.0", f"Sealed until {stamp}.")
            self.hint.config(text="Still waiting")

    def seal(self):
        stamp = self.when.get().strip()
        text = self.body.get("1.0", "end-1c").strip()
        try:
            datetime.strptime(stamp, "%Y-%m-%d")
        except ValueError:
            self.hint.config(text="Use a date like 2027-04-01")
            return
        if not text or text.startswith("Sealed until"):
            self.hint.config(text="Write the note first")
            return
        self.items.append((stamp, text))
        self.items.sort()
        store(self.items)
        self.body.delete("1.0", "end")
        self.hint.config(text="Sealed")
        self.refresh()

    def delete(self):
        pick = self.listbox.curselection()
        if not pick:
            return
        del self.items[pick[0]]
        store(self.items)
        self.body.delete("1.0", "end")
        self.refresh()


if __name__ == "__main__":
    App().mainloop()
