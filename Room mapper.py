
import tkinter as tk
from pathlib import Path

FILE = Path(__file__).with_name("house_map.txt")


def load():
    rooms = []
    name, items = None, []
    x, y = 20, 20

    if FILE.exists():
        for line in FILE.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                if name is not None:
                    rooms.append({
                        "name": name,
                        "items": items,
                        "x": x,
                        "y": y
                    })

                parts = line[2:].split("|")

                name = parts[0]
                items = []

                if len(parts) >= 3:
                    try:
                        x = int(parts[1])
                        y = int(parts[2])
                    except ValueError:
                        x, y = 20, 20
                else:
                    x = 20 + len(rooms) * 30
                    y = 20 + len(rooms) * 30

            elif line.startswith("- ") and name is not None:
                items.append(line[2:])

        if name is not None:
            rooms.append({
                "name": name,
                "items": items,
                "x": x,
                "y": y
            })

    return rooms


def store(rooms):
    lines = []

    for room in rooms:
        lines.append(
            f"# {room['name']}|{room['x']}|{room['y']}"
        )

        lines.extend("- " + item for item in room["items"])

    FILE.write_text(
        "\n".join(lines) + ("\n" if lines else ""),
        encoding="utf-8"
    )


class App(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("House Map")
        self.geometry("900x650")
        self.configure(bg="#f3efe4")

        self.rooms = load()
        self.selected = 0 if self.rooms else None

        self.dragging = None
        self.drag_offset_x = 0
        self.drag_offset_y = 0

        self.boxes = []

        # TOP TOOLBAR

        top = tk.Frame(self, bg="#f3efe4")
        top.pack(fill="x", padx=12, pady=10)

        self.room_entry = tk.Entry(
            top,
            font=("Segoe UI", 12),
            width=15
        )
        self.room_entry.pack(side="left", ipady=3)

        tk.Button(
            top,
            text="Add room",
            command=self.add_room,
            bg="#8c5a3c",
            fg="white",
            relief="flat"
        ).pack(side="left", padx=6)

        self.item_entry = tk.Entry(
            top,
            font=("Segoe UI", 12),
            width=18
        )
        self.item_entry.pack(side="left", ipady=3, padx=(12, 0))

        tk.Button(
            top,
            text="Leave it here",
            command=self.add_item,
            bg="#2f5d50",
            fg="white",
            relief="flat"
        ).pack(side="left", padx=6)

        tk.Button(
            top,
            text="Remove item",
            command=self.remove_item
        ).pack(side="left", padx=4)

        tk.Button(
            top,
            text="Remove room",
            command=self.remove_room
        ).pack(side="left", padx=4)

        # MAP CANVAS

        self.canvas = tk.Canvas(
            self,
            bg="#e7dcc4",
            highlightthickness=0
        )

        self.canvas.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 8)
        )

        # MOUSE CONTROLS

        self.canvas.bind("<Button-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.drag_room)
        self.canvas.bind("<ButtonRelease-1>", self.stop_drag)

        self.detail = tk.Label(
            self,
            text="Add a room or drag existing rooms around the map.",
            bg="#f3efe4",
            font=("Segoe UI", 10)
        )

        self.detail.pack(pady=(0, 10))

        self.draw()

    # ADD ROOM

    def add_room(self):

        name = self.room_entry.get().strip()

        if not name:
            return

        # Place new rooms with a slight offset

        offset = len(self.rooms) * 25

        self.rooms.append({
            "name": name,
            "items": [],
            "x": 25 + offset,
            "y": 25 + offset
        })

        self.room_entry.delete(0, "end")

        self.selected = len(self.rooms) - 1

        store(self.rooms)
        self.draw()

    # ADD ITEM

    def add_item(self):

        if self.selected is None:
            return

        item = self.item_entry.get().strip()

        if not item:
            return

        self.rooms[self.selected]["items"].append(item)

        self.item_entry.delete(0, "end")

        store(self.rooms)
        self.draw()

    # REMOVE ITEM

    def remove_item(self):

        if self.selected is None:
            return

        items = self.rooms[self.selected]["items"]

        if items:
            items.pop()

        store(self.rooms)
        self.draw()

    # REMOVE ROOM

    def remove_room(self):

        if self.selected is None:
            return

        del self.rooms[self.selected]

        self.selected = 0 if self.rooms else None
        self.dragging = None

        store(self.rooms)
        self.draw()

    def start_drag(self, event):

        for i in range(len(self.boxes) - 1, -1, -1):

            x1, y1, x2, y2, index = self.boxes[i]

            if x1 <= event.x <= x2 and y1 <= event.y <= y2:

                self.selected = index
                self.dragging = index

                room = self.rooms[index]

                self.drag_offset_x = event.x - room["x"]
                self.drag_offset_y = event.y - room["y"]

                self.draw()
                return

        self.selected = None
        self.dragging = None
        self.draw()

    # MOVE ROOM WITH CURSOR

    def drag_room(self, event):

        if self.dragging is None:
            return

        room = self.rooms[self.dragging]

        room["x"] = max(0, event.x - self.drag_offset_x)
        room["y"] = max(0, event.y - self.drag_offset_y)

        self.draw()

    def stop_drag(self, event):

        if self.dragging is not None:

            store(self.rooms)

        self.dragging = None

    # DRAW MAP

    def draw(self):

        self.canvas.delete("all")
        self.boxes = []

        box_w = 210
        box_h = 150

        for i, room in enumerate(self.rooms):

            name = room["name"]
            items = room["items"]

            x = room["x"]
            y = room["y"]

            outline = (
                "#8c2f2f"
                if i == self.selected
                else "#6b5344"
            )

            thick = 4 if i == self.selected else 2

            self.canvas.create_rectangle(
                x,
                y,
                x + box_w,
                y + box_h,
                fill="#fffaf2",
                outline=outline,
                width=thick
            )

            self.canvas.create_text(
                x + 12,
                y + 16,
                text=name,
                anchor="w",
                font=("Georgia", 14, "bold")
            )

            preview = items[:4]

            for n, item in enumerate(preview):

                shown = (
                    item
                    if len(item) < 24
                    else item[:22] + "..."
                )

                self.canvas.create_text(
                    x + 12,
                    y + 44 + n * 22,
                    text="- " + shown,
                    anchor="w",
                    font=("Segoe UI", 10)
                )

            extra = len(items) - len(preview)

            if extra > 0:

                self.canvas.create_text(
                    x + 12,
                    y + box_h - 16,
                    text=f"+{extra} more",
                    anchor="w",
                    fill="#777"
                )

            self.boxes.append((
                x,
                y,
                x + box_w,
                y + box_h,
                i
            ))

        # UPDATE DETAILS

        if self.selected is None:

            self.detail.config(
                text="Add a room or click and drag a room."
            )

        else:

            room = self.rooms[self.selected]

            listed = (
                ", ".join(room["items"])
                if room["items"]
                else "nothing recorded"
            )

            self.detail.config(
                text=f"{room['name']}: {listed}"
            )


if __name__ == "__main__":
    App().mainloop()
