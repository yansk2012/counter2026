import tkinter as tk
import json
import os

CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".counter_app_config.json")


class CounterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Счётчик")
        self.root.geometry("300x230")
        self.root.minsize(190, 120)

        self.counter_var = tk.IntVar(value=0)
        self.entry_var = tk.StringVar(value="0")
        self.topmost_var = tk.BooleanVar(value=False)
        self.save_on_exit_var = tk.BooleanVar(value=False)
        self.borderless_var = tk.BooleanVar(value=False)
        self.opacity_var = tk.DoubleVar(value=1.0)

        self.load_config()
        self.build_ui()
        self.apply_settings()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.bind("<Configure>", self.on_configure)

    # ---------- UI ----------
    def build_ui(self):
        self.display_frame = tk.Frame(self.root)
        self.display_frame.grid(row=0, column=0, sticky="nsew", pady=(2, 5))
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        self.display_label = tk.Label(
            self.display_frame, textvariable=self.counter_var,
            font=("Segoe UI", 40, "bold")
        )
        self.display_label.pack(expand=True)

        # Чекбокс без рамки, максимально в угол, без надписи
        self.borderless_check = tk.Checkbutton(
            self.root, variable=self.borderless_var,
            command=self.toggle_borderless
        )
        self.borderless_check.place(x=2, y=2, width=14, height=14)

        # Главные кнопки: +1 / 0 / -1
        self.button_frame = tk.Frame(self.root)
        self.button_frame.grid(row=1, column=0, sticky="ew", padx=5)
        for i in range(3):
            self.button_frame.grid_columnconfigure(i, weight=1)

        self.plus_btn = tk.Button(self.button_frame, text="+1", command=self.increment)
        self.zero_btn = tk.Button(self.button_frame, text="0", command=self.reset)
        self.minus_btn = tk.Button(self.button_frame, text="-1", command=self.decrement)

        self.plus_btn.grid(row=0, column=0, sticky="ew", padx=2, pady=4)
        self.zero_btn.grid(row=0, column=1, sticky="ew", padx=2, pady=4)
        self.minus_btn.grid(row=0, column=2, sticky="ew", padx=2, pady=4)

        # Доп. блок, скрывается на маленьком окне
        self.extra_frame = tk.Frame(self.root)
        self.extra_frame.grid(row=2, column=0, sticky="ew", padx=5, pady=(5, 0))

        set_row = tk.Frame(self.extra_frame)
        set_row.pack(fill="x", pady=2)
        self.entry = tk.Entry(set_row, textvariable=self.entry_var, width=8)
        self.entry.pack(side="left")
        self.entry.bind("<Return>", lambda e: self.apply_set())

        set_btn = tk.Button(set_row, text="Set", command=self.apply_set)
        set_btn.pack(side="left", padx=5, fill="x", expand=True)

        check_row = tk.Frame(self.extra_frame)
        check_row.pack(fill="x", pady=2)
        tk.Checkbutton(
            check_row, text="Поверх", variable=self.topmost_var,
            command=self.toggle_topmost
        ).pack(side="left")
        tk.Checkbutton(
            check_row, text="Сохр. при выходе", variable=self.save_on_exit_var
        ).pack(side="left", padx=5)

        opacity_row = tk.Frame(self.extra_frame)
        opacity_row.pack(fill="x", pady=2)
        tk.Label(opacity_row, text="Прозрачность:").pack(side="left")
        self.opacity_scale = tk.Scale(
            opacity_row, from_=0.2, to=1.0, resolution=0.05,
            orient="horizontal", showvalue=False,
            variable=self.opacity_var, command=self.on_opacity_change
        )
        self.opacity_scale.pack(side="left", fill="x", expand=True)

        # ФИКС: убираем tag toplevel-окна у слайдера,
        # чтобы клик/драг по нему не двигал окно
        tags = list(self.opacity_scale.bindtags())
        root_tag = str(self.root)
        if root_tag in tags:
            tags.remove(root_tag)
        self.opacity_scale.bindtags(tuple(tags))

        hint = tk.Label(
            self.extra_frame,
            text="Up/+ → +1   Down/- → -1   0/Space → сброс",
            font=("Segoe UI", 8)
        )
        hint.pack(pady=(4, 0))

        # Горячие клавиши
        self.root.bind("<Up>", lambda e: self.safe_shortcut(self.increment))
        self.root.bind("<KP_Add>", lambda e: self.safe_shortcut(self.increment))
        self.root.bind("<plus>", lambda e: self.safe_shortcut(self.increment))
        self.root.bind("<Down>", lambda e: self.safe_shortcut(self.decrement))
        self.root.bind("<KP_Subtract>", lambda e: self.safe_shortcut(self.decrement))
        self.root.bind("<minus>", lambda e: self.safe_shortcut(self.decrement))
        self.root.bind("<space>", lambda e: self.safe_shortcut(self.reset))
        self.root.bind("<Key-0>", lambda e: self.safe_shortcut(self.reset))

        # Драг окна (клик по цифре/фону) — работает как обычно,
        # кроме слайдера прозрачности (см. фикс выше)
        for w in (self.display_frame, self.display_label, self.root):
            w.bind("<ButtonPress-1>", self.start_move)
            w.bind("<B1-Motion>", self.do_move)

    # ---------- функционал ----------
    def safe_shortcut(self, func):
        if self.root.focus_get() is self.entry:
            return
        func()

    def increment(self):
        self.counter_var.set(self.counter_var.get() + 1)
        self.entry_var.set(str(self.counter_var.get()))
        self.root.focus_set()

    def decrement(self):
        self.counter_var.set(self.counter_var.get() - 1)
        self.entry_var.set(str(self.counter_var.get()))
        self.root.focus_set()

    def reset(self):
        self.counter_var.set(0)
        self.entry_var.set("0")
        self.root.focus_set()

    def apply_set(self):
        try:
            value = int(self.entry_var.get())
            self.counter_var.set(value)
        except ValueError:
            self.entry_var.set(str(self.counter_var.get()))

    def toggle_topmost(self):
        self.root.attributes("-topmost", self.topmost_var.get())

    def toggle_borderless(self):
        self.root.overrideredirect(self.borderless_var.get())
        self.root.attributes("-topmost", self.topmost_var.get())
        self.root.attributes("-alpha", self.opacity_var.get())

    def on_opacity_change(self, value):
        self.root.attributes("-alpha", float(value))

    # ---------- перетаскивание окна ----------
    def start_move(self, event):
        self._drag_x = event.x_root - self.root.winfo_x()
        self._drag_y = event.y_root - self.root.winfo_y()

    def do_move(self, event):
        x = event.x_root - self._drag_x
        y = event.y_root - self._drag_y
        self.root.geometry(f"+{x}+{y}")

    # ---------- адаптивный layout ----------
    def on_configure(self, event=None):
        h = self.root.winfo_height()
        if h < 160:
            self.extra_frame.grid_remove()
        else:
            self.extra_frame.grid()

    # ---------- конфиг ----------
    def load_config(self):
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.save_on_exit_var.set(data.get("save_on_exit", False))
                if self.save_on_exit_var.get():
                    self.counter_var.set(data.get("value", 0))
                    self.entry_var.set(str(self.counter_var.get()))
                    self.topmost_var.set(data.get("topmost", False))
                    self.borderless_var.set(data.get("borderless", False))
                    self.opacity_var.set(data.get("opacity", 1.0))
                    geom = data.get("geometry")
                    if geom:
                        self.root.geometry(geom)
            except Exception:
                pass

    def apply_settings(self):
        self.root.attributes("-topmost", self.topmost_var.get())
        self.root.attributes("-alpha", self.opacity_var.get())
        if self.borderless_var.get():
            self.root.overrideredirect(True)

    def on_close(self):
        if self.save_on_exit_var.get():
            data = {
                "value": self.counter_var.get(),
                "topmost": self.topmost_var.get(),
                "borderless": self.borderless_var.get(),
                "opacity": self.opacity_var.get(),
                "save_on_exit": True,
                "geometry": self.root.geometry(),
            }
            try:
                with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            except Exception:
                pass
        else:
            if os.path.exists(CONFIG_PATH):
                try:
                    os.remove(CONFIG_PATH)
                except Exception:
                    pass
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = CounterApp(root)
    root.mainloop()
