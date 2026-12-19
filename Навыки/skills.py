import tkinter as tk
from tkinter import ttk, messagebox, colorchooser
import json
import os
import math
import sys
import ctypes

# --- Настройки ---
try:
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    SCRIPT_DIR = os.path.dirname(os.path.abspath(sys.argv[0]))

DATA_FILE = os.path.join(SCRIPT_DIR, "skills_config.json")

# --- Цвета по умолчанию (из таймер.py) ---
DEFAULT_COLORS = {
    "bg": "#0d1117",
    "panel": "#161b22",
    "entry_bg": "#0b1a2a",
    "entry_fg": "#c9d1d9",
    "fg": "#c9d1d9",
    "accent": "#1f6feb",
    "accent_h": "#388bfd",
    "btn_bg": "#21262d",
    "btn_bg_h": "#30363d",
    "border": "#30363d",
    "ok": "#3fb950",
    "warn": "#d29922",
    "err": "#f85149",
}

COLOR_META = [
    ("bg",       "Фон окна",                 "Основной фон приложения и вкладок"),
    ("panel",    "Панель / карточка",        "Фон карточек навыков и панелей"),
    ("border",   "Рамки",                    "Границы карточек, полей и разделителей"),
    ("fg",       "Основной текст",           "Названия, подписи, обычный текст"),
    ("accent",   "Акцент",                   "Вкладки, кнопка «Сохранить», дуга «в процессе»"),
    ("accent_h", "Акцент (наведение)",       "Подсветка акцента при наведении/активности"),
    ("ok",       "Прокачан",                 "Рамка, бейдж, круг и текст прокачанного навыка"),
    ("warn",     "Предупреждение",           "Строка «ещё N (д: M)»"),
    ("err",      "Ошибка / сброс",           "Кнопка «Сбросить ВСЁ»"),
    ("entry_bg", "Поле ввода (фон)",         "Фон полей ввода опыта и комбобоксов"),
    ("entry_fg", "Поле ввода (текст)",       "Текст в полях ввода"),
    ("btn_bg",   "Кнопки (фон)",             "Фон обычных кнопок (-, +, MAX, ?)"),
    ("btn_bg_h", "Кнопки (наведение)",       "Фон кнопок при наведении/активности"),
]

FONT_FAMILY = "Segoe UI"
FONT_MONO   = "Consolas"

SKILLS = {
    "Рыбак": {"reqs": [25, 75, 200, 400, 600, 1000], "desc": "Профессия. 3, 4, 5, 6 уровни открывают больше рыбы."},
    "Охотник": {"reqs": [100, 150, 200, 250, 300], "desc": "Профессия. Каждый уровень повышает мин. качество шкур.\nШанс сохранить прочность разделочного ножа."},
    "Кладоискатель": {"reqs": [100, 200, 300, 400, 500], "desc": "Профессия. Каждый уровень снижает шанс найти хлам.\n+10% к цене сдачи сокровищ за уровень."},
    "Фермер": {"reqs": [500, 500, 1000, 1000, 1500], "desc": "Профессия. Рост оплаты каждый уровень.\n2 ур. — трактор для прополки.\n3 ур. — посадка пшеницы и сбор на комбайне.\n5 ур. — самолёт для распыления химикатов."},
    "Строитель": {"reqs": [1500, 2250, 3000, 3750, 4500], "desc": "Профессия. Рост оплаты каждый уровень.\n3 ур. — работа на грузоподъёмнике."},
    "Шахтер": {"reqs": [1000, 1500, 2000, 2500, 3000], "desc": "Профессия. Рост оплаты каждый уровень.\n3 ур. — работа на бульдозере."},
    "Работник порта": {"reqs": [1500, 2250, 3000, 3750, 4500], "desc": "Профессия. Рост оплаты каждый уровень.\n3 ур. — работа на контейнерном погрузчике."},
    "Таксист": {"reqs": [100, 200, 300, 400, 500], "desc": "Профессия. Постепенный тюнинг авто каждый уровень.\n1 ур. — BF Olivia A7\n2 ур. — Benefactor Schafter\n3 ур. — Enus Deit\n4 ур. — Benefactor E-Series 63 W213\n5 ур. — Benefactor S-series W223, работа на личном авто."},
    "Водолаз": {"reqs": [85, 170, 255, 340, 425], "desc": "Профессия. Рост оплаты каждый уровень.\n3 ур. — работа в озере Сэнди-Шорс.\n5 ур. — работа на батискафе."},
    "Инкассатор": {"reqs": [40, 80, 120, 160, 200], "desc": "Профессия. Рост оплаты каждый уровень."},
    "Водитель автобуса": {"reqs": [35, 75, 105, 135, 175], "desc": "Профессия. Рост оплаты каждый уровень.\nНовые маршруты каждый уровень."},
    "Механик": {"reqs": [40, 80, 120, 160, 200], "desc": "Профессия. Постепенный тюнинг авто каждый уровень.\n5 ур. — работа на машине-эвакуаторе."},
    "Пожарный": {"reqs": [250, 200, 750, 1000, 1250], "desc": "Профессия. Рост оплаты каждый уровень."},
    "Дальнобойщик": {"reqs": [40, 80, 120, 160, 200], "desc": "Профессия. Рост оплаты каждый уровень."},
    "Доставщик": {"reqs": [100, 200, 300, 400, 500], "desc": "Профессия. Рост оплаты каждый уровень.\n5 ур. — нумерация оптимального маршрута."},
    "Почтальон": {"reqs": [140, 280, 420, 560, 700], "desc": "Профессия. +100$ за посылки на почте за уровень.\n5 ур. — работа на своём велосипеде или мотоцикле."},
    "Электрик": {"reqs": [650, 1300, 1950, 2600, 3250], "desc": "Профессия. 2 ур. — выезд на подстанции (трансформаторы).\n3 ур. — починка фонарей."},
    "Подрядчик": {"reqs": [10, 20, 30, 40, 50], "desc": "Профессия. +2% к шансу закрытия контракта за уровень."},
}

SKILLS_LIST = list(SKILLS.keys())
COLUMNS = 3
CARD_W = 392
CARD_H = 104

# --- Эталонная заготовка конфига ---
DEFAULT_CONFIG = {
    "__globals__": {
        "vip": False,
        "x2": False,
        "font_size": 9,
        "colors": dict(DEFAULT_COLORS),
    },
}
for _name in SKILLS_LIST:
    DEFAULT_CONFIG[_name] = {"level": 0, "current": 0}


def validate_color(value):
    """Возвращает нормализованный #rrggbb или None."""
    if not isinstance(value, str):
        return None
    s = value.strip()
    if not s.startswith("#"):
        s = "#" + s
    if len(s) == 4:  # #rgb
        s = "#" + "".join(ch * 2 for ch in s[1:])
    if len(s) != 7:
        return None
    try:
        int(s[1:], 16)
    except ValueError:
        return None
    return s.lower()


def parse_color_input(text):
    """Принимает #rrggbb, #rgb, rrggbb, r,g,b или r g b. Возвращает #rrggbb или None."""
    if text is None:
        return None
    s = text.strip()
    # RGB
    if "," in s or (" " in s and "#" not in s):
        parts = [p.strip() for p in s.replace(",", " ").split() if p.strip()]
        if len(parts) == 3:
            try:
                r, g, b = (int(p) for p in parts)
                if all(0 <= v <= 255 for v in (r, g, b)):
                    return f"#{r:02x}{g:02x}{b:02x}"
            except ValueError:
                return None
        return None
    return validate_color(s)


class ColorEditDialog:
    def __init__(self, parent, key, title, desc, current_hex):
        self.key = key
        self.result = None
        self.current = current_hex

        self.top = tk.Toplevel(parent)
        self.top.title(f"Цвет: {title}")
        self.top.configure(bg=DEFAULT_COLORS["bg"])
        self.top.resizable(False, False)
        self.top.transient(parent)
        self.top.grab_set()

        bg = DEFAULT_COLORS["bg"]
        panel = DEFAULT_COLORS["panel"]
        fg = DEFAULT_COLORS["fg"]
        border = DEFAULT_COLORS["border"]
        entry_bg = DEFAULT_COLORS["entry_bg"]
        accent = DEFAULT_COLORS["accent"]

        body = tk.Frame(self.top, bg=panel, padx=16, pady=14,
                        highlightthickness=1, highlightbackground=border)
        body.pack(padx=12, pady=12, fill="both", expand=True)

        tk.Label(body, text=title, bg=panel, fg=fg,
                 font=(FONT_FAMILY, 12, "bold")).pack(anchor="w")
        tk.Label(body, text=desc, bg=panel, fg=fg,
                 font=(FONT_FAMILY, 9)).pack(anchor="w", pady=(2, 10))

        top_row = tk.Frame(body, bg=panel)
        top_row.pack(fill="x", pady=(0, 10))

        self.swatch = tk.Canvas(top_row, width=72, height=48, bg=current_hex,
                                highlightthickness=1, highlightbackground=border)
        self.swatch.pack(side="left")

        self.hex_var = tk.StringVar(value=current_hex)
        self.rgb_var = tk.StringVar(value=self._hex_to_rgb(current_hex))

        right = tk.Frame(top_row, bg=panel)
        right.pack(side="left", fill="x", expand=True, padx=(12, 0))

        r1 = tk.Frame(right, bg=panel)
        r1.pack(fill="x", pady=2)
        tk.Label(r1, text="HEX:", bg=panel, fg=fg, width=5, anchor="w").pack(side="left")
        e_hex = tk.Entry(r1, textvariable=self.hex_var, width=14, font=(FONT_MONO, 10),
                         bg=entry_bg, fg=fg, insertbackground=fg,
                         relief="flat", highlightthickness=1,
                         highlightbackground=border, highlightcolor=accent)
        e_hex.pack(side="left", padx=(4, 0))
        e_hex.bind("<KeyRelease>", self._on_hex_changed)

        r2 = tk.Frame(right, bg=panel)
        r2.pack(fill="x", pady=2)
        tk.Label(r2, text="RGB:", bg=panel, fg=fg, width=5, anchor="w").pack(side="left")
        e_rgb = tk.Entry(r2, textvariable=self.rgb_var, width=14, font=(FONT_MONO, 10),
                         bg=entry_bg, fg=fg, insertbackground=fg,
                         relief="flat", highlightthickness=1,
                         highlightbackground=border, highlightcolor=accent)
        e_rgb.pack(side="left", padx=(4, 0))
        e_rgb.bind("<KeyRelease>", self._on_rgb_changed)

        btn_row = tk.Frame(body, bg=panel)
        btn_row.pack(fill="x", pady=(6, 12))

        tk.Button(btn_row, text="Палитра…", command=self._pick_from_palette,
                  bg=DEFAULT_COLORS["btn_bg"], fg=fg, relief="flat",
                  font=(FONT_FAMILY, 9, "bold"), cursor="hand2",
                  activebackground=DEFAULT_COLORS["btn_bg_h"],
                  activeforeground=fg, padx=10, pady=6).pack(side="left")

        tk.Button(btn_row, text="Сброс к стандарту", command=self._reset_default,
                  bg=DEFAULT_COLORS["btn_bg"], fg=fg, relief="flat",
                  font=(FONT_FAMILY, 9, "bold"), cursor="hand2",
                  activebackground=DEFAULT_COLORS["btn_bg_h"],
                  activeforeground=fg, padx=10, pady=6).pack(side="left", padx=(6, 0))

        actions = tk.Frame(body, bg=panel)
        actions.pack(fill="x")

        tk.Button(actions, text="Применить", command=self._apply,
                  bg=accent, fg="#ffffff", relief="flat",
                  font=(FONT_FAMILY, 9, "bold"), cursor="hand2",
                  activebackground=DEFAULT_COLORS["accent_h"],
                  activeforeground="#ffffff", padx=14, pady=6).pack(side="right")
        tk.Button(actions, text="Отмена", command=self._cancel,
                  bg=DEFAULT_COLORS["btn_bg"], fg=fg, relief="flat",
                  font=(FONT_FAMILY, 9, "bold"), cursor="hand2",
                  activebackground=DEFAULT_COLORS["btn_bg_h"],
                  activeforeground=fg, padx=14, pady=6).pack(side="right", padx=(0, 6))

        self.top.bind("<Escape>", lambda e: self._cancel())
        self.top.bind("<Return>", lambda e: self._apply())

        self.top.update_idletasks()
        try:
            px = parent.winfo_rootx() + (parent.winfo_width() - self.top.winfo_width()) // 2
            py = parent.winfo_rooty() + (parent.winfo_height() - self.top.winfo_height()) // 2
            self.top.geometry(f"+{max(0, px)}+{max(0, py)}")
        except Exception:
            pass

        self.top.wait_window()

    @staticmethod
    def _hex_to_rgb(h):
        h = validate_color(h)
        if not h:
            return ""
        return f"{int(h[1:3], 16)}, {int(h[3:5], 16)}, {int(h[5:7], 16)}"

    def _set_preview(self, hexval):
        self.current = hexval
        self.swatch.config(bg=hexval)

    def _on_hex_changed(self, event=None):
        v = validate_color(self.hex_var.get())
        if v:
            self._set_preview(v)
            self.rgb_var.set(self._hex_to_rgb(v))

    def _on_rgb_changed(self, event=None):
        v = parse_color_input(self.rgb_var.get())
        if v:
            self._set_preview(v)
            self.hex_var.set(v)

    def _pick_from_palette(self):
        try:
            rgb, hx = colorchooser.askcolor(color=self.current,
                                            parent=self.top,
                                            title="Выберите цвет")
        except Exception:
            rgb, hx = None, None
        if hx:
            hx = validate_color(hx)
            if hx:
                self.hex_var.set(hx)
                self.rgb_var.set(self._hex_to_rgb(hx))
                self._set_preview(hx)

    def _reset_default(self):
        hx = DEFAULT_COLORS.get(self.key, self.current)
        self.hex_var.set(hx)
        self.rgb_var.set(self._hex_to_rgb(hx))
        self._set_preview(hx)

    def _apply(self):
        v = validate_color(self.hex_var.get())
        if not v:
            v = parse_color_input(self.rgb_var.get())
        if not v:
            messagebox.showerror("Ошибка", "Некорректный цвет. Введите #RRGGBB или R,G,B",
                                 parent=self.top)
            return
        self.result = v
        self.top.destroy()

    def _cancel(self):
        self.result = None
        self.top.destroy()


class SkillRow:
    def __init__(self, parent, name, app, level, current, on_change_cb=None):
        self.name = name
        self.app = app
        self.reqs = SKILLS[name]["reqs"]
        self.max_level = len(self.reqs)
        self.level = level
        self.current_val = current
        self.on_change_cb = on_change_cb
        self.is_maxed = (self.level == self.max_level)
        self._updating = False

        c = self.app.colors

        self.frame = tk.Frame(parent, relief="flat", borderwidth=0, bg=c["panel"],
                              width=380, height=96,
                              highlightthickness=1, highlightbackground=c["border"])
        self.frame.pack_propagate(False)

        self.icon_canvas = tk.Canvas(self.frame, width=54, height=54, bg=c["panel"],
                                     highlightthickness=0)
        self.icon_canvas.pack(side="left", padx=(10, 10), pady=10)
        self.icon_canvas.create_oval(4, 4, 50, 50, outline=c["border"], width=4, tags="bg_ring")
        self.icon_canvas.create_arc(4, 4, 50, 50, start=90, extent=0, style="arc",
                                    outline=c["accent"], width=4, tags="prog_arc")
        self.icon_canvas.create_text(27, 27, text=name[0], fill=c["accent"],
                                     font=(FONT_FAMILY, 16, "bold"), tags="letter")

        self.content = tk.Frame(self.frame, bg=c["panel"])
        self.content.pack(side="left", fill="both", expand=True, pady=8, padx=(0, 8))

        self.top_row = tk.Frame(self.content, bg=c["panel"])
        self.top_row.pack(fill="x", anchor="w")

        self.lbl_badge = tk.Label(self.top_row, bg=c["btn_bg"], fg=c["fg"],
                                  font=self.get_font("bold"))
        self.lbl_badge.pack(side="left")

        self.lbl_title = tk.Label(self.top_row, text=name, bg=c["panel"], fg=c["fg"],
                                  font=self.get_font("bold"))
        self.lbl_title.pack(side="left", padx=(8, 0))

        self.btn_help = tk.Button(self.top_row, text="?", command=self.show_help,
                                  bg=c["panel"], fg=c["fg"], relief="flat",
                                  font=self.get_font("bold"), cursor="hand2",
                                  activebackground=c["panel"], activeforeground=c["accent_h"],
                                  bd=0, highlightthickness=0)
        self.btn_help.pack(side="right")

        self.bottom_row = tk.Frame(self.content, bg=c["panel"])
        self.bottom_row.pack(fill="x", anchor="w", pady=(4, 0))

        self.cmb_level = ttk.Combobox(self.bottom_row,
                                      values=list(range(0, self.max_level + 1)),
                                      width=2, state="readonly",
                                      font=self.get_font("normal"))
        self.cmb_level.pack(side="left")
        self.cmb_level.bind("<<ComboboxSelected>>", self.on_level_change)

        self.lbl_xp = tk.Label(self.bottom_row, text="Опыт:", bg=c["panel"], fg=c["fg"],
                               font=self.get_font("normal"))
        self.lbl_xp.pack(side="left", padx=(4, 2))

        self.entry_cur = tk.Entry(self.bottom_row, width=4, justify="center",
                                  font=self.get_font("normal"),
                                  bg=c["entry_bg"], fg=c["entry_fg"],
                                  insertbackground=c["entry_fg"],
                                  relief="flat", bd=0,
                                  highlightthickness=1, highlightbackground=c["border"],
                                  highlightcolor=c["accent"])
        self.entry_cur.pack(side="left")
        self.entry_cur.bind("<KeyRelease>", self.on_xp_typed)
        self.entry_cur.bind("<FocusOut>", self.on_xp_focus_out)

        self.btn_minus = tk.Button(self.bottom_row, text="-",
                                   command=lambda: self.quick_change(-1),
                                   bg=c["btn_bg"], fg=c["fg"], relief="flat", width=1,
                                   font=self.get_font("bold"), cursor="hand2",
                                   activebackground=c["btn_bg_h"], activeforeground=c["fg"])
        self.btn_minus.pack(side="left", padx=(2, 1))
        self.btn_plus = tk.Button(self.bottom_row, text="+",
                                  command=lambda: self.quick_change(1),
                                  bg=c["btn_bg"], fg=c["fg"], relief="flat", width=1,
                                  font=self.get_font("bold"), cursor="hand2",
                                  activebackground=c["btn_bg_h"], activeforeground=c["fg"])
        self.btn_plus.pack(side="left")

        self.btn_max = tk.Button(self.bottom_row, text="MAX", command=self.set_max,
                                 bg=c["btn_bg"], fg=c["ok"], relief="flat",
                                 font=self.get_font("bold"), cursor="hand2",
                                 activebackground=c["btn_bg_h"], activeforeground=c["ok"])
        self.btn_max.pack(side="left", padx=(2, 0))

        self.lbl_result = tk.Label(self.bottom_row, text="", bg=c["panel"], fg=c["warn"],
                                   font=self.get_font("normal"))
        self.lbl_result.pack(side="left", padx=(6, 0))

        self.entry_cur.insert(0, str(self.current_val))
        self.cmb_level.set(self.level)
        self.update_ui()

    def get_font(self, weight="normal"):
        size = int(self.app.font_scale.get())
        return (FONT_FAMILY, size, weight)

    def update_fonts(self):
        f_norm = self.get_font("normal")
        f_bold = self.get_font("bold")
        self.lbl_badge.config(font=f_bold)
        self.lbl_title.config(font=f_bold)
        self.btn_help.config(font=f_bold)
        self.cmb_level.config(font=f_norm)
        self.lbl_xp.config(font=f_norm)
        self.entry_cur.config(font=(FONT_MONO, int(self.app.font_scale.get())))
        self.btn_minus.config(font=f_bold)
        self.btn_plus.config(font=f_bold)
        self.btn_max.config(font=(FONT_FAMILY, max(6, int(self.app.font_scale.get()) - 2), "bold"))
        self.lbl_result.config(font=f_norm)
        self.icon_canvas.itemconfig("letter",
            font=(FONT_FAMILY, max(10, int(self.app.font_scale.get()) + 6), "bold"))

    def apply_colors(self):
        c = self.app.colors
        self.frame.config(bg=c["panel"], highlightbackground=c["border"])
        self.icon_canvas.config(bg=c["panel"])
        self.content.config(bg=c["panel"])
        self.top_row.config(bg=c["panel"])
        self.bottom_row.config(bg=c["panel"])
        self.lbl_badge.config(bg=c["btn_bg"], fg=c["fg"])
        self.lbl_title.config(bg=c["panel"], fg=c["fg"])
        self.btn_help.config(bg=c["panel"], fg=c["fg"],
                             activebackground=c["panel"], activeforeground=c["accent_h"])
        self.lbl_xp.config(bg=c["panel"], fg=c["fg"])
        self.entry_cur.config(bg=c["entry_bg"], fg=c["entry_fg"],
                              insertbackground=c["entry_fg"],
                              highlightbackground=c["border"], highlightcolor=c["accent"])
        self.btn_minus.config(bg=c["btn_bg"], fg=c["fg"],
                              activebackground=c["btn_bg_h"], activeforeground=c["fg"])
        self.btn_plus.config(bg=c["btn_bg"], fg=c["fg"],
                             activebackground=c["btn_bg_h"], activeforeground=c["fg"])
        self.btn_max.config(bg=c["btn_bg"], fg=c["ok"],
                            activebackground=c["btn_bg_h"], activeforeground=c["ok"])
        self.lbl_result.config(bg=c["panel"], fg=c["warn"])
        self.update_ui()

    def set_max(self):
        self.level = self.max_level
        self.current_val = 0
        self.app.state[self.name] = [self.level, self.current_val]
        if self.on_change_cb:
            self.on_change_cb(self.name)
        self.update_ui()

    def on_level_change(self, event):
        if self._updating:
            return
        self.level = int(self.cmb_level.get())
        self.current_val = 0
        self.app.state[self.name] = [self.level, self.current_val]
        if self.on_change_cb:
            self.on_change_cb(self.name)
        self.update_ui()

    def on_xp_typed(self, event=None):
        if self._updating:
            return
        try:
            val_str = self.entry_cur.get()
            if not val_str:
                return
            val = int(val_str)
        except ValueError:
            return
        if val < 0:
            val = 0
        self.current_val = val
        self.normalize_levels()
        self.app.state[self.name] = [self.level, self.current_val]
        if self.on_change_cb:
            self.on_change_cb(self.name)
        self.update_ui()

    def on_xp_focus_out(self, event=None):
        self.update_ui()
        if self.on_change_cb:
            self.on_change_cb(self.name)

    def quick_change(self, direction):
        if self.is_maxed:
            return
        try:
            val_str = self.entry_cur.get()
            val = int(val_str) if val_str else 0
        except ValueError:
            val = self.current_val

        mult = self.app.get_global_multiplier()
        new_val = val + (mult * direction)
        if new_val < 0:
            new_val = 0
        self.current_val = new_val
        self.normalize_levels()
        self.app.state[self.name] = [self.level, self.current_val]
        if self.on_change_cb:
            self.on_change_cb(self.name)
        self.update_ui()

    def normalize_levels(self):
        self._updating = True
        while self.level < self.max_level:
            need = self.reqs[self.level]
            if self.current_val >= need:
                self.current_val -= need
                self.level += 1
            else:
                break
        if self.level >= self.max_level:
            self.level = self.max_level
            self.current_val = 0
        self.cmb_level.set(self.level)
        self._updating = False

    def update_ui(self):
        c = self.app.colors
        self._updating = True
        self.is_maxed = (self.level == self.max_level)
        self.lbl_badge.config(text=f" {self.level} ")

        if self.cmb_level.get() != str(self.level):
            self.cmb_level.set(self.level)

        current_text = self.entry_cur.get()
        new_text = str(self.current_val)
        if current_text != new_text:
            self.entry_cur.delete(0, tk.END)
            self.entry_cur.insert(0, new_text)

        self.entry_cur.config(
            bg=c["entry_bg"], fg=c["entry_fg"], insertbackground=c["entry_fg"],
            disabledbackground=c["entry_bg"], disabledforeground=c["fg"],
            readonlybackground=c["entry_bg"],
            selectbackground=c["accent"], selectforeground="#ffffff"
        )

        if self.is_maxed:
            progress = 1.0
        else:
            need = self.reqs[self.level]
            progress = max(0.0, min(1.0, self.current_val / need)) if need > 0 else 0.0

        extent = progress * 360.0
        if self.is_maxed:
            self.icon_canvas.itemconfig("prog_arc", outline=c["ok"], extent=359.99)
            self.icon_canvas.itemconfig("bg_ring", outline=c["ok"])
            self.icon_canvas.itemconfig("letter", fill=c["ok"])
        else:
            self.icon_canvas.itemconfig("prog_arc", outline=c["accent"], extent=extent)
            self.icon_canvas.itemconfig("bg_ring", outline=c["border"])
            self.icon_canvas.itemconfig("letter", fill=c["accent"])

        if self.is_maxed:
            self.lbl_badge.config(bg=c["ok"], fg=c["bg"])
            self.lbl_title.config(fg=c["ok"])
            self.frame.config(highlightbackground=c["ok"], highlightthickness=2)
            self.lbl_result.config(text="Максимальный уровень", fg=c["ok"])
            self.entry_cur.config(state="disabled")
            self.btn_plus.config(state="disabled")
            self.btn_minus.config(state="disabled")
            self.btn_max.config(state="disabled", fg=c["border"])
        else:
            self.lbl_badge.config(bg=c["btn_bg"], fg=c["fg"])
            self.lbl_title.config(fg=c["fg"])
            self.frame.config(highlightbackground=c["border"], highlightthickness=1)
            self.entry_cur.config(state="normal")
            self.btn_plus.config(state="normal")
            self.btn_minus.config(state="normal")
            self.btn_max.config(state="normal", fg=c["ok"])
            need = self.reqs[self.level]
            remaining = need - self.current_val
            mult = self.app.get_global_multiplier()
            actions = math.ceil(remaining / mult) if remaining > 0 else 0
            self.lbl_result.config(text=f"ещё {remaining} (д: {actions})", fg=c["warn"])

        self._updating = False

    def show_help(self):
        text = SKILLS[self.name]["desc"]
        reqs_text = "\n".join([f"  с {i} на {i+1}: {r} опыта" for i, r in enumerate(self.reqs)])
        msg = f"{text}\n\nТребования:\n{reqs_text}"
        messagebox.showinfo(f"Что даёт: {self.name}", msg, parent=self.app.root)


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Доступные профессии")
        self.root.geometry("1380x860")
        self.root.minsize(1320, 500)

        self.colors = dict(DEFAULT_COLORS)
        self.state = {}  # name -> [level, current]
        self.cards_all = {}
        self.cards_progress = {}
        self.cards_max = {}
        self.color_rows = {}
        self._loaded = False
        self.font_scale = tk.IntVar(value=9)

        saved_globals = self._load_globals()
        self.global_vip = tk.BooleanVar(value=saved_globals.get("vip", False))
        self.global_x2 = tk.BooleanVar(value=saved_globals.get("x2", False))
        if "font_size" in saved_globals:
            try:
                self.font_scale.set(int(saved_globals["font_size"]))
            except Exception:
                pass
        # цвета из конфига (валидные)
        saved_colors = saved_globals.get("colors", {})
        if isinstance(saved_colors, dict):
            for k in DEFAULT_COLORS:
                v = validate_color(saved_colors.get(k))
                if v:
                    self.colors[k] = v

        self._load_state()
        self.root.configure(bg=self.colors["bg"])

        # --- Шапка ---
        self.header = tk.Frame(root, bg=self.colors["bg"], pady=10)
        self.header.pack(fill="x", padx=20)

        self.lbl_header = tk.Label(self.header, text="⏱  Доступные профессии",
                                   bg=self.colors["bg"], fg=self.colors["accent"],
                                   font=(FONT_FAMILY, 18, "bold"))
        self.lbl_header.pack(side="left")

        self.right_frame = tk.Frame(self.header, bg=self.colors["bg"])
        self.right_frame.pack(side="right")

        self.lbl_font = tk.Label(self.right_frame, text="Шрифт:",
                                 bg=self.colors["bg"], fg=self.colors["fg"],
                                 font=(FONT_FAMILY, 9))
        self.lbl_font.pack(side="left", padx=(0, 5))

        self.scale_font = tk.Scale(self.right_frame, from_=7, to=16, orient="horizontal",
                                   variable=self.font_scale, command=self.on_font_change,
                                   bg=self.colors["bg"], fg=self.colors["fg"],
                                   highlightthickness=0, troughcolor=self.colors["panel"],
                                   length=100, showvalue=True)
        self.scale_font.pack(side="left", padx=(0, 15))

        self.chk_vip = tk.Checkbutton(self.right_frame, text="VIP (×2)",
                                      variable=self.global_vip,
                                      command=self.on_global_change,
                                      bg=self.colors["bg"], fg=self.colors["fg"],
                                      selectcolor=self.colors["panel"],
                                      activebackground=self.colors["bg"],
                                      activeforeground=self.colors["fg"],
                                      font=(FONT_FAMILY, 9))
        self.chk_vip.pack(side="left", padx=10)
        self.chk_x2 = tk.Checkbutton(self.right_frame, text="x2 (×2)",
                                     variable=self.global_x2,
                                     command=self.on_global_change,
                                     bg=self.colors["bg"], fg=self.colors["fg"],
                                     selectcolor=self.colors["panel"],
                                     activebackground=self.colors["bg"],
                                     activeforeground=self.colors["fg"],
                                     font=(FONT_FAMILY, 9))
        self.chk_x2.pack(side="left", padx=10)

        self.btn_save = tk.Button(self.right_frame, text="Сохранить",
                                  command=self.manual_save,
                                  bg=self.colors["accent"], fg="#ffffff",
                                  font=(FONT_FAMILY, 9, "bold"),
                                  relief="flat", padx=10, pady=4, cursor="hand2",
                                  activebackground=self.colors["accent_h"],
                                  activeforeground="#ffffff")
        self.btn_save.pack(side="left", padx=10)

        self.btn_reset = tk.Button(self.right_frame, text="Сбросить ВСЁ",
                                   command=self.reset_all,
                                   bg=self.colors["btn_bg"], fg=self.colors["err"],
                                   font=(FONT_FAMILY, 9, "bold"),
                                   relief="flat", padx=10, pady=4, cursor="hand2",
                                   activebackground=self.colors["btn_bg_h"],
                                   activeforeground=self.colors["err"])
        self.btn_reset.pack(side="left")

        # --- Вкладки ---
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.tab_all = self._make_tab("Общие навыки")
        self.tab_progress = self._make_tab("В процессе")
        self.tab_max = self._make_tab("Прокачены")
        self.tab_colors = self._make_tab("Цвета")

        self._build_all_tab()
        self._build_filtered_tabs()
        self._build_colors_tab()

        self._loaded = True
        self._update_tab_titles()
        self.apply_colors()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _make_tab(self, title):
        frame = tk.Frame(self.notebook, bg=self.colors["bg"])
        self.notebook.add(frame, text=title)

        canvas = tk.Canvas(frame, bg=self.colors["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=self.colors["bg"])

        inner.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        window_id = canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind("<Configure>",
                    lambda e: canvas.itemconfigure(window_id, width=e.width))

        canvas.bind_all("<MouseWheel>",
                        lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        canvas.pack(side="left", fill="both", expand=True, padx=(10, 0))
        scrollbar.pack(side="right", fill="y")
        return {"frame": frame, "canvas": canvas, "inner": inner}

    def _load_state(self):
        raw = {}
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                if not isinstance(raw, dict):
                    raw = {}
            except Exception:
                raw = {}

        for name in SKILLS_LIST:
            reqs = SKILLS[name]["reqs"]
            saved = raw.get(name, {})
            if not isinstance(saved, dict):
                saved = {}
            try:
                lvl = int(saved.get("level", 0))
            except Exception:
                lvl = 0
            try:
                cur = int(saved.get("current", 0))
            except Exception:
                cur = 0
            lvl = max(0, min(lvl, len(reqs)))
            cur = max(0, cur)

            if "level" not in saved and cur > 0:
                xp = cur
                lvl = 0
                for req in reqs:
                    if xp >= req:
                        xp -= req
                        lvl += 1
                    else:
                        break
                cur = xp
            self.state[name] = [lvl, cur]

    def _build_all_tab(self):
        inner = self.tab_all["inner"]
        all_names = sorted(SKILLS_LIST, key=lambda n: self._status(n))
        for i in range(0, len(all_names), COLUMNS):
            row_frame = tk.Frame(inner, bg=self.colors["bg"])
            row_frame.pack(fill="x", expand=False)
            for name in all_names[i:i + COLUMNS]:
                lvl, cur = self.state[name]
                cell = tk.Frame(row_frame, bg=self.colors["bg"],
                                width=CARD_W, height=CARD_H)
                cell.pack(side="left", padx=4, pady=4)
                cell.pack_propagate(False)
                row = SkillRow(cell, name, self, lvl, cur,
                               on_change_cb=self._on_card_changed)
                row.frame.pack(fill="both", expand=True)
                self.cards_all[name] = row

    def _build_filtered_tabs(self):
        self._build_one_filtered(self.tab_progress, self.cards_progress, "progress")
        self._build_one_filtered(self.tab_max, self.cards_max, "max")

    def _build_one_filtered(self, tab, cards_dict, status):
        inner = tab["inner"]
        for child in inner.winfo_children():
            child.destroy()
        cards_dict.clear()

        names = [n for n in SKILLS_LIST if self._status(n) == status]
        if not names:
            lbl = tk.Label(inner, text="Нет навыков", bg=self.colors["bg"],
                           fg=self.colors["fg"], font=(FONT_FAMILY, 12))
            lbl.pack(pady=40)
            return

        for i in range(0, len(names), COLUMNS):
            row_frame = tk.Frame(inner, bg=self.colors["bg"])
            row_frame.pack(fill="x", expand=False)
            for name in names[i:i + COLUMNS]:
                lvl, cur = self.state[name]
                cell = tk.Frame(row_frame, bg=self.colors["bg"],
                                width=CARD_W, height=CARD_H)
                cell.pack(side="left", padx=4, pady=4)
                cell.pack_propagate(False)
                row = SkillRow(cell, name, self, lvl, cur,
                               on_change_cb=self._on_card_changed)
                row.frame.pack(fill="both", expand=True)
                cards_dict[name] = row

    def _build_colors_tab(self):
        inner = self.tab_colors["inner"]
        for child in inner.winfo_children():
            child.destroy()
        self.color_rows.clear()

        top = tk.Frame(inner, bg=self.colors["bg"])
        top.pack(fill="x", padx=10, pady=(8, 4))
        tk.Label(top, text="Цвета оформления", bg=self.colors["bg"],
                 fg=self.colors["accent"],
                 font=(FONT_FAMILY, 14, "bold")).pack(side="left")
        tk.Button(top, text="Сбросить цвета к стандарту",
                  command=self.reset_colors,
                  bg=self.colors["btn_bg"], fg=self.colors["fg"],
                  font=(FONT_FAMILY, 9, "bold"), relief="flat", cursor="hand2",
                  padx=10, pady=4,
                  activebackground=self.colors["btn_bg_h"],
                  activeforeground=self.colors["fg"]).pack(side="right")

        for key, title, desc in COLOR_META:
            row = tk.Frame(inner, bg=self.colors["panel"],
                           highlightthickness=1,
                           highlightbackground=self.colors["border"])
            row.pack(fill="x", padx=10, pady=3)

            swatch = tk.Canvas(row, width=42, height=28,
                               bg=self.colors[key],
                               highlightthickness=1,
                               highlightbackground=self.colors["border"])
            swatch.pack(side="left", padx=8, pady=8)

            texts = tk.Frame(row, bg=self.colors["panel"])
            texts.pack(side="left", fill="x", expand=True, pady=6)
            tk.Label(texts, text=title, bg=self.colors["panel"],
                     fg=self.colors["fg"],
                     font=(FONT_FAMILY, 10, "bold")).pack(anchor="w")
            tk.Label(texts, text=desc, bg=self.colors["panel"],
                     fg=self.colors["fg"],
                     font=(FONT_FAMILY, 8)).pack(anchor="w")

            hex_lbl = tk.Label(row, text=self.colors[key], bg=self.colors["panel"],
                               fg=self.colors["fg"], font=(FONT_MONO, 10),
                               width=9, anchor="e")
            hex_lbl.pack(side="left", padx=6)

            btn = tk.Button(row, text="Изменить",
                            command=lambda k=key: self.edit_color(k),
                            bg=self.colors["btn_bg"], fg=self.colors["fg"],
                            font=(FONT_FAMILY, 9, "bold"), relief="flat",
                            cursor="hand2", padx=10, pady=4,
                            activebackground=self.colors["btn_bg_h"],
                            activeforeground=self.colors["fg"])
            btn.pack(side="right", padx=8)

            self.color_rows[key] = {
                "row": row, "swatch": swatch, "title": texts,
                "hex_lbl": hex_lbl, "btn": btn,
            }

    def edit_color(self, key):
        title = next((t for k, t, d in COLOR_META if k == key), key)
        desc = next((d for k, t, d in COLOR_META if k == key), "")
        dlg = ColorEditDialog(self.root, key, title, desc, self.colors[key])
        if dlg.result:
            self.colors[key] = dlg.result
            self.apply_colors()
            self.save_all_data()

    def reset_colors(self):
        if messagebox.askyesno("Сброс цветов",
                               "Вернуть все цвета к стандартным?\nНавыки не изменятся.",
                               parent=self.root):
            self.colors = dict(DEFAULT_COLORS)
            self.apply_colors()
            self.save_all_data()

    def apply_colors(self):
        c = self.colors
        self.root.configure(bg=c["bg"])

        # Шапка
        self.header.config(bg=c["bg"])
        self.lbl_header.config(bg=c["bg"], fg=c["accent"])
        self.right_frame.config(bg=c["bg"])
        self.lbl_font.config(bg=c["bg"], fg=c["fg"])
        self.scale_font.config(bg=c["bg"], fg=c["fg"], troughcolor=c["panel"])
        for chk in (self.chk_vip, self.chk_x2):
            chk.config(bg=c["bg"], fg=c["fg"], selectcolor=c["panel"],
                       activebackground=c["bg"], activeforeground=c["fg"])
        self.btn_save.config(bg=c["accent"], fg="#ffffff",
                             activebackground=c["accent_h"], activeforeground="#ffffff")
        self.btn_reset.config(bg=c["btn_bg"], fg=c["err"],
                              activebackground=c["btn_bg_h"], activeforeground=c["err"])

        # Стили ttk
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TNotebook", background=c["bg"], borderwidth=0)
        style.configure("TNotebook.Tab",
                        background=c["panel"], foreground=c["fg"],
                        padding=[14, 6], font=(FONT_FAMILY, 10, "bold"),
                        borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", c["accent"]), ("active", c["btn_bg_h"])],
                  foreground=[("selected", "#ffffff"), ("active", "#ffffff")])
        style.configure("TCombobox",
            fieldbackground=c["entry_bg"], background=c["btn_bg"],
            foreground=c["entry_fg"], arrowcolor=c["entry_fg"],
            bordercolor=c["border"], lightcolor=c["entry_bg"],
            darkcolor=c["entry_bg"], selectbackground=c["accent"],
            selectforeground="#ffffff")
        style.map("TCombobox",
            fieldbackground=[("readonly", c["entry_bg"])],
            foreground=[("readonly", c["entry_fg"])],
            background=[("readonly", c["btn_bg"])],
            selectbackground=[("readonly", c["entry_bg"])],
            selectforeground=[("readonly", c["entry_fg"])])
        style.configure("Vertical.TScrollbar", background=c["btn_bg"],
                        bordercolor=c["bg"], arrowcolor=c["fg"],
                        troughcolor=c["bg"])

        self.root.option_add("*TCombobox*Listbox.background", c["entry_bg"])
        self.root.option_add("*TCombobox*Listbox.foreground", c["entry_fg"])
        self.root.option_add("*TCombobox*Listbox.selectBackground", c["accent"])
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")

        # Фоны вкладок и контейнеров
        for tab in (self.tab_all, self.tab_progress, self.tab_max, self.tab_colors):
            tab["frame"].config(bg=c["bg"])
            tab["canvas"].config(bg=c["bg"])
            tab["inner"].config(bg=c["bg"])
        for tab in (self.tab_progress, self.tab_max):
            for child in tab["inner"].winfo_children():
                try:
                    child.config(bg=c["bg"])
                except Exception:
                    pass

        # Карточки
        for d in (self.cards_all, self.cards_progress, self.cards_max):
            for card in d.values():
                card.apply_colors()

        # Вкладка «Цвета»
        self._refresh_colors_tab_widgets()

    def _refresh_colors_tab_widgets(self):
        c = self.colors
        inner = self.tab_colors["inner"]
        for child in inner.winfo_children():
            try:
                if isinstance(child, tk.Frame):
                    child.config(bg=c["bg"])
                    for sub in child.winfo_children():
                        self._recolor_recursive(sub)
                else:
                    child.config(bg=c["bg"])
            except Exception:
                pass

        # Перестроим строки цветов аккуратно (данные не теряются)
        for key, widgets in list(self.color_rows.items()):
            try:
                widgets["row"].config(bg=c["panel"], highlightbackground=c["border"])
                widgets["swatch"].config(bg=c[key], highlightbackground=c["border"])
                widgets["title"].config(bg=c["panel"])
                for sub in widgets["title"].winfo_children():
                    sub.config(bg=c["panel"], fg=c["fg"])
                widgets["hex_lbl"].config(bg=c["panel"], fg=c["fg"], text=c[key])
                widgets["btn"].config(bg=c["btn_bg"], fg=c["fg"],
                                      activebackground=c["btn_bg_h"],
                                      activeforeground=c["fg"])
            except Exception:
                pass

        # Заголовок/кнопка внутри вкладки
        top_frames = [ch for ch in inner.winfo_children()
                      if isinstance(ch, tk.Frame) and ch not in
                      [w["row"] for w in self.color_rows.values()]]
        for tf in top_frames:
            tf.config(bg=c["bg"])
            for sub in tf.winfo_children():
                try:
                    if isinstance(sub, tk.Button):
                        sub.config(bg=c["btn_bg"], fg=c["fg"],
                                   activebackground=c["btn_bg_h"],
                                   activeforeground=c["fg"])
                    else:
                        sub.config(bg=c["bg"], fg=c["accent"])
                except Exception:
                    pass

    def _recolor_recursive(self, widget):
        c = self.colors
        try:
            if isinstance(widget, tk.Frame):
                widget.config(bg=c["bg"])
                for sub in widget.winfo_children():
                    self._recolor_recursive(sub)
            else:
                widget.config(bg=c["bg"])
        except Exception:
            pass

    def _on_card_changed(self, name):
        self._sync_card_everywhere(name)
        if self._status_changed(name):
            self._build_filtered_tabs()
            self._update_tab_titles()
        self.save_all_data()

    def _sync_card_everywhere(self, name):
        lvl, cur = self.state[name]
        for d in (self.cards_all, self.cards_progress, self.cards_max):
            card = d.get(name)
            if card is not None:
                if card.level != lvl or card.current_val != cur:
                    card.level = lvl
                    card.current_val = cur
                    card.update_ui()

    def _status_changed(self, name):
        st = self._status(name)
        if st == "progress":
            return name not in self.cards_progress
        if st == "max":
            return name not in self.cards_max
        return False

    def _status(self, name):
        lvl, cur = self.state[name]
        reqs = SKILLS[name]["reqs"]
        if lvl >= len(reqs):
            return "max"
        if lvl > 0 or cur > 0:
            return "progress"
        return "none"

    def _update_tab_titles(self):
        prog_count = sum(1 for n in SKILLS_LIST if self._status(n) == "progress")
        max_count = sum(1 for n in SKILLS_LIST if self._status(n) == "max")
        self.notebook.tab(self.tab_all["frame"], text=f"Общие навыки ({len(SKILLS_LIST)})")
        self.notebook.tab(self.tab_progress["frame"], text=f"В процессе ({prog_count})")
        self.notebook.tab(self.tab_max["frame"], text=f"Прокачены ({max_count})")
        self.notebook.tab(self.tab_colors["frame"], text="Цвета")

    def on_font_change(self, event=None):
        new_size = int(self.font_scale.get())
        style = ttk.Style()
        style.configure("TCombobox", font=(FONT_FAMILY, new_size))
        for d in (self.cards_all, self.cards_progress, self.cards_max):
            for card in d.values():
                card.update_fonts()
        self.save_all_data()

    def get_global_multiplier(self):
        mult = 1
        if self.global_vip.get():
            mult *= 2
        if self.global_x2.get():
            mult *= 2
        return mult

    def _load_globals(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict) and isinstance(data.get("__globals__"), dict):
                        return data["__globals__"]
            except Exception:
                return {}
        return {}

    def on_global_change(self):
        for d in (self.cards_all, self.cards_progress, self.cards_max):
            for card in d.values():
                card.update_ui()
        self.save_all_data()

    def manual_save(self):
        success = self.save_all_data()
        if success:
            messagebox.showinfo("Сохранено",
                                f"Данные успешно записаны в:\n{DATA_FILE}",
                                parent=self.root)
        else:
            ans = messagebox.askyesno("Ошибка доступа",
                "Не удалось сохранить файл в папку со скриптом.\n"
                "Возможно, у папки нет прав на запись.\n\n"
                "Запустить программу от имени Администратора?", parent=self.root)
            if ans:
                try:
                    ctypes.windll.shell32.ShellExecuteW(
                        None, "runas", sys.executable, " ".join(sys.argv), None, 1)
                except Exception:
                    pass
                self.root.destroy()

    def save_all_data(self):
        if not self._loaded:
            return False
        data = {
            "__globals__": {
                "vip": self.global_vip.get(),
                "x2": self.global_x2.get(),
                "font_size": int(self.font_scale.get()),
                "colors": dict(self.colors),
            }
        }
        for name in SKILLS_LIST:
            lvl, cur = self.state[name]
            data[name] = {"level": lvl, "current": cur}
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"Ошибка сохранения: {e}")
            return False

    def on_close(self):
        self.save_all_data()
        self.root.destroy()

    def reset_all(self):
        if messagebox.askyesno("Сброс", "Точно удалить все данные?\n(включая цвета и флаги)",
                               parent=self.root):
            if os.path.exists(DATA_FILE):
                try:
                    os.remove(DATA_FILE)
                except Exception:
                    pass
            self.root.destroy()
            os.execv(sys.executable, [sys.executable] + sys.argv)


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()