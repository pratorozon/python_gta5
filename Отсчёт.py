import tkinter as tk
from tkinter import messagebox, ttk
import subprocess

# --- Палитра ---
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


# --- Хелперы ---
def make_btn(parent, text, command, primary=False):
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
    b.bind("<Enter>", lambda e: b.config(bg=hover))
    b.bind("<Leave>", lambda e: b.config(bg=bg))
    return b


def make_entry(parent, default="0"):
    e = tk.Entry(
        parent, width=8, justify="center",
        bg=ENTRY_BG, fg=ENTRY_FG, insertbackground=ENTRY_FG,
        relief="flat", bd=0, font=FONT_MONO,
        highlightthickness=1, highlightbackground=BORDER,
        highlightcolor=ACCENT,
    )
    e.insert(0, default)
    return e


def read_dhms(entries):
    try:
        d, h, m, s = (int(e.get() or 0) for e in entries)
        if min(d, h, m, s) < 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Ошибка", "Введите неотрицательные целые числа")
        return None
    return d, h, m, s


def human_time(total):
    d, rem = divmod(total, 86400)
    h, rem = divmod(rem, 3600)
    m, s = divmod(rem, 60)
    parts = []
    if d: parts.append(f"{d} д")
    if h: parts.append(f"{h} ч")
    if m: parts.append(f"{m} м")
    if s or not parts: parts.append(f"{s} с")
    return " ".join(parts)


def make_result_entry(parent, textvariable):
    return tk.Entry(
        parent, textvariable=textvariable, justify="center",
        state="readonly", readonlybackground="#05080d", fg="#58a6ff",
        relief="flat", bd=0, font=FONT_MONO,
        highlightthickness=1, highlightbackground=BORDER,
    )


# --- Вкладка 1: Shutdown Timer ---
def build_shutdown_tab(parent):
    card = tk.Frame(parent, bg=PANEL, padx=16, pady=16,
                    highlightthickness=1, highlightbackground=BORDER)
    card.pack(fill="both", expand=True, padx=16, pady=16)
    card.columnconfigure(0, weight=1)

    tk.Label(card, text="⏻  SHUTDOWN TIMER", bg=PANEL, fg=ACCENT,
             font=("Segoe UI", 12, "bold")).grid(
        row=0, column=0, columnspan=8, pady=(0, 12), sticky="ew")

    labels = ["Дни", "Часы", "Минуты", "Секунды"]
    entries = []
    for i, text in enumerate(labels):
        tk.Label(card, text=text, bg=PANEL, fg=FG, font=FONT).grid(
            row=1, column=i*2, sticky="e", padx=(0 if i == 0 else 8, 4))
        e = make_entry(card, "0")
        e.grid(row=1, column=i*2+1, padx=2, ipady=4, sticky="ew")
        entries.append(e)

    result_var = tk.StringVar()
    status_var = tk.StringVar()

    def calculate():
        dhm = read_dhms(entries)
        if dhm is None:
            return
        d, h, m, s = dhm
        total = d * 86400 + h * 3600 + m * 60 + s
        if total <= 0:
            messagebox.showerror("Ошибка", "Время должно быть больше нуля")
            return
        if total > 315360000:
            messagebox.showerror("Ошибка", "Максимум для shutdown — 315360000 сек (~10 лет)")
            return

        command = f"shutdown -s -t {total}"
        result_var.set(command)
        root.clipboard_clear()
        root.clipboard_append(command)
        root.update()

        if total > 86400:
            status_var.set(f"Скопировано ({total} сек.) ⚠ дольше суток — таймер сбросится при перезагрузке ПК")
            status_lbl.config(fg=WARN_FG)
        else:
            status_var.set(f"Скопировано в буфер ({total} сек.)")
            status_lbl.config(fg=OK_FG)

    def open_cmd():
        try:
            subprocess.Popen("start cmd", shell=True)
            status_var.set("CMD открыт. Вставьте команду (Ctrl+V) и нажмите Enter.")
            status_lbl.config(fg=OK_FG)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть CMD:\n{e}")

    def open_cmd_admin():
        try:
            subprocess.Popen(
                ['powershell', '-Command', 'Start-Process cmd -Verb RunAs'],
                shell=True
            )
            status_var.set("Запрос UAC отправлен. Подтвердите запуск CMD от админа.")
            status_lbl.config(fg=OK_FG)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть CMD от админа:\n{e}")

    make_btn(card, "Рассчитать и скопировать", calculate, primary=True)\
        .grid(row=2, column=0, columnspan=8, pady=(14, 8), sticky="ew")

    result_entry = make_result_entry(card, result_var)
    result_entry.grid(row=3, column=0, columnspan=8, pady=5, ipady=6, sticky="ew")

    btn_frame = tk.Frame(card, bg=PANEL)
    btn_frame.grid(row=4, column=0, columnspan=8, pady=(8, 4), sticky="ew")
    btn_frame.columnconfigure(0, weight=1)
    btn_frame.columnconfigure(1, weight=1)

    make_btn(btn_frame, "Открыть CMD", open_cmd)\
        .grid(row=0, column=0, sticky="ew", padx=(0, 4))
    make_btn(btn_frame, "Открыть CMD (админ)", open_cmd_admin)\
        .grid(row=0, column=1, sticky="ew", padx=(4, 0))

    status_lbl = tk.Label(card, textvariable=status_var, bg=PANEL, fg=OK_FG,
                          font=FONT, wraplength=440, justify="center")
    status_lbl.grid(row=5, column=0, columnspan=8, pady=(10, 0), sticky="ew")


# --- Вкладка 2: Секунды ---
def build_seconds_tab(parent):
    card = tk.Frame(parent, bg=PANEL, padx=16, pady=16,
                    highlightthickness=1, highlightbackground=BORDER)
    card.pack(fill="both", expand=True, padx=16, pady=16)
    card.columnconfigure(0, weight=1)

    tk.Label(card, text="⏱  РАСЧЁТ СЕКУНД", bg=PANEL, fg=ACCENT,
             font=("Segoe UI", 12, "bold")).grid(
        row=0, column=0, columnspan=8, pady=(0, 12), sticky="ew")

    labels = ["Дни", "Часы", "Минуты", "Секунды"]
    entries = []
    for i, text in enumerate(labels):
        tk.Label(card, text=text, bg=PANEL, fg=FG, font=FONT).grid(
            row=1, column=i*2, sticky="e", padx=(0 if i == 0 else 8, 4))
        e = make_entry(card, "0")
        e.grid(row=1, column=i*2+1, padx=2, ipady=4, sticky="ew")
        entries.append(e)

    result_var = tk.StringVar(value="")
    human_var = tk.StringVar(value="")
    status_var = tk.StringVar()

    def calculate_and_copy():
        dhm = read_dhms(entries)
        if dhm is None:
            return
        d, h, m, s = dhm
        total = d * 86400 + h * 3600 + m * 60 + s

        result_var.set(str(total))
        human_var.set(human_time(total))
        root.clipboard_clear()
        root.clipboard_append(str(total))
        root.update()
        status_var.set(f"Всего секунд: {total} — скопировано в буфер")
        status_lbl.config(fg=OK_FG)

    make_btn(card, "Скопировать результат", calculate_and_copy, primary=True)\
        .grid(row=2, column=0, columnspan=8, pady=(14, 8), sticky="ew")

    tk.Label(card, text="Итого секунд:", bg=PANEL, fg=FG, font=FONT)\
        .grid(row=3, column=0, columnspan=8, sticky="w", pady=(6, 0))

    result_entry = make_result_entry(card, result_var)
    result_entry.grid(row=4, column=0, columnspan=8, pady=5, ipady=6, sticky="ew")

    tk.Label(card, text="Человекочитаемо:", bg=PANEL, fg=FG, font=FONT)\
        .grid(row=5, column=0, columnspan=8, sticky="w", pady=(6, 0))

    human_entry = make_result_entry(card, human_var)
    human_entry.grid(row=6, column=0, columnspan=8, pady=5, ipady=6, sticky="ew")

    status_lbl = tk.Label(card, textvariable=status_var, bg=PANEL, fg=OK_FG,
                          font=FONT, wraplength=440, justify="center")
    status_lbl.grid(row=7, column=0, columnspan=8, pady=(10, 0), sticky="ew")


# --- Вкладка 3: Расчёт ---
def build_calc_tab(parent):
    card = tk.Frame(parent, bg=PANEL, padx=16, pady=16,
                    highlightthickness=1, highlightbackground=BORDER)
    card.pack(fill="both", expand=True, padx=16, pady=16)
    card.columnconfigure(0, weight=1)

    tk.Label(card, text="➕➖  РАСЧЁТ ВРЕМЕНИ", bg=PANEL, fg=ACCENT,
             font=("Segoe UI", 12, "bold")).grid(
        row=0, column=0, columnspan=8, pady=(0, 12), sticky="ew")

    labels = ["Дни", "Часы", "Минуты", "Секунды"]

    tk.Label(card, text="Исходное время:", bg=PANEL, fg=FG, font=FONT_BOLD)\
        .grid(row=1, column=0, columnspan=8, sticky="w", pady=(0, 4))

    base_entries = []
    for i, text in enumerate(labels):
        tk.Label(card, text=text, bg=PANEL, fg=FG, font=FONT).grid(
            row=2, column=i*2, sticky="e", padx=(0 if i == 0 else 8, 4))
        e = make_entry(card, "0")
        e.grid(row=2, column=i*2+1, padx=2, ipady=4, sticky="ew")
        base_entries.append(e)

    tk.Label(card, text="Прибавить / вычесть:", bg=PANEL, fg=FG, font=FONT_BOLD)\
        .grid(row=3, column=0, columnspan=8, sticky="w", pady=(12, 4))

    delta_entries = []
    for i, text in enumerate(labels):
        tk.Label(card, text=text, bg=PANEL, fg=FG, font=FONT).grid(
            row=4, column=i*2, sticky="e", padx=(0 if i == 0 else 8, 4))
        e = make_entry(card, "0")
        e.grid(row=4, column=i*2+1, padx=2, ipady=4, sticky="ew")
        delta_entries.append(e)

    op_var = tk.StringVar(value="add")
    op_frame = tk.Frame(card, bg=PANEL)
    op_frame.grid(row=5, column=0, columnspan=8, pady=(12, 4), sticky="ew")
    op_frame.columnconfigure(0, weight=1)
    op_frame.columnconfigure(1, weight=1)

    tk.Radiobutton(
        op_frame, text="Прибавить", variable=op_var, value="add",
        bg=PANEL, fg=FG, selectcolor=ENTRY_BG,
        activebackground=PANEL, activeforeground=FG,
        font=FONT, highlightthickness=0, bd=0,
    ).grid(row=0, column=0, sticky="w")

    tk.Radiobutton(
        op_frame, text="Вычесть", variable=op_var, value="sub",
        bg=PANEL, fg=FG, selectcolor=ENTRY_BG,
        activebackground=PANEL, activeforeground=FG,
        font=FONT, highlightthickness=0, bd=0,
    ).grid(row=0, column=1, sticky="e")

    result_human_var = tk.StringVar(value="")
    result_sec_var = tk.StringVar(value="")
    status_var = tk.StringVar()

    def calculate():
        base = read_dhms(base_entries)
        if base is None:
            return
        delta = read_dhms(delta_entries)
        if delta is None:
            return

        bd, bh, bm, bs = base
        dd, dh, dm, ds = delta

        base_total = bd * 86400 + bh * 3600 + bm * 60 + bs
        delta_total = dd * 86400 + dh * 3600 + dm * 60 + ds

        if op_var.get() == "add":
            total = base_total + delta_total
        else:
            total = base_total - delta_total
            if total < 0:
                messagebox.showerror("Ошибка", "Результат не может быть отрицательным")
                return

        result_sec_var.set(str(total))
        result_human_var.set(human_time(total))
        status_var.set(f"Готово: {human_time(total)} ({total} сек.)")
        status_lbl.config(fg=OK_FG)

    make_btn(card, "Рассчитать", calculate, primary=True)\
        .grid(row=6, column=0, columnspan=8, pady=(14, 8), sticky="ew")

    tk.Label(card, text="Итог (человекочитаемо):", bg=PANEL, fg=FG, font=FONT)\
        .grid(row=7, column=0, columnspan=8, sticky="w", pady=(6, 0))

    result_human_entry = make_result_entry(card, result_human_var)
    result_human_entry.grid(row=8, column=0, columnspan=8, pady=5, ipady=6, sticky="ew")

    tk.Label(card, text="Итог (секунды):", bg=PANEL, fg=FG, font=FONT)\
        .grid(row=9, column=0, columnspan=8, sticky="w", pady=(6, 0))

    result_sec_entry = make_result_entry(card, result_sec_var)
    result_sec_entry.grid(row=10, column=0, columnspan=8, pady=5, ipady=6, sticky="ew")

    def copy_result():
        val = result_sec_var.get()
        if not val:
            messagebox.showwarning("Внимание", "Сначала выполните расчёт")
            return
        root.clipboard_clear()
        root.clipboard_append(val)
        root.update()
        status_var.set(f"Итог ({val} сек.) скопирован в буфер")
        status_lbl.config(fg=OK_FG)

    make_btn(card, "Взять итог в буфер", copy_result)\
        .grid(row=11, column=0, columnspan=8, pady=(8, 4), sticky="ew")

    status_lbl = tk.Label(card, textvariable=status_var, bg=PANEL, fg=OK_FG,
                          font=FONT, wraplength=440, justify="center")
    status_lbl.grid(row=12, column=0, columnspan=8, pady=(10, 0), sticky="ew")


# --- Окно ---
root = tk.Tk()
root.title("Shutdown Timer")
root.resizable(False, False)
root.configure(bg=BG)
root.option_add("*Font", FONT)

style = ttk.Style()
try:
    style.theme_use("clam")
except tk.TclError:
    pass

style.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(0, 0, 0, 0))
style.configure("TNotebook.Tab",
                background=BTN_BG,
                foreground=FG,
                padding=(16, 6),
                font=FONT_BOLD,
                borderwidth=0)
style.map("TNotebook.Tab",
          background=[("selected", ACCENT), ("!selected", BTN_BG)],
          foreground=[("selected", "#ffffff"), ("!selected", FG)],
          padding=[("selected", (16, 10)), ("!selected", (16, 6))],
          expand=[("selected", (0, 0, 0, 0)), ("!selected", (0, 0, 0, 0))])

notebook = ttk.Notebook(root)
notebook.pack(padx=8, pady=8, fill="both", expand=True)

tab1 = tk.Frame(notebook, bg=BG)
tab2 = tk.Frame(notebook, bg=BG)
tab3 = tk.Frame(notebook, bg=BG)
notebook.add(tab1, text="Shutdown")
notebook.add(tab2, text="Секунды")
notebook.add(tab3, text="Расчёт")

build_shutdown_tab(tab1)
build_seconds_tab(tab2)
build_calc_tab(tab3)

# Одинаковый минимальный размер для всех вкладок
root.minsize(520, 560)

# Центрирование окна
root.update_idletasks()
w, h = root.winfo_width(), root.winfo_height()
sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry(f"+{(sw-w)//2}+{(sh-h)//2}")

root.mainloop()