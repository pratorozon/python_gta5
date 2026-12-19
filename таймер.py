import tkinter as tk
from tkinter import messagebox, ttk
import threading
import time
from pynput import keyboard, mouse

# --- Палитра (из таимер.py) ---
BG        = "#0d1117"
PANEL     = "#161b22"
ENTRY_BG  = "#0b1a2a"
ENTRY_FG  = "#c9d1d9"
FG        = "#c9d1d9"
ACCENT    = "#1f6feb"
ACCENT_H  = "#388bfd"
BTN_BG    = "#21262d"
BTN_BG_H  = "#30363d"
BORDER    = "#30363d"
OK_FG     = "#3fb950"
WARN_FG   = "#d29922"
ERR_FG    = "#f85149"

FONT      = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_MONO = ("Consolas", 10)
FONT_BIG  = ("Segoe UI", 28, "bold")


# --- Хелперы ---
def make_btn(parent, text, command, primary=False, width=None):
    bg = ACCENT if primary else BTN_BG
    hover = ACCENT_H if primary else BTN_BG_H
    fg = "#ffffff" if primary else FG
    b = tk.Button(
        parent, text=text, command=command,
        bg=bg, fg=fg, activebackground=hover, activeforeground="#ffffff",
        relief="flat", bd=0, padx=12, pady=8,
        font=FONT_BOLD, cursor="hand2",
        highlightthickness=1, highlightbackground=BORDER,
    )
    if width:
        b.config(width=width)
    b.bind("<Enter>", lambda e: b.config(bg=hover))
    b.bind("<Leave>", lambda e: b.config(bg=bg))
    return b


def make_entry(parent, default="0", width=6):
    e = tk.Entry(
        parent, width=width, justify="center",
        bg=ENTRY_BG, fg=ENTRY_FG, insertbackground=ENTRY_FG,
        relief="flat", bd=0, font=FONT_MONO,
        highlightthickness=1, highlightbackground=BORDER,
        highlightcolor=ACCENT,
    )
    e.insert(0, default)
    return e


def human_time(total):
    d, rem = divmod(total, 86400)
    h, rem = divmod(rem, 3600)
    m, s = divmod(rem, 60)
    parts = []
    if d: parts.append(f"{d} д")
    if h: parts.append(f"{h} ч")
    if m: parts.append(f"{m} м")
    parts.append(f"{s:02d} с")
    return " ".join(parts)


def read_dhms(entries):
    try:
        d, h, m, s = (int(e.get() or 0) for e in entries)
        if min(d, h, m, s) < 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Ошибка", "Введите неотрицательные целые числа")
        return None
    return d, h, m, s


# --- Звук завершения (1-2 сек) ---
def play_finish_sound():
    """Проигрывает звук завершения ~1.5 сек через winsound (Windows)."""
    try:
        import winsound
        for _ in range(3):
            winsound.Beep(880, 250)
            winsound.Beep(660, 250)
    except Exception:
        try:
            import winsound
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        except Exception:
            pass


class TimerApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Таймер")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)
        self.root.option_add("*Font", FONT)

        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        # --- Состояние таймера ---
        self.total_seconds = 0
        self.remaining = 0
        self.running = False
        self.paused = False
        self._timer_thread = None
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        self._pause_event.set()

        # --- Бинды ---
        self.target_pause = None      # кнопка пауза/продолжить
        self.target_reset = None      # кнопка сброс/начать заново
        self.listening = False
        self.listening_for = None     # 'pause' или 'reset'
        self.listener = None
        self.mouse_listener = None

        self._build_ui()

        self.root.protocol("WM_DELETE_WINDOW", self.quit_app)
        self.root.mainloop()

    # ---------- UI ----------
    def _build_ui(self):
        card = tk.Frame(self.root, bg=PANEL, padx=16, pady=16,
                        highlightthickness=1, highlightbackground=BORDER)
        card.pack(fill="both", expand=True, padx=12, pady=12)

        tk.Label(card, text="⏱  ТАЙМЕР", bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 12, "bold")).pack(pady=(0, 10))

        # --- Ввод времени ---
        inp = tk.Frame(card, bg=PANEL)
        inp.pack(pady=(0, 8))

        labels = ["Дни", "Часы", "Минуты", "Секунды"]
        self.entries = []
        for i, text in enumerate(labels):
            tk.Label(inp, text=text, bg=PANEL, fg=FG, font=FONT).grid(
                row=0, column=i, padx=(0 if i == 0 else 6, 2), sticky="e")
            e = make_entry(inp, "0", width=5)
            e.grid(row=1, column=i, padx=2, ipady=3)
            self.entries.append(e)

        # --- Отображение времени ---
        self.time_var = tk.StringVar(value="00:00:00")
        self.time_label = tk.Label(
            card, textvariable=self.time_var, bg=BG, fg=ACCENT,
            font=FONT_BIG, padx=12, pady=6,
            highlightthickness=1, highlightbackground=BORDER
        )
        self.time_label.pack(fill="x", pady=(6, 4))

        self.status_var = tk.StringVar(value="Готов")
        self.status_lbl = tk.Label(
            card, textvariable=self.status_var, bg=PANEL, fg=FG,
            font=FONT, wraplength=420, justify="center"
        )
        self.status_lbl.pack(pady=(0, 8))

        # --- Кнопки управления ---
        ctrl = tk.Frame(card, bg=PANEL)
        ctrl.pack(fill="x", pady=(0, 8))
        for i in range(3):
            ctrl.columnconfigure(i, weight=1)

        self.start_btn = make_btn(ctrl, "▶ Старт", self.start_timer, primary=True)
        self.start_btn.grid(row=0, column=0, sticky="ew", padx=(0, 3))

        self.pause_btn = make_btn(ctrl, "⏸ Пауза", self.toggle_pause)
        self.pause_btn.grid(row=0, column=1, sticky="ew", padx=3)

        self.reset_btn = make_btn(ctrl, "⟲ Сброс", self.reset_timer)
        self.reset_btn.grid(row=0, column=2, sticky="ew", padx=(3, 0))

        # --- Бинд кнопок ---
        bind_frame = tk.Frame(card, bg=PANEL)
        bind_frame.pack(fill="x", pady=(4, 0))
        for i in range(2):
            bind_frame.columnconfigure(i, weight=1)

        # Бинд: пауза/продолжить
        pause_bind = tk.Frame(bind_frame, bg=PANEL)
        pause_bind.grid(row=0, column=0, sticky="ew", padx=(0, 3))

        make_btn(pause_bind, "⌨ Бинд: Пауза",
                 lambda: self.assign_key('pause')).pack(fill="x")
        self.pause_bind_var = tk.StringVar(value="—")
        tk.Label(pause_bind, textvariable=self.pause_bind_var, bg=PANEL, fg=FG,
                 font=("Segoe UI", 8), anchor="w").pack(fill="x")

        # Бинд: сброс/начать заново
        reset_bind = tk.Frame(bind_frame, bg=PANEL)
        reset_bind.grid(row=0, column=1, sticky="ew", padx=(3, 0))

        make_btn(reset_bind, "⌨ Бинд: Сброс",
                 lambda: self.assign_key('reset')).pack(fill="x")
        self.reset_bind_var = tk.StringVar(value="—")
        tk.Label(reset_bind, textvariable=self.reset_bind_var, bg=PANEL, fg=FG,
                 font=("Segoe UI", 8), anchor="w").pack(fill="x")

        # --- Подсказка ---
        tk.Label(
            card,
            text="Бинд «Пауза»: пауза/продолжить.  Бинд «Сброс»: сброс и запуск заново.",
            bg=PANEL, fg="#8b949e", font=("Segoe UI", 8),
            wraplength=420, justify="center"
        ).pack(pady=(8, 0))

    # ---------- Управление таймером ----------
    def _parse_time(self):
        dhm = read_dhms(self.entries)
        if dhm is None:
            return None
        d, h, m, s = dhm
        return d * 86400 + h * 3600 + m * 60 + s

    def start_timer(self):
        if self.running and not self.paused:
            return

        if self.paused:
            self.paused = False
            self._pause_event.set()
            self.status_var.set("▶ Продолжение")
            self.status_lbl.config(fg=OK_FG)
            self.pause_btn.config(text="⏸ Пауза")
            return

        total = self._parse_time()
        if total is None:
            return
        if total <= 0:
            messagebox.showerror("Ошибка", "Время должно быть больше нуля")
            return

        self.total_seconds = total
        self.remaining = total
        self.running = True
        self.paused = False
        self._stop_event.clear()
        self._pause_event.set()

        self._update_display()
        self.status_var.set("▶ Таймер запущен")
        self.status_lbl.config(fg=OK_FG)
        self.pause_btn.config(text="⏸ Пауза")
        self.start_btn.config(state="disabled")

        self._timer_thread = threading.Thread(target=self._timer_loop, daemon=True)
        self._timer_thread.start()

    def _timer_loop(self):
        last = time.monotonic()
        while self.remaining > 0 and not self._stop_event.is_set():
            # Если на паузе — ждём, но НЕ считаем это время
            if not self._pause_event.is_set():
                self._pause_event.wait()
                last = time.monotonic()  # сбрасываем отсчёт после паузы
                continue

            if self._stop_event.is_set():
                break

            now = time.monotonic()
            elapsed = now - last
            last = now
            self.remaining = max(0, self.remaining - elapsed)
            self.root.after(0, self._update_display)
            time.sleep(0.05)

        if not self._stop_event.is_set() and self.remaining <= 0:
            self.root.after(0, self._on_finish)

    def toggle_pause(self):
        if not self.running:
            return
        if self.paused:
            self.paused = False
            self._pause_event.set()
            self.status_var.set("▶ Продолжение")
            self.status_lbl.config(fg=OK_FG)
            self.pause_btn.config(text="⏸ Пауза")
        else:
            self.paused = True
            self._pause_event.clear()
            self.status_var.set("⏸ Пауза")
            self.status_lbl.config(fg=WARN_FG)
            self.pause_btn.config(text="▶ Продолжить")

    def reset_timer(self):
        self._stop_event.set()
        self._pause_event.set()
        self.running = False
        self.paused = False
        self.remaining = 0
        self.total_seconds = 0
        self.time_var.set("00:00:00")
        self.status_var.set("Готов")
        self.status_lbl.config(fg=FG)
        self.pause_btn.config(text="⏸ Пауза")
        self.start_btn.config(state="normal")

    def restart_timer(self):
        """Сброс + немедленный запуск заново с текущими значениями полей."""
        self.reset_timer()
        self.start_timer()

    def _on_finish(self):
        self.running = False
        self.paused = False
        self.time_var.set("00:00:00")
        self.status_var.set("⏰ ВРЕМЯ ВЫШЛО!")
        self.status_lbl.config(fg=ERR_FG)
        self.pause_btn.config(text="⏸ Пауза")
        self.start_btn.config(state="normal")
        threading.Thread(target=play_finish_sound, daemon=True).start()

    def _update_display(self):
        total = int(self.remaining + 0.999)
        d, rem = divmod(total, 86400)
        h, rem = divmod(rem, 3600)
        m, s = divmod(rem, 60)
        if d > 0:
            self.time_var.set(f"{d}д {h:02d}:{m:02d}:{s:02d}")
        else:
            self.time_var.set(f"{h:02d}:{m:02d}:{s:02d}")

    # ---------- Бинд кнопок ----------
    def assign_key(self, mode):
        """mode: 'pause' или 'reset'"""
        self.listening = True
        self.listening_for = mode

        if mode == 'pause':
            self.pause_bind_var.set("Нажми любую кнопку...")
        else:
            self.reset_bind_var.set("Нажми любую кнопку...")

        if self.listener:
            self.listener.stop()
        if self.mouse_listener:
            self.mouse_listener.stop()

        def on_press(key):
            if not self.listening:
                return False
            try:
                if hasattr(key, 'char') and key.char:
                    name = key.char
                else:
                    name = str(key).replace("Key.", "")
            except Exception:
                name = str(key)
            self._set_target(name, key)
            return False

        def on_click(x, y, button, pressed):
            if not self.listening or not pressed:
                return
            if self._is_over_window(x, y):
                return
            self._set_target(str(button).replace("Button.", "mouse_"), button)
            return False

        self.listener = keyboard.Listener(on_press=on_press)
        self.listener.start()
        self.mouse_listener = mouse.Listener(on_click=on_click)
        self.mouse_listener.start()

    def _set_target(self, name, raw):
        mode = self.listening_for
        self.listening = False
        self.listening_for = None

        if mode == 'pause':
            self.target_pause = raw
            self.pause_bind_var.set(f"Кнопка: {name}")
        else:
            self.target_reset = raw
            self.reset_bind_var.set(f"Кнопка: {name}")

        self._start_bind_listener()

    def _is_over_window(self, x, y):
        try:
            wx, wy = self.root.winfo_x(), self.root.winfo_y()
            ww, wh = self.root.winfo_width(), self.root.winfo_height()
            return wx <= x <= wx + ww and wy <= y <= wy + wh
        except Exception:
            return False

    def _start_bind_listener(self):
        """Общий слушатель для двух назначенных кнопок."""
        if self.listener:
            self.listener.stop()
        if self.mouse_listener:
            self.mouse_listener.stop()

        def on_press(key):
            try:
                if self.target_pause is not None and key == self.target_pause:
                    self.root.after(0, self._on_bind_pause)
                elif self.target_reset is not None and key == self.target_reset:
                    self.root.after(0, self._on_bind_reset)
            except Exception:
                pass

        def on_click(x, y, button, pressed):
            if not pressed:
                return
            if self._is_over_window(x, y):
                return
            if self.target_pause is not None and str(button) == str(self.target_pause):
                self.root.after(0, self._on_bind_pause)
            elif self.target_reset is not None and str(button) == str(self.target_reset):
                self.root.after(0, self._on_bind_reset)

        self.listener = keyboard.Listener(on_press=on_press)
        self.listener.start()
        self.mouse_listener = mouse.Listener(on_click=on_click)
        self.mouse_listener.start()

    def _on_bind_pause(self):
        """Бинд «Пауза»: пауза/продолжить. Если таймер не запущен — запускает."""
        if not self.running:
            self.start_timer()
        else:
            self.toggle_pause()

    def _on_bind_reset(self):
        """Бинд «Сброс»: сброс таймера и немедленный запуск заново."""
        self.restart_timer()

    # ---------- Выход ----------
    def quit_app(self):
        self._stop_event.set()
        self._pause_event.set()
        if self.listener:
            self.listener.stop()
        if self.mouse_listener:
            self.mouse_listener.stop()
        self.root.destroy()


if __name__ == "__main__":
    TimerApp()