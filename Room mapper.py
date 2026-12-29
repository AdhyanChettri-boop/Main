import tkinter as tk
from pathlib import Path

FILE = Path(__file__).with_name("house_map.txt")


def load():
    rooms = []
    name, items = None, []
    if FILE.exists():
        for line in FILE.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                if name is not None:
                    rooms.append((name, items))
                name, items = line[2:], []
            elif line.startswith("- ") and name is not None:
                items.append(line[2:])
        if name is not None:
            rooms.append((name, items))
    return rooms


def store(rooms):
    lines = []
    for name, items in rooms:
        lines.append("# " + name)
        lines.extend("- " + item for item in items)
    FILE.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("House map")
        self.geometry("760x520")
        self.configure(bg="#f3efe4")
        self.rooms = load()
        self.selected = 0 if self.rooms else None
        top = tk.Frame(self, bg="#f3efe4")
        top.pack(fill="x", padx=12, pady=10)
        self.room_entry = tk.Entry(top, font=("Segoe UI", 12), width=18)
        self.room_entry.pack(side="left", ipady=3)
        tk.Button(top, text="Add room", command=self.add_room, bg="#8c5a3c", fg="white", relief="flat").pack(side="left", padx=6)
        self.item_entry = tk.Entry(top, font=("Segoe UI", 12), width=22)
        self.item_entry.pack(side="left", ipady=3, padx=(16, 0))
        tk.Button(top, text="Leave it here", command=self.add_item, bg="#2f5d50", fg="white", relief="flat").pack(side="left", padx=6)
        tk.Button(top, text="Remove item", command=self.remove_item).pack(side="left", padx=4)
        tk.Button(top, text="Remove room", command=self.remove_room).pack(side="left")
        self.canvas = tk.Canvas(self, bg="#e7dcc4", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        self.canvas.bind("<Button-1>", self.click)
        self.canvas.bind("<Configure>", self.on_resize)
        self._width = 0
        self.detail = tk.Label(self, text="Add a room, click it, then record what you left there.", bg="#f3efe4")
        self.detail.pack(pady=(0, 10))
        self.draw()

    def on_resize(self, event):
        if event.width != self._width:
            self._width = event.width
            self.draw()

    def add_room(self):
        name = self.room_entry.get().strip()
        if not name:
            return
        self.rooms.append((name, []))
        self.room_entry.delete(0, "end")
        self.selected = len(self.rooms) - 1
        store(self.rooms)
        self.draw()

    def add_item(self):
        if self.selected is None:
            return
        item = self.item_entry.get().strip()
        if not item:
            return
        name, items = self.rooms[self.selected]
        items.append(item)
        self.rooms[self.selected] = (name, items)
        self.item_entry.delete(0, "end")
        store(self.rooms)
        self.draw()

    def remove_item(self):
        if self.selected is None:
            return
        name, items = self.rooms[self.selected]
        if items:
            items.pop()
        self.rooms[self.selected] = (name, items)
        store(self.rooms)
        self.draw()

    def remove_room(self):
        if self.selected is None:
            return
        del self.rooms[self.selected]
        self.selected = 0 if self.rooms else None
        store(self.rooms)
        self.draw()

    def click(self, event):
        for x1, y1, x2, y2, index in self.boxes:
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self.selected = index
                self.draw()
                return

    def draw(self):
        self.canvas.delete("all")
        self.boxes = []
        width = max(self.canvas.winfo_width(), 700)
        box_w, box_h, gap = 210, 150, 16
        cols = max(1, width // (box_w + gap))
        for i, (name, items) in enumerate(self.rooms):
            col, row = i % cols, i // cols
            x, y = gap + col * (box_w + gap), gap + row * (box_h + gap)
            outline = "#8c2f2f" if i == self.selected else "#6b5344"
            thick = 4 if i == self.selected else 1
            self.canvas.create_rectangle(x, y, x + box_w, y + box_h, fill="#fffaf2", outline=outline, width=thick)
            self.canvas.create_text(x + 12, y + 16, text=name, anchor="w", font=("Georgia", 14, "bold"))
            preview = items[:4]
            for n, item in enumerate(preview):
                shown = item if len(item) < 24 else item[:22] + "..."
                self.canvas.create_text(x + 12, y + 44 + n * 22, text="- " + shown, anchor="w", font=("Segoe UI", 10))
            extra = len(items) - len(preview)
            if extra > 0:
                self.canvas.create_text(x + 12, y + box_h - 16, text=f"+{extra} more", anchor="w", fill="#777")
            self.boxes.append((x, y, x + box_w, y + box_h, i))
        if self.selected is None:
            self.detail.config(text="Add a room, click it, then record what you left there.")
        else:
            name, items = self.rooms[self.selected]
            listed = ", ".join(items) if items else "nothing recorded"
            self.detail.config(text=f"{name}: {listed}")


if __name__ == "__main__":
    App().mainloop()
