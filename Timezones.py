import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta, timezone

#  COLOURS

BG = "#0b1220"
CARD = "#152238"
CARD_BORDER = "#263b57"
TEXT = "#eaf2ff"
MUTED = "#91a5c2"
ACCENT = "#66b9ff"
GREEN = "#54dfa2"
RED = "#ff7185"


class App(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("World Clock")
        self.geometry("620x760")
        self.minsize(500, 650)
        self.configure(bg=BG)

        self.cities = []

        self.build_header()
        self.build_content()

        # Starting cities
        self.add_city("London", 0)
        self.add_city("New York", -5)
        self.add_city("Tokyo", 9)

        self.after(100, self.tick)


    def build_header(self):

        self.header = tk.Canvas(
            self,
            height=190,
            bg="#142b52",
            highlightthickness=0
        )
        self.header.pack(fill="x")

        self.header.bind("<Configure>", self.draw_header)

    def draw_header(self, event=None):

        width = max(self.header.winfo_width(), 400)
        height = 190

        self.header.delete("all")

        # Horizontal gradient
        start = (20, 43, 82)
        end = (48, 32, 87)

        for x in range(width):

            ratio = x / max(width - 1, 1)

            color = tuple(
                int(start[i] + (end[i] - start[i]) * ratio)
                for i in range(3)
            )

            hex_color = "#{:02x}{:02x}{:02x}".format(*color)

            self.header.create_line(
                x, 0, x, height,
                fill=hex_color
            )

        self.header.create_text(
            28, 28,
            text="WORLD CLOCK",
            anchor="w",
            fill="#a9c9ec",
            font=("Segoe UI", 11, "bold")
        )

        self.header.create_text(
            28, 88,
            text="",
            anchor="w",
            fill="#ffffff",
            font=("Segoe UI", 39, "bold"),
            tags="clock"
        )

        self.header.create_text(
            30, 139,
            text="",
            anchor="w",
            fill="#b9cce7",
            font=("Segoe UI", 11),
            tags="date"
        )

        self.header.create_text(
            width - 28, 28,
            text="● LIVE",
            anchor="e",
            fill="#66e0a5",
            font=("Segoe UI", 10, "bold")
        )

        self.header.create_text(
            width - 28, 88,
            text="YOUR TIME",
            anchor="e",
            fill="#a9c9ec",
            font=("Segoe UI", 10, "bold")
        )

    def build_content(self):

        content = tk.Frame(self, bg=BG)
        content.pack(fill="both", expand=True, padx=22, pady=16)

        # Section heading
        heading = tk.Frame(content, bg=BG)
        heading.pack(fill="x", pady=(0, 12))

        tk.Label(
            heading,
            text="Your world",
            bg=BG,
            fg=TEXT,
            font=("Segoe UI", 19, "bold")
        ).pack(side="left")

        tk.Label(
            heading,
            text="UPDATING EVERY SECOND",
            bg=BG,
            fg=GREEN,
            font=("Segoe UI", 8, "bold")
        ).pack(side="right", pady=9)

        # Add-city panel
        self.build_add_panel(content)

        # Scrollable city list
        list_container = tk.Frame(content, bg=BG)
        list_container.pack(fill="both", expand=True, pady=(12, 0))

        self.city_canvas = tk.Canvas(
            list_container,
            bg=BG,
            highlightthickness=0
        )
        self.city_canvas.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(
            list_container,
            orient="vertical",
            command=self.city_canvas.yview,
            bg=CARD,
            troughcolor=BG,
            activebackground=ACCENT
        )
        scrollbar.pack(side="right", fill="y")

        self.city_canvas.configure(
            yscrollcommand=scrollbar.set
        )

        self.city_list = tk.Frame(
            self.city_canvas,
            bg=BG
        )

        self.city_window = self.city_canvas.create_window(
            (0, 0),
            window=self.city_list,
            anchor="nw"
        )

        self.city_list.bind(
            "<Configure>",
            lambda event: self.city_canvas.configure(
                scrollregion=self.city_canvas.bbox("all")
            )
        )

        self.city_canvas.bind(
            "<Configure>",
            lambda event: self.city_canvas.itemconfigure(
                self.city_window,
                width=event.width
            )
        )

        # Mouse-wheel scrolling
        self.city_canvas.bind_all(
            "<MouseWheel>",
            self.scroll_cities
        )

        # Footer
        tk.Label(
            content,
            text="Times are calculated using manually entered UTC offsets.",
            bg=BG,
            fg="#62758f",
            font=("Segoe UI", 9)
        ).pack(pady=(12, 0))

    def build_add_panel(self, parent):

        panel = tk.Frame(
            parent,
            bg=CARD,
            highlightbackground=CARD_BORDER,
            highlightthickness=1
        )
        panel.pack(fill="x")

        tk.Label(
            panel,
            text="ADD A LOCATION",
            bg=CARD,
            fg=MUTED,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=14, pady=(10, 5))

        controls = tk.Frame(panel, bg=CARD)
        controls.pack(fill="x", padx=12, pady=(0, 12))

        self.new_name = tk.Entry(
            controls,
            bg="#0e192b",
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            font=("Segoe UI", 11)
        )
        self.new_name.insert(0, "City name")
        self.new_name.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=7,
            padx=(0, 8)
        )

        self.new_offset = tk.Spinbox(
            controls,
            from_=-12,
            to=14,
            increment=0.25,
            width=6,
            bg="#0e192b",
            fg=TEXT,
            insertbackground=TEXT,
            buttonbackground=CARD,
            relief="flat",
            font=("Segoe UI", 11)
        )
        self.new_offset.delete(0, "end")
        self.new_offset.insert(0, "0")
        self.new_offset.pack(side="left", ipady=5, padx=(0, 8))

        add_button = tk.Button(
            controls,
            text="+  ADD",
            command=self.add_from_panel,
            bg="#287fc1",
            fg="white",
            activebackground="#3998df",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=5
        )
        add_button.pack(side="right")

        self.add_hover(add_button, "#287fc1", "#3998df")

    def add_from_panel(self):

        name = self.new_name.get().strip()

        if not name or name == "City name":
            messagebox.showwarning(
                "Missing city",
                "Please enter a city name."
            )
            return

        try:
            offset = float(self.new_offset.get())

            if not -12 <= offset <= 14:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Invalid offset",
                "Enter a UTC offset between -12 and +14."
            )
            return

        self.add_city(name, offset)

        self.new_name.delete(0, "end")


    def add_city(self, name, offset):

        card = tk.Frame(
            self.city_list,
            bg=CARD,
            highlightbackground=CARD_BORDER,
            highlightthickness=1
        )
        card.pack(fill="x", pady=6)

        # Top row
        top = tk.Frame(card, bg=CARD)
        top.pack(fill="x", padx=15, pady=(10, 0))

        tk.Label(
            top,
            text="●",
            fg=GREEN,
            bg=CARD,
            font=("Segoe UI", 10)
        ).pack(side="left", padx=(0, 8))

        city_name = tk.Entry(
            top,
            bg=CARD,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            font=("Segoe UI", 12, "bold"),
            width=18
        )
        city_name.insert(0, name)
        city_name.pack(side="left")

        # UTC offset editor
        tk.Label(
            top,
            text="UTC",
            bg=CARD,
            fg=MUTED,
            font=("Segoe UI", 9)
        ).pack(side="left", padx=(8, 4))

        offset_spin = tk.Spinbox(
            top,
            from_=-12,
            to=14,
            increment=0.25,
            width=6,
            bg="#0e192b",
            fg=TEXT,
            insertbackground=TEXT,
            buttonbackground=CARD,
            relief="flat",
            font=("Segoe UI", 10)
        )
        offset_spin.delete(0, "end")
        offset_spin.insert(0, str(offset))
        offset_spin.pack(side="left")

        remove_button = tk.Button(
            top,
            text="×",
            command=lambda: self.remove_city(city),
            bg=CARD,
            fg=RED,
            activebackground=CARD,
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            font=("Segoe UI", 17, "bold"),
            padx=5
        )
        remove_button.pack(side="right")

        # Bottom row
        bottom = tk.Frame(card, bg=CARD)
        bottom.pack(fill="x", padx=15, pady=(2, 12))

        clock = tk.Label(
            bottom,
            text="--:--:--",
            bg=CARD,
            fg=TEXT,
            font=("Segoe UI", 27, "bold")
        )
        clock.pack(side="left")

        details = tk.Label(
            bottom,
            text="UTC+00:00  •  TODAY",
            bg=CARD,
            fg=ACCENT,
            font=("Segoe UI", 9, "bold")
        )
        details.pack(side="right", pady=10)

        city = {
            "card": card,
            "name": city_name,
            "offset": offset_spin,
            "clock": clock,
            "details": details
        }

        self.cities.append(city)

        self.city_canvas.configure(
            scrollregion=self.city_canvas.bbox("all")
        )

    def remove_city(self, city):

        city["card"].destroy()

        if city in self.cities:
            self.cities.remove(city)

    @staticmethod
    def format_offset(hours):

        total_minutes = round(hours * 60)

        sign = "+" if total_minutes >= 0 else "-"
        total_minutes = abs(total_minutes)

        h = total_minutes // 60
        m = total_minutes % 60

        return f"UTC{sign}{h:02d}:{m:02d}"

    @staticmethod
    def day_difference(city_date, local_date):

        difference = (city_date - local_date).days

        if difference == 0:
            return "TODAY"

        if difference == 1:
            return "TOMORROW"

        if difference == -1:
            return "YESTERDAY"

        if difference > 1:
            return f"{difference} DAYS AHEAD"

        return f"{abs(difference)} DAYS AGO"

    def tick(self):

        local_now = datetime.now().astimezone()
        utc_now = datetime.now(timezone.utc)

        # Update the main clock
        if self.header.find_withtag("clock"):
            self.header.itemconfigure(
                "clock",
                text=local_now.strftime("%H:%M:%S")
            )

        if self.header.find_withtag("date"):
            local_offset = (
                local_now.utcoffset() or timedelta(0)
            ).total_seconds() / 3600

            self.header.itemconfigure(
                "date",
                text=(
                    local_now.strftime("%A, %d %B %Y")
                    + "  •  "
                    + self.format_offset(local_offset)
                )
            )

        # Update every city
        for city in self.cities:

            try:
                offset = float(city["offset"].get())

                if not -12 <= offset <= 14:
                    raise ValueError

            except ValueError:
                continue

            city_time = utc_now + timedelta(hours=offset)

            city["clock"].config(
                text=city_time.strftime("%H:%M:%S")
            )

            day_text = self.day_difference(
                city_time.date(),
                local_now.date()
            )

            city["details"].config(
                text=f"{self.format_offset(offset)}  •  {day_text}"
            )

        self.after(1000, self.tick)


    def add_hover(self, widget, normal, hover):

        widget.bind(
            "<Enter>",
            lambda event: widget.config(bg=hover)
        )

        widget.bind(
            "<Leave>",
            lambda event: widget.config(bg=normal)
        )

    def scroll_cities(self, event):

        self.city_canvas.yview_scroll(
            int(-event.delta / 120),
            "units"
        )


if __name__ == "__main__":
    App().mainloop()
