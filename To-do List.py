
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

FILE = Path(__file__).with_name("todos.txt")



BG = "#F3F6FC"
PANEL = "#FFFFFF"
INK = "#1C2940"
MUTED = "#7B879B"
BORDER = "#E4EAF3"
ACCENT = "#536DFE"
ACCENT_HOVER = "#4059E8"
GREEN = "#18A879"
GREEN_LIGHT = "#E7F7F1"
RED = "#E35D6A"
RED_LIGHT = "#FFF0F1"
PURPLE = "#7257D9"




def load_tasks():

    if not FILE.exists():
        return []

    tasks = []

    try:
        lines = FILE.read_text(
            encoding="utf-8"
        ).splitlines()
    except OSError:
        return tasks

    for line in lines:

        if line.startswith("[x] "):
            tasks.append({
                "done": True,
                "text": line[4:]
            })

        elif line.startswith("[ ] "):
            tasks.append({
                "done": False,
                "text": line[4:]
            })

    return tasks


def save_tasks(tasks):

    lines = [
        ("[x] " if task["done"] else "[ ] ")
        + task["text"].replace("\n", " ")
        for task in tasks
    ]

    content = "\n".join(lines)
    if lines:
        content += "\n"

    temp_file = FILE.with_name(FILE.name + ".tmp")

    try:
        temp_file.write_text(content, encoding="utf-8")
        temp_file.replace(FILE)
        return True, ""

    except OSError as error:

        try:
            temp_file.unlink(missing_ok=True)
        except OSError:
            pass

        return False, str(error)




class App(tk.Tk):

    def __init__(self):

        super().__init__()

        self.title("Taskflow — To-do")
        self.geometry("780x760")
        self.minsize(600, 610)
        self.configure(bg=BG)

        self.tasks = load_tasks()

        self.current_filter = "All"
        self.search_var = tk.StringVar()

        self.search_var.trace_add(
            "write",
            lambda *_: self.render_tasks()
        )

        self.filter_buttons = {}

        self.build_header()
        self.build_layout()

        self.refresh()

        self.set_status(
            "Your tasks are ready. Changes save automatically."
        )

        # Keyboard shortcuts
        self.bind(
            "<Control-n>",
            lambda event: self.entry.focus_set()
        )

        self.bind(
            "<Control-f>",
            lambda event: self.search_entry.focus_set()
        )

        self.protocol(
            "WM_DELETE_WINDOW",
            self.on_close
        )



    def build_header(self):

        self.header = tk.Canvas(
            self,
            height=154,
            bg="#405FEA",
            highlightthickness=0
        )

        self.header.pack(fill="x")

        self.header.bind(
            "<Configure>",
            self.draw_header
        )

    def draw_header(self, event=None):

        width = max(
            self.header.winfo_width(),
            600
        )

        height = 154

        self.header.delete("all")

        start = (62, 104, 238)
        end = (116, 77, 207)

        # Gradient background
        for x in range(width):

            ratio = x / max(width - 1, 1)

            color = tuple(
                int(
                    start[i] +
                    (end[i] - start[i]) * ratio
                )
                for i in range(3)
            )

            self.header.create_line(
                x, 0, x, height,
                fill="#{:02x}{:02x}{:02x}".format(*color)
            )

        # Decorative circles
        self.header.create_oval(
            width - 175, -95,
            width + 35, 115,
            fill="#FFFFFF",
            stipple="gray75",
            outline=""
        )

        self.header.create_oval(
            width - 105, 72,
            width + 15, 192,
            fill="#FFFFFF",
            stipple="gray75",
            outline=""
        )

        # Branding
        self.header.create_text(
            30, 31,
            anchor="w",
            text="TASKFLOW  /  PERSONAL PLANNER",
            fill="#DDE5FF",
            font=("Segoe UI", 9, "bold")
        )

        self.header.create_text(
            28, 76,
            anchor="w",
            text="Your day, in order.",
            fill="#FFFFFF",
            font=("Segoe UI", 27, "bold")
        )

        self.header.create_text(
            31, 116,
            anchor="w",
            text="Small steps add up to big progress.",
            fill="#E7EAFF",
            font=("Segoe UI", 10)
        )



    def build_layout(self):

        main = tk.Frame(self, bg=BG)

        main.pack(
            fill="both",
            expand=True,
            padx=24,
            pady=(17, 12)
        )

        title_row = tk.Frame(main, bg=BG)
        title_row.pack(fill="x", pady=(0, 12))

        tk.Label(
            title_row,
            text="Overview",
            bg=BG,
            fg=INK,
            font=("Segoe UI", 17, "bold")
        ).pack(side="left")

        tk.Label(
            title_row,
            text="STAY FOCUSED  •  KEEP MOVING",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(side="right", pady=7)

        self.build_add_panel(main)
        self.build_stats(main)
        self.build_progress_panel(main)
        self.build_task_toolbar(main)
        self.build_task_list(main)

        # Footer
        footer = tk.Frame(main, bg=BG)
        footer.pack(fill="x", pady=(9, 0))

        self.status_dot = tk.Label(
            footer,
            text="●",
            bg=BG,
            fg=GREEN,
            font=("Segoe UI", 9)
        )

        self.status_dot.pack(
            side="left",
            padx=(1, 6)
        )

        self.status_label = tk.Label(
            footer,
            text="",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 9),
            anchor="w"
        )

        self.status_label.pack(
            side="left",
            fill="x",
            expand=True
        )

        tk.Label(
            footer,
            text="Ctrl + N  New task     Ctrl + F  Search",
            bg=BG,
            fg="#9AA5B7",
            font=("Segoe UI", 8)
        ).pack(side="right")



    def build_add_panel(self, parent):

        panel = tk.Frame(
            parent,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        panel.pack(fill="x", pady=(0, 13))

        inner = tk.Frame(panel, bg=PANEL)
        inner.pack(fill="x", padx=13, pady=12)

        self.entry = tk.Entry(
            inner,
            bg="#F7F9FD",
            fg=INK,
            insertbackground=INK,
            relief="flat",
            font=("Segoe UI", 11),
            highlightthickness=1,
            highlightbackground="#E8EDF5",
            highlightcolor=ACCENT
        )

        self.entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=10,
            padx=(0, 9)
        )

        self.entry.insert(
            0,
            "What needs to get done?"
        )

        self.entry.config(fg="#98A3B5")

        self.entry.bind(
            "<FocusIn>",
            self.clear_entry_hint
        )

        self.entry.bind(
            "<FocusOut>",
            self.restore_entry_hint
        )

        self.entry.bind(
            "<Return>",
            lambda event: self.add_task()
        )

        self.add_button = tk.Button(
            inner,
            text="＋  Add task",
            command=self.add_task,
            bg=ACCENT,
            fg="white",
            activebackground=ACCENT_HOVER,
            activeforeground="white",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
            padx=17,
            pady=9
        )

        self.add_button.pack(side="right")

        self.add_button.bind(
            "<Enter>",
            lambda event: self.add_button.config(
                bg=ACCENT_HOVER
            )
        )

        self.add_button.bind(
            "<Leave>",
            lambda event: self.add_button.config(
                bg=ACCENT
            )
        )

    def clear_entry_hint(self, event=None):

        if self.entry.get() == "What needs to get done?":

            self.entry.delete(0, "end")
            self.entry.config(fg=INK)

    def restore_entry_hint(self, event=None):

        if not self.entry.get().strip():

            self.entry.delete(0, "end")

            self.entry.insert(
                0,
                "What needs to get done?"
            )

            self.entry.config(fg="#98A3B5")



    def build_stats(self, parent):

        row = tk.Frame(parent, bg=BG)

        row.pack(fill="x", pady=(0, 12))

        self.total_value = self.make_stat_card(
            row, "TOTAL TASKS", ACCENT
        )

        self.active_value = self.make_stat_card(
            row, "IN PROGRESS", PURPLE
        )

        self.done_value = self.make_stat_card(
            row, "COMPLETED", GREEN
        )

    def make_stat_card(self, parent, caption, accent):

        card = tk.Frame(
            parent,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        card.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 8)
        )

        tk.Frame(
            card,
            bg=accent,
            height=3
        ).pack(fill="x")

        body = tk.Frame(card, bg=PANEL)

        body.pack(
            fill="both",
            padx=12,
            pady=9
        )

        value = tk.Label(
            body,
            text="0",
            bg=PANEL,
            fg=INK,
            font=("Segoe UI", 21, "bold")
        )

        value.pack(anchor="w")

        tk.Label(
            body,
            text=caption,
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", pady=(1, 0))

        return value



    def build_progress_panel(self, parent):

        panel = tk.Frame(
            parent,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        panel.pack(fill="x", pady=(0, 13))

        top = tk.Frame(panel, bg=PANEL)

        top.pack(
            fill="x",
            padx=13,
            pady=(10, 7)
        )

        tk.Label(
            top,
            text="Daily progress",
            bg=PANEL,
            fg=INK,
            font=("Segoe UI", 10, "bold")
        ).pack(side="left")

        self.progress_text = tk.Label(
            top,
            text="0%",
            bg=PANEL,
            fg=ACCENT,
            font=("Segoe UI", 10, "bold")
        )

        self.progress_text.pack(side="right")

        self.progress_canvas = tk.Canvas(
            panel,
            height=9,
            bg="#EDF1F8",
            highlightthickness=0
        )

        self.progress_canvas.pack(
            fill="x",
            padx=13,
            pady=(0, 11)
        )

        self.progress_canvas.bind(
            "<Configure>",
            lambda event: self.update_stats()
        )



    def build_task_toolbar(self, parent):

        toolbar = tk.Frame(parent, bg=BG)
        toolbar.pack(fill="x", pady=(0, 8))

        left = tk.Frame(toolbar, bg=BG)
        left.pack(side="left")

        for name in ("All", "Active", "Completed"):

            button = tk.Button(
                left,
                text=name,
                command=lambda value=name: self.set_filter(value),
                relief="flat",
                bd=0,
                cursor="hand2",
                font=("Segoe UI", 9, "bold"),
                padx=11,
                pady=6
            )

            button.pack(
                side="left",
                padx=(0, 5)
            )

            self.filter_buttons[name] = button

        search_wrap = tk.Frame(
            toolbar,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        search_wrap.pack(side="right")

        tk.Label(
            search_wrap,
            text="⌕",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 14)
        ).pack(side="left", padx=(8, 2))

        self.search_entry = tk.Entry(
            search_wrap,
            textvariable=self.search_var,
            bg=PANEL,
            fg=INK,
            insertbackground=INK,
            relief="flat",
            width=19,
            font=("Segoe UI", 9)
        )

        self.search_entry.pack(
            side="left",
            ipady=7,
            padx=(1, 8)
        )



    def build_task_list(self, parent):

        heading = tk.Frame(parent, bg=BG)
        heading.pack(fill="x", pady=(1, 7))

        tk.Label(
            heading,
            text="Your tasks",
            bg=BG,
            fg=INK,
            font=("Segoe UI", 12, "bold")
        ).pack(side="left")

        self.result_label = tk.Label(
            heading,
            text="",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 8)
        )

        self.result_label.pack(
            side="left",
            padx=(9, 0),
            pady=3
        )

        tk.Button(
            heading,
            text="Clear completed",
            command=self.clear_completed,
            bg=BG,
            fg=RED,
            activebackground=RED_LIGHT,
            activeforeground=RED,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 8, "bold")
        ).pack(side="right", pady=1)

        list_shell = tk.Frame(parent, bg=BG)

        list_shell.pack(
            fill="both",
            expand=True
        )

        self.task_canvas = tk.Canvas(
            list_shell,
            bg=BG,
            highlightthickness=0
        )

        self.task_canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar = tk.Scrollbar(
            list_shell,
            orient="vertical",
            command=self.task_canvas.yview
        )

        scrollbar.pack(side="right", fill="y")

        self.task_canvas.configure(
            yscrollcommand=scrollbar.set
        )

        self.task_frame = tk.Frame(
            self.task_canvas,
            bg=BG
        )

        self.task_window = self.task_canvas.create_window(
            (0, 0),
            window=self.task_frame,
            anchor="nw"
        )

        self.task_frame.bind(
            "<Configure>",
            self.update_scroll_region
        )

        self.task_canvas.bind(
            "<Configure>",
            lambda event: self.task_canvas.itemconfigure(
                self.task_window,
                width=event.width
            )
        )

        # Mouse wheel support
        self.task_canvas.bind_all(
            "<MouseWheel>",
            self.on_mousewheel
        )

        self.task_canvas.bind_all(
            "<Button-4>",
            self.on_mousewheel_linux
        )

        self.task_canvas.bind_all(
            "<Button-5>",
            self.on_mousewheel_linux
        )

    def update_scroll_region(self, event=None):

        self.task_canvas.configure(
            scrollregion=self.task_canvas.bbox("all")
        )

    def on_mousewheel(self, event):

        if self.winfo_exists():

            self.task_canvas.yview_scroll(
                int(-event.delta / 120),
                "units"
            )

    def on_mousewheel_linux(self, event):

        if self.winfo_exists():

            direction = -1 if event.num == 4 else 1

            self.task_canvas.yview_scroll(
                direction,
                "units"
            )



    def completed_count(self):

        return sum(
            1 for task in self.tasks
            if task["done"]
        )

    def update_stats(self):

        total = len(self.tasks)
        completed = self.completed_count()
        active = total - completed

        percent = (
            round((completed / total) * 100)
            if total else 0
        )

        self.total_value.config(text=str(total))
        self.active_value.config(text=str(active))
        self.done_value.config(text=str(completed))

        self.progress_text.config(
            text=f"{percent}%"
        )

        self.progress_canvas.delete("all")

        width = self.progress_canvas.winfo_width()
        height = self.progress_canvas.winfo_height()

        if width > 1:

            fill_width = width * percent / 100

            self.progress_canvas.create_rectangle(
                0, 0,
                fill_width, height,
                fill=GREEN,
                outline=""
            )


    def set_filter(self, value):

        self.current_filter = value
        self.render_tasks()

    def refresh(self):

        self.update_stats()
        self.render_tasks()

    def render_tasks(self):

        for child in self.task_frame.winfo_children():
            child.destroy()

        query = self.search_var.get().strip().casefold()

        visible = []

        for index, task in enumerate(self.tasks):

            if (
                self.current_filter == "Active"
                and task["done"]
            ):
                continue

            if (
                self.current_filter == "Completed"
                and not task["done"]
            ):
                continue

            if (
                query
                and query not in task["text"].casefold()
            ):
                continue

            visible.append((index, task))

        # Update filter appearances
        for name, button in self.filter_buttons.items():

            selected = name == self.current_filter

            button.config(
                bg=ACCENT if selected else BG,
                fg="white" if selected else MUTED,
                activebackground=(
                    ACCENT_HOVER if selected else "#E8EDF7"
                ),
                activeforeground=(
                    "white" if selected else INK
                )
            )

        count = len(visible)

        self.result_label.config(
            text=(
                f"{count} item"
                if count == 1
                else f"{count} items"
            )
        )

        # Empty state
        if not visible:

            empty = tk.Frame(
                self.task_frame,
                bg=PANEL,
                highlightbackground=BORDER,
                highlightthickness=1
            )

            empty.pack(fill="x", pady=3)

            if not self.tasks:

                title = "Nothing on your list yet"
                subtitle = "Add a task above and make today count."

            elif query:

                title = "No matching tasks"
                subtitle = "Try another search phrase or change the filter."

            elif self.current_filter == "Active":

                title = "All caught up!"
                subtitle = "There are no pending tasks. Nice work."

            else:

                title = "No completed tasks yet"
                subtitle = "Completed tasks will appear here."

            tk.Label(
                empty,
                text="✦",
                bg=PANEL,
                fg=ACCENT,
                font=("Segoe UI", 23)
            ).pack(pady=(17, 3))

            tk.Label(
                empty,
                text=title,
                bg=PANEL,
                fg=INK,
                font=("Segoe UI", 11, "bold")
            ).pack()

            tk.Label(
                empty,
                text=subtitle,
                bg=PANEL,
                fg=MUTED,
                font=("Segoe UI", 9)
            ).pack(pady=(3, 17))

        else:

            for index, task in visible:
                self.make_task_row(index, task)

        self.update_scroll_region()
        self.update_stats()



    def make_task_row(self, index, task):

        done = task["done"]

        row = tk.Frame(
            self.task_frame,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        row.pack(fill="x", pady=3)

        # Completion button
        check = tk.Button(
            row,
            text="✓" if done else "○",
            command=lambda i=index: self.toggle_done(i),
            bg=GREEN_LIGHT if done else PANEL,
            fg=GREEN if done else "#8C9AAF",
            activebackground=(
                GREEN_LIGHT if done else "#F1F4FA"
            ),
            activeforeground=GREEN,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 13, "bold"),
            width=3
        )

        check.pack(
            side="left",
            padx=(9, 5),
            pady=8
        )

        # Task description
        text_color = "#98A3B5" if done else INK

        font = (
            ("Segoe UI", 10, "overstrike")
            if done
            else ("Segoe UI", 10)
        )

        label = tk.Label(
            row,
            text=task["text"],
            bg=PANEL,
            fg=text_color,
            font=font,
            anchor="w",
            justify="left",
            wraplength=420
        )

        label.pack(
            side="left",
            fill="x",
            expand=True,
            padx=5,
            pady=12
        )

        label.bind(
            "<Double-Button-1>",
            lambda event, i=index: self.edit_task(i)
        )

        # Edit button
        edit_button = tk.Button(
            row,
            text="Edit",
            command=lambda i=index: self.edit_task(i),
            bg=PANEL,
            fg=MUTED,
            activebackground="#EEF2FA",
            activeforeground=INK,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 8, "bold"),
            padx=8
        )

        edit_button.pack(
            side="right",
            padx=(2, 3),
            pady=7
        )

        # Delete button
        delete_button = tk.Button(
            row,
            text="×",
            command=lambda i=index: self.delete_task(i),
            bg=PANEL,
            fg=RED,
            activebackground=RED_LIGHT,
            activeforeground=RED,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 16),
            width=2
        )

        delete_button.pack(
            side="right",
            padx=(0, 7),
            pady=5
        )

        # Hover effect
        for widget in (row, label):

            widget.bind(
                "<Enter>",
                lambda event, r=row: r.config(
                    bg="#FAFBFF"
                )
            )

            widget.bind(
                "<Leave>",
                lambda event, r=row: r.config(
                    bg=PANEL
                )
            )



    def set_status(self, message, success=True):

        self.status_label.config(text=message)

        self.status_dot.config(
            fg=GREEN if success else RED
        )

    def persist(self, message):

        ok, error = save_tasks(self.tasks)

        if ok:

            self.set_status(message)

        else:

            self.set_status(
                f"Could not save tasks: {error}",
                success=False
            )



    def add_task(self):

        text = self.entry.get().strip()

        if text == "What needs to get done?":
            text = ""

        if not text:

            self.set_status(
                "Type a task first.",
                success=False
            )

            self.entry.focus_set()
            return

        self.tasks.append({
            "done": False,
            "text": text
        })

        self.entry.delete(0, "end")
        self.entry.config(fg=INK)

        self.current_filter = "All"
        self.search_var.set("")

        self.persist("Task added and saved.")

        self.refresh()

        self.entry.focus_set()

        self.task_canvas.yview_moveto(1.0)



    def toggle_done(self, index):

        if not 0 <= index < len(self.tasks):
            return

        self.tasks[index]["done"] = not self.tasks[index]["done"]

        message = (
            "Task completed. Well done!"
            if self.tasks[index]["done"]
            else "Task moved back to active."
        )

        self.persist(message)
        self.refresh()




    def delete_task(self, index):

        if not 0 <= index < len(self.tasks):
            return

        task_text = self.tasks[index]["text"]

        confirmed = messagebox.askyesno(
            "Delete task?",
            f"Remove this task?\n\n{task_text}",
            parent=self
        )

        if not confirmed:
            return

        del self.tasks[index]

        self.persist("Task deleted.")
        self.refresh()



    def edit_task(self, index):

        if not 0 <= index < len(self.tasks):
            return

        dialog = tk.Toplevel(self)

        dialog.title("Edit task")
        dialog.configure(bg=BG)
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()

        tk.Label(
            dialog,
            text="Edit your task",
            bg=BG,
            fg=INK,
            font=("Segoe UI", 13, "bold")
        ).pack(
            anchor="w",
            padx=18,
            pady=(17, 9)
        )

        entry = tk.Entry(
            dialog,
            width=48,
            bg=PANEL,
            fg=INK,
            insertbackground=INK,
            relief="flat",
            font=("Segoe UI", 10),
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=ACCENT
        )

        entry.pack(
            padx=18,
            ipady=9
        )

        entry.insert(
            0,
            self.tasks[index]["text"]
        )

        entry.select_range(0, "end")
        entry.focus_set()

        buttons = tk.Frame(dialog, bg=BG)
        buttons.pack(
            fill="x",
            padx=18,
            pady=15
        )

        def save_edit():

            new_text = entry.get().strip()

            if not new_text:

                messagebox.showwarning(
                    "Empty task",
                    "A task description cannot be empty.",
                    parent=dialog
                )

                return

            if 0 <= index < len(self.tasks):

                self.tasks[index]["text"] = new_text

                self.persist("Task updated and saved.")
                self.refresh()

            dialog.destroy()

        tk.Button(
            buttons,
            text="Cancel",
            command=dialog.destroy,
            bg="#E8EDF5",
            fg=INK,
            activebackground="#DCE4F0",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=7
        ).pack(side="right")

        tk.Button(
            buttons,
            text="Save changes",
            command=save_edit,
            bg=ACCENT,
            fg="white",
            activebackground=ACCENT_HOVER,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=7
        ).pack(
            side="right",
            padx=(0, 8)
        )

        dialog.bind(
            "<Return>",
            lambda event: save_edit()
        )

        dialog.bind(
            "<Escape>",
            lambda event: dialog.destroy()
        )

        dialog.update_idletasks()

        x = (
            self.winfo_rootx()
            + (self.winfo_width() - dialog.winfo_width()) // 2
        )

        y = (
            self.winfo_rooty()
            + (self.winfo_height() - dialog.winfo_height()) // 2
        )

        dialog.geometry(f"+{x}+{y}")



    def clear_completed(self):

        completed = self.completed_count()

        if completed == 0:

            self.set_status(
                "There are no completed tasks to clear."
            )

            return

        confirmed = messagebox.askyesno(
            "Clear completed tasks?",
            f"Permanently remove {completed} completed task(s)?",
            parent=self
        )

        if not confirmed:
            return

        self.tasks = [
            task for task in self.tasks
            if not task["done"]
        ]

        self.persist("Completed tasks cleared.")
        self.refresh()



    def on_close(self):

        ok, error = save_tasks(self.tasks)

        if not ok:

            close_anyway = messagebox.askyesno(
                "Could not save",
                f"Your latest changes could not be saved:\n"
                f"{error}\n\nClose anyway?",
                parent=self
            )

            if not close_anyway:
                return

        self.destroy()




if __name__ == "__main__":
    App().mainloop()
