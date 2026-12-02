#!/usr/bin/env python3
# 2D15P UA — програма для ПК
# Показ і запис даних мультиметра та вимірів осцилографа FNIRSI 2D15P з прошивкою UA mod (з командами для ПК).
# Ліцензія GPL-3.0. Автор: Serhii AxonixDev. https://github.com/AxonixDev/FNIRSI-2D15P-UA
#
# Запуск:   python 2d15p_pc.py            (потрібно: pip install pyserial)
# Без приладу (показ):  python 2d15p_pc.py --demo
import sys, os, json, math, time, struct, random, threading, queue, csv, datetime, webbrowser
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import tkinter.font as tkfont

try:
    import serial
    import serial.tools.list_ports
except ImportError:
    serial = None

VERSION = "0.4.1"
REPO = "https://github.com/AxonixDev/FNIRSI-2D15P-UA"

# ---------------------------------------------------------------- тексти
TXT = {
"uk": {
 "app": "2D15P UA — ПК", "port": "Порт", "refresh": "Оновити", "auto": "Автопошук", "connect": "Підключити",
 "disconnect": "Відключити", "offline": "Не підключено", "searching": "Пошук приладу…", "online": "Підключено",
 "lost": "Зв'язок втрачено", "noport": "Порт не вибрано.", "noreply": "Прилад не відповідає.\nПотрібна прошивка UA mod з підтримкою ПК.",
 "notfound": "Прилад не знайдено на жодному порту.", "openfail": "Не вдалося відкрити порт:",
 "tab_dmm": "Мультиметр", "tab_scope": "Осцилограф", "tab_set": "Налаштування",
 "instr": "Прилад", "i1": "мультиметр", "i2": "осцилограф", "i3": "генератор", "i?": "невідомо",
 "need_dmm": "Увімкніть на приладі мультиметр", "need_scope": "Увімкніть на приладі осцилограф",
 "pause": "Пауза", "resume": "Продовжити", "copy": "Копіювати", "copied": "Скопійовано",
 "rec": "Запис CSV", "rec_stop": "Зупинити запис", "clear": "Очистити", "reset": "Скинути",
 "rows": "рядків", "stats": "Статистика", "min": "Мінімум", "max": "Максимум", "avg": "Середнє", "n": "Вимірів",
 "last": "Останнє", "chart": "Графік", "param": "Параметр", "poll": "Опитувати", "seconds": "с",
 "VPP": "Розмах", "VAVG": "Середнє", "VRMS": "Діюче (RMS)", "VMAX": "Максимум", "VMIN": "Мінімум",
 "ch1": "Канал 1", "ch2": "Канал 2",
 "m_freq": "Частота", "m_per": "Період", "m_dutp": "Заповнення +", "m_dutn": "Заповнення −", "m_widp": "Тривалість +",
 "m_widn": "Тривалість −", "m_nre": "Фронтів", "m_nfe": "Спадів", "m_rms": "Діюче (RMS)", "m_avg": "Середнє",
 "m_vpp": "Розмах", "m_max": "Максимум", "m_min": "Мінімум", "timebase": "Розгортка", "perdiv": "/под", "ch_off": "вимкнено",
 "need_meas": "Увімкніть на приладі хоча б один вимір — інакше прилад не рахує значення",
 "old_fw": "Стара прошивка: доступні лише 5 напруг",
 "q_voltage": "Напруга", "q_resist": "Опір", "q_cap": "Ємність", "q_ind": "Індуктивність", "q_curr": "Струм",
 "q_temp": "Температура", "q_freq": "Частота", "q_other": "Вимір",
 "f_vdc": "Пост. напруга", "f_vac": "Змін. напруга", "f_res": "Опір", "f_cont": "Продзвонювання", "f_diode": "Діод", "f_cap": "Ємність",
 "f_madc": "Пост. струм mA", "f_maac": "Змін. струм mA", "f_adc": "Пост. струм A", "f_aac": "Змін. струм A",
 "s_view": "Вигляд", "theme": "Тема", "dark": "Темна", "light": "Світла", "fsize": "Розмір шрифту",
 "f_s": "Малий", "f_m": "Звичайний", "f_l": "Великий", "f_xl": "Дуже великий",
 "s_lang": "Мова", "s_link": "Обмін з приладом", "period": "Період опитування, мс", "dmmflt": "Фільтр викидів мультиметра (медіана з трьох; малі напруги — лише стабільні)", "points": "Точок на графіку",
 "autoconn": "Підключатися автоматично під час запуску", "s_rec": "Запис", "csvsep": "Роздільник у CSV",
 "sep_semi": "крапка з комою (;)", "sep_comma": "кома (,)", "sep_tab": "табуляція",
 "s_safe": "Безпека", "showsafe": "Показувати попередження про безпеку під час запуску",
 "s_about": "Про програму", "ver": "Версія", "lic": "Ліцензія: GPL-3.0", "author": "Автор: Serhii AxonixDev",
 "fw": "Прошивка приладу", "open_repo": "Сторінка проєкту", "applied": "Збережено",
 "safety_t": "Безпека", "safe_ok": "Зрозуміло", "safe_hint": "Вимкнути це вікно можна в Налаштуваннях → Безпека.",
 "safety": ("Коли прилад підключено до комп'ютера кабелем USB, земля щупів осцилографа з'єднана "
            "із землею комп'ютера.\n\nНе під'єднуйте землю щупа до точок, що не мають потенціалу землі "
            "(мережа 230 В, «гарячі» частини блоків живлення тощо): це може пошкодити прилад, кабель і комп'ютер "
            "та бути небезпечним для вас.\n\nДля таких вимірів працюйте від акумулятора, без кабелю USB.\n\n"
            "Категорія вимірювань: в інструкції виробника для всього приладу вказано CAT I 300 В (ступінь "
            "забруднення 1), а на корпусі біля гнізд мультиметра — CAT III 1000 В / CAT IV 600 В. Входи осцилографа "
            "категорії не мають. Значення суперечать одне одному, тож дотримуйтесь нижчого: CAT I 300 В. "
            "Тобто прилад не призначено для вимірів у мережі 230 В.\n\n"
            "Перед виміром перевірте, чи до кінця вставлені штекери щупів: недотиснутий штекер спотворює покази."),
 "probetip": "Нагадувати перевірити штекери щупів (під час підключення і зміни функції мультиметра)",
 "tip_plug": "Перевірте, чи до кінця вставлені штекери щупів — недотиснутий штекер спотворює покази",
 "lcdcol": "Колір цифр", "c_green": "Зелений", "c_amber": "Бурштиновий", "c_cyan": "Блакитний", "c_white": "Білий",
 "c_red": "Червоний", "c_blue": "Синій", "help": "Довідка", "shot": "Знімок", "shot_ok": "Знімок збережено:",
 "shot_need": "Для знімка потрібна бібліотека Pillow:\npip install pillow",
 "journal": "Журнал", "j_add": "Записати", "j_del": "Видалити", "j_clear": "Очистити", "j_export": "Експорт CSV",
 "j_auto": "Автозапис стабільного значення", "j_note": "Мітка", "j_num": "№", "j_spread": "Розкид",
 "j_clear_q": "Очистити весь журнал?", "j_empty": "Журнал порожній",
 "big": "Великий показ", "big_hint": "Esc або подвійний клік — закрити",
 "demo": "ДЕМО (без приладу)", "time": "час", "dev": "прилад", "value": "значення", "unit": "одиниця", "marks": "позначки",
},
"en": {
 "app": "2D15P UA — PC", "port": "Port", "refresh": "Refresh", "auto": "Auto-detect", "connect": "Connect",
 "disconnect": "Disconnect", "offline": "Not connected", "searching": "Searching…", "online": "Connected",
 "lost": "Connection lost", "noport": "No port selected.", "noreply": "The device does not respond.\nUA mod firmware with PC support is required.",
 "notfound": "Device not found on any port.", "openfail": "Could not open the port:",
 "tab_dmm": "Multimeter", "tab_scope": "Oscilloscope", "tab_set": "Settings",
 "instr": "Instrument", "i1": "multimeter", "i2": "oscilloscope", "i3": "generator", "i?": "unknown",
 "need_dmm": "Switch the device to the multimeter", "need_scope": "Switch the device to the oscilloscope",
 "pause": "Pause", "resume": "Resume", "copy": "Copy", "copied": "Copied",
 "rec": "Record CSV", "rec_stop": "Stop recording", "clear": "Clear", "reset": "Reset",
 "rows": "rows", "stats": "Statistics", "min": "Minimum", "max": "Maximum", "avg": "Average", "n": "Samples",
 "last": "Last", "chart": "Chart", "param": "Parameter", "poll": "Poll", "seconds": "s",
 "VPP": "Peak-to-peak", "VAVG": "Average", "VRMS": "RMS", "VMAX": "Maximum", "VMIN": "Minimum",
 "ch1": "Channel 1", "ch2": "Channel 2",
 "m_freq": "Frequency", "m_per": "Period", "m_dutp": "Duty +", "m_dutn": "Duty −", "m_widp": "Width +",
 "m_widn": "Width −", "m_nre": "Rising edges", "m_nfe": "Falling edges", "m_rms": "RMS", "m_avg": "Average",
 "m_vpp": "Peak-to-peak", "m_max": "Maximum", "m_min": "Minimum", "timebase": "Timebase", "perdiv": "/div", "ch_off": "off",
 "need_meas": "Enable at least one measurement on the device — otherwise it does not compute values",
 "old_fw": "Old firmware: only 5 voltages available",
 "q_voltage": "Voltage", "q_resist": "Resistance", "q_cap": "Capacitance", "q_ind": "Inductance", "q_curr": "Current",
 "q_temp": "Temperature", "q_freq": "Frequency", "q_other": "Measurement",
 "f_vdc": "DC voltage", "f_vac": "AC voltage", "f_res": "Resistance", "f_cont": "Continuity", "f_diode": "Diode", "f_cap": "Capacitance",
 "f_madc": "DC current mA", "f_maac": "AC current mA", "f_adc": "DC current A", "f_aac": "AC current A",
 "s_view": "Appearance", "theme": "Theme", "dark": "Dark", "light": "Light", "fsize": "Font size",
 "f_s": "Small", "f_m": "Normal", "f_l": "Large", "f_xl": "Extra large",
 "s_lang": "Language", "s_link": "Device link", "period": "Polling period, ms", "dmmflt": "Multimeter spike filter (median of three; small voltages only if stable)", "points": "Chart points",
 "autoconn": "Connect automatically on start", "s_rec": "Recording", "csvsep": "CSV separator",
 "sep_semi": "semicolon (;)", "sep_comma": "comma (,)", "sep_tab": "tab",
 "s_safe": "Safety", "showsafe": "Show the safety warning on start",
 "s_about": "About", "ver": "Version", "lic": "License: GPL-3.0", "author": "Author: Serhii AxonixDev",
 "fw": "Device firmware", "open_repo": "Project page", "applied": "Saved",
 "safety_t": "Safety", "safe_ok": "Understood", "safe_hint": "This window can be turned off in Settings → Safety.",
 "safety": ("While the device is connected to a computer by USB, the oscilloscope probe ground is connected "
            "to the computer ground.\n\nDo not connect the probe ground to points that are not at ground potential "
            "(230 V mains, live parts of power supplies, etc.): this can damage the device, the cable and the computer "
            "and can be dangerous to you.\n\nFor such measurements run on battery, without the USB cable.\n\n"
            "Measurement category: the manufacturer's manual states CAT I 300 V (pollution degree 1) for the whole "
            "device, while the case next to the multimeter jacks is marked CAT III 1000 V / CAT IV 600 V. The "
            "oscilloscope inputs have no category. The values contradict each other, so follow the lower one: "
            "CAT I 300 V. The device is not intended for measurements on 230 V mains.\n\n"
            "Before measuring, check that the probe plugs are fully inserted: a loose plug distorts the readings."),
 "probetip": "Remind to check the probe plugs (on connect and multimeter function change)",
 "tip_plug": "Check that the probe plugs are fully inserted — a loose plug distorts the readings",
 "lcdcol": "Digit colour", "c_green": "Green", "c_amber": "Amber", "c_cyan": "Cyan", "c_white": "White",
 "c_red": "Red", "c_blue": "Blue", "help": "Help", "shot": "Screenshot", "shot_ok": "Screenshot saved:",
 "shot_need": "The screenshot needs the Pillow library:\npip install pillow",
 "journal": "Log", "j_add": "Add", "j_del": "Delete", "j_clear": "Clear", "j_export": "Export CSV",
 "j_auto": "Auto-add stable value", "j_note": "Label", "j_num": "#", "j_spread": "Spread",
 "j_clear_q": "Clear the whole log?", "j_empty": "The log is empty",
 "big": "Big display", "big_hint": "Esc or double-click to close",
 "demo": "DEMO (no device)", "time": "time", "dev": "instrument", "value": "value", "unit": "unit", "marks": "marks",
}}

UNITS = ["mV", "V", "Ω", "kΩ", "MΩ", "nH", "µH", "mH", "H", "nF", "µF", "mF", "F", "µA", "mA", "A",
         "°C", "°F", "Hz", "kHz", "MHz", ""]
UNIT_Q = ["q_voltage"] * 2 + ["q_resist"] * 3 + ["q_ind"] * 4 + ["q_cap"] * 4 + ["q_curr"] * 3 + ["q_temp"] * 2 + ["q_freq"] * 3
FLAGS = {1: "AUTO", 2: "OL", 4: "CAL", 5: "PAS", 6: "Er1", 7: "Er2", 8: "Er3", 9: "ErC"}
REL_SCALE = [1e-3, 1, 1, 1e3, 1e6, 0, 0, 0, 0, 1e-9, 1e-6, 1e-3, 1]
MEAS = ["VPP", "VAVG", "VRMS", "VMAX", "VMIN"]
# Виміри осцилографа з блоку налаштувань (команда SET?, прошивка PC2+): індекс = номер виміру в приладі
SM_KEYS = ["m_freq", "m_per", "m_dutp", "m_dutn", "m_widp", "m_widn", "m_nre", "m_nfe", "m_rms", "m_avg", "m_vpp", "m_max", "m_min"]
SM_ORDER = [[0, 1, 2, 3, 4, 5, 6], [10, 11, 12, 9, 8, 7]]   # ліва колонка — час, права — напруга
SM_UNITS = [("Hz", 1, "Hz"), ("kHz", 1e3, "Hz"), ("MHz", 1e6, "Hz"), ("ns", 1e-9, "s"), ("µs", 1e-6, "s"), ("ms", 1e-3, "s"),
            ("s", 1, "s"), ("%", 1, "%"), ("mV", 1e-3, "V"), ("V", 1, "V")]
TB = ["5ns", "10ns", "20ns", "50ns", "100ns", "200ns", "500ns", "1µs", "2µs", "5µs", "10µs", "20µs", "50µs", "100µs", "200µs",
      "500µs", "1ms", "2ms", "5ms", "10ms", "20ms", "50ms", "100ms", "200ms", "500ms", "1s", "2s", "5s", "10s", "20s", "50s"]
VDIV = ["5mV", "10mV", "20mV", "50mV", "100mV", "200mV", "500mV", "1V", "2V", "5V", "10V", "20V", "50V", "100V", "200V", "500V", "1000V"]


def parse_set(b):
    """Розбір блоку 0x20000198..+0x108 (з коду прошивки: малювання вимірів 0x1F900, обчислення 0x42B..., MEAS 0x45514)."""
    out = {"tb": b[1], "run": b[0x2F], "chmask": b[0xA], "mask": [], "vdiv": [], "m": {}}
    out["vdiv"] = [(b[0x106] & 3) * 3 + (b[0x2C] & 0xF), (b[0x106] >> 2) * 3 + (b[0x2C] >> 4)]
    mode = b[0x44]
    for ch in (0, 1):
        mask = struct.unpack_from("<I", b, 0xF4 + ch * 4)[0]; out["mask"].append(mask)
        top = b[0x51 + ch * 13] > 0xF7; bot = b[0x52 + ch * 13] <= 8
        edges_ok = b[0x55 + ch * 13] + b[0x56 + ch * 13] >= 3 and mode not in (1, 2, 6)
        for i in range(13):
            val = struct.unpack_from("<f", b, 0x70 + ch * 0x34 + i * 4)[0]
            u = b[0xD8 + ch * 13 + i]
            st = ""
            if u <= 7 and not edges_ok: st = "inv"
            elif i == 11 and top: st = ">"
            elif i in (8, 9, 10) and (top or bot): st = ">"
            elif i == 12 and bot: st = "<"
            if u >= len(SM_UNITS) or val != val: st = "inv"
            us, k, base = SM_UNITS[u] if u < len(SM_UNITS) else ("", 1, "")
            out["m"][(ch + 1, i)] = {"val": val, "unit": us, "base": None if st == "inv" else val * k, "q": base, "st": st}
    return out

PAL = {
 "dark": {"bg": "#16181d", "panel": "#1f232a", "panel2": "#262b33", "fg": "#e6e8eb", "muted": "#8b93a1",
          "accent": "#3d8bfd", "ok": "#2fbf71", "bad": "#e5534b", "warn": "#f0a020", "grid": "#2d333b",
          "lcd_bg": "#0d1117", "lcd_fg": "#7ee787", "ch1": "#f5d000", "ch2": "#35c6f4", "line": "#f5d000", "sel": "#2d4f80"},
 "light": {"bg": "#eef1f5", "panel": "#ffffff", "panel2": "#f5f7fa", "fg": "#1c2128", "muted": "#5b6574",
           "accent": "#1f6feb", "ok": "#1a7f37", "bad": "#cf222e", "warn": "#9a6700", "grid": "#d8dee4",
           "lcd_bg": "#f4f8f0", "lcd_fg": "#1a5e2a", "ch1": "#b38f00", "ch2": "#0a7ea4", "line": "#1f6feb", "sel": "#cfe2ff"}}
LCDCOL = {"c_green": ("#7ee787", "#1a5e2a"), "c_amber": ("#ffb000", "#8a5a00"), "c_cyan": ("#39d0f0", "#00708a"),
          "c_white": ("#f0f3f6", "#1c2128"), "c_red": ("#ff5f56", "#b31d28"), "c_blue": ("#6cb6ff", "#0b4fa8")}
FSCALE = {"f_s": 0.9, "f_m": 1.0, "f_l": 1.2, "f_xl": 1.45}

DEFAULTS = {"dmmflt": True, "lang": "en", "theme": "dark", "font": "f_m", "period": 100, "points": 600, "autoconnect": True,
            "csvsep": ";", "showsafe": True, "last_port": "", "lcdcol": "c_green", "j_auto": False, "probetip": True}


def cfg_path():
    base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(base, "2D15P-UA", "settings.json")


def load_cfg():
    c = dict(DEFAULTS)
    try:
        with open(cfg_path(), encoding="utf-8") as f: c.update(json.load(f))
    except Exception:
        pass
    return c


def save_cfg(c):
    try:
        os.makedirs(os.path.dirname(cfg_path()), exist_ok=True)
        with open(cfg_path(), "w", encoding="utf-8") as f: json.dump(c, f, ensure_ascii=False, indent=1)
    except Exception:
        pass


def fmt_si(v, unit="V", prec=4):
    if v is None: return "—"
    if unit in ("%", ""): return ("%." + str(prec) + "g%s") % (v, (" " + unit) if unit else "")
    a = abs(v)
    for k, p in ((1e-9, "n"), (1e-6, "µ"), (1e-3, "m"), (1, ""), (1e3, "k"), (1e6, "M")):
        if a < k * 1000 or k == 1e6:
            return ("%." + str(prec) + "g %s%s") % (v / k, p, unit)
    return "%g %s" % (v, unit)


HELP = {"uk": [
 ("Що це за програма", "Програма показує на комп'ютері дані приладу FNIRSI 2D15P з прошивкою UA mod: покази мультиметра і виміри осцилографа в реальному часі, будує графіки, веде журнал вимірів і записує дані у файл CSV (відкривається в Excel, LibreOffice тощо). Керування приладом лишається на самому приладі: програма лише читає дані."),
 ("Безпека — прочитайте обов'язково", "Коли прилад з'єднано з комп'ютером кабелем USB, земля щупів осцилографа з'єднана із землею комп'ютера (перевірено: 0 Ом). Не під'єднуйте затискач землі щупа до точок, що не мають потенціалу землі: мережа 230 В, «гарячі» частини імпульсних блоків живлення, плаваючі кола. Інакше струм піде через щуп, прилад, кабель і комп'ютер — це може їх пошкодити і бути небезпечним для вас. Для таких вимірів від'єднайте кабель USB і працюйте від акумулятора. \n\nКатегорія вимірювань. В інструкції виробника на весь прилад вказано CAT I 300 В (ступінь забруднення 1). На корпусі біля гнізд мультиметра нанесено CAT III 1000 В / CAT IV 600 В, а біля входів осцилографа маркування немає. Значення суперечать одне одному — дотримуйтесь нижчого, CAT I 300 В: прилад не призначено для вимірів у мережі 230 В. Діапазони мультиметра (1000 В постійної, 750 В змінної) — це межі вимірювання, а не категорія захисту.\n\nШтекери щупів. Недотиснутий штекер (особливо чорний, COM) дає неправильні або нестабільні покази. Перед виміром перевірте, що обидва штекери вставлені до кінця. Програма нагадує про це під час підключення і зміни функції мультиметра.\n\nПопередження показується під час кожного запуску; вимкнути його і нагадування можна в Налаштуваннях."),
 ("Підключення", "1. Увімкніть прилад і з'єднайте його з комп'ютером кабелем USB (USB-диск у меню приладу вмикати не треба).\n2. Натисніть «Автопошук» — програма сама знайде порт приладу. Або виберіть порт у списку (у Windows — «USB Serial Device (COM…)») і натисніть «Підключити».\n3. Крапка біля напису стану: зелена — зв'язок є; жовта — пошук; червона — зв'язок втрачено; сіра — не підключено.\n⟳ — оновити список портів. Якщо в Налаштуваннях увімкнено автопідключення, програма під'єднається сама під час запуску."),
 ("Вкладка «Мультиметр»", "Увімкніть мультиметр на самому приладі.\n• Індикатор: великі цифри, одиниця і назва величини (напруга, опір, ємність…). Значки: HOLD — показ утримано на приладі; REL — відносний вимір (нуль запам'ятовано довгим натисканням Run); OL — перевантаження/обрив; AUTO — автодіапазон; помилка — прилад повідомив про помилку.\n• Цифри самі збільшуються разом із вікном.\n• Статистика: мінімум, максимум, середнє і кількість вимірів від останнього скидання. «Скинути» — почати заново.\n• Графік: як змінювався показ у часі. «Пауза» — зупинити оновлення (прилад працює далі), «Очистити» — стерти графік.\n• «Копіювати» — поточний показ у буфер обміну.\n• «Великий показ» — окреме вікно з величезними цифрами, щоб бачити показ здалеку. F11 — на весь екран, Esc або подвійний клік — закрити."),
 ("Журнал вимірів", "Для серійних вимірів, наприклад сортування акумуляторів чи резисторів.\n• «Журнал ▸» відкриває панель праворуч.\n• «Записати» або клавіша Пробіл додає поточний показ у таблицю з номером, часом і міткою.\n• «Мітка» — довільний підпис до наступних записів (наприклад, «партія 2»).\n• «Автозапис стабільного значення»: програма сама записує показ, коли він тримається незмінним близько секунди, і подає звуковий сигнал. Наступний запис можливий лише після того, як показ зміниться (щупи прибрали — показ упав або OL). Нульові покази не записуються.\n• Унизу — кількість, мінімум, максимум, середнє і розкид записаних значень.\n• «Видалити» — прибрати виділені рядки, «Очистити» — весь журнал, «Експорт CSV» — зберегти таблицю у файл."),
 ("Вкладка «Осцилограф»", "Увімкніть осцилограф на самому приладі (бажано з сигналом на вході).\n• Угорі — розгортка (час на поділку) і стан Run/Stop; у картці кожного каналу — чутливість (вольт на поділку) або «вимкнено».\n• Картки каналів: усі 13 вимірів, які рахує прилад, — частота, період, заповнення, тривалість імпульсів, кількість фронтів і спадів, розмах, максимум, мінімум, середнє, діюче (RMS). Яскравим показано виміри, увімкнені на екрані приладу, сірим — решту.\n• Прилад рахує виміри лише тоді, коли на його екрані ввімкнено хоча б один вимір; інакше програма покаже підказку.\n• «>» перед значенням — сигнал виходить за верх або низ екрана, справжнє значення більше; «<» — менше. «—» — прилад не може виміряти (наприклад, замало періодів на екрані для частоти).\n• Графік показує обраний вимір для обох каналів у часі; під ним — мінімум і максимум.\n• Форма сигналу на комп'ютер не передається: її малює всередині приладу окрема мікросхема (ПЛІС), і забрати картинку можна лише із зупинкою вимірювань."),
 ("Запис у CSV", "«Запис CSV» — почати записувати всі отримані дані у файл (кожен рядок — час і значення). Повторне натискання — зупинити. Унизу праворуч видно назву файлу і кількість рядків. Роздільник стовпців вибирається в Налаштуваннях (для української версії Excel зручна крапка з комою)."),
 ("Знімок", "«Знімок» зберігає картинку вікна програми у файл PNG (потрібна бібліотека Pillow: pip install pillow)."),
 ("Налаштування", "Тема (темна/світла), розмір шрифту, колір цифр індикатора, мова, період опитування (як часто запитувати прилад; менше — частіше оновлення), кількість точок на графіку, автопідключення, роздільник CSV, попередження про безпеку. Усе зберігається і діє під час наступного запуску."),
 ("Якщо щось не працює", "• «Прилад не відповідає»: потрібна прошивка UA mod з підтримкою комп'ютера; перевірте кабель (деякі кабелі лише заряджають) і що інша програма (PuTTY тощо) не тримає порт.\n• «Увімкніть на приладі мультиметр/осцилограф»: програма показує дані лише того приладу, який зараз увімкнено на самому 2D15P.\n• Режим USB-диска на приладі вимикає обмін — вийдіть із нього."),
], "en": [
 ("What this program does", "It shows the data of a FNIRSI 2D15P running the UA mod firmware on your computer: multimeter readings and oscilloscope measurements in real time, charts, a measurement log and CSV recording (opens in Excel, LibreOffice, etc.). The device is still controlled on the device itself; the program only reads data."),
 ("Safety — please read", "While the device is connected by USB, the oscilloscope probe ground is connected to the computer ground (measured: 0 Ω). Do not clip the probe ground to points that are not at ground potential: 230 V mains, live parts of switching power supplies, floating circuits. Current would flow through the probe, the device, the cable and the computer — this can damage them and be dangerous to you. For such measurements unplug USB and run on battery. \n\nMeasurement category. The manufacturer's manual states CAT I 300 V (pollution degree 1) for the whole device. The case next to the multimeter jacks is marked CAT III 1000 V / CAT IV 600 V; the oscilloscope inputs are not marked. The values contradict each other — follow the lower one, CAT I 300 V: the device is not intended for measurements on 230 V mains. The multimeter ranges (1000 V DC, 750 V AC) are measuring limits, not a protection category.\n\nProbe plugs. A plug that is not fully inserted (especially the black COM one) gives wrong or unstable readings. Check both plugs before measuring. The program reminds you on connect and on a multimeter function change.\n\nThe warning is shown on every start; it and the reminder can be turned off in Settings."),
 ("Connecting", "1. Switch the device on and connect it by USB (no need to enable the USB drive in the device menu).\n2. Press “Auto-detect” — the program finds the device port. Or choose the port in the list (Windows: “USB Serial Device (COM…)”) and press “Connect”.\n3. Status dot: green — connected; yellow — searching; red — connection lost; grey — not connected.\n⟳ refreshes the port list. With auto-connect enabled in Settings the program connects on start."),
 ("Multimeter tab", "Switch the device to the multimeter.\n• Display: big digits, unit and quantity name. Badges: HOLD — reading held on the device; REL — relative mode (zero stored with a long press of Run); OL — overload/open; AUTO — auto range; error — the device reported an error.\n• Digits grow with the window.\n• Statistics: minimum, maximum, average and count since the last reset.\n• Chart: reading over time. “Pause” stops updating (the device keeps working), “Clear” erases the chart.\n• “Copy” copies the current reading.\n• “Big display” opens a window with huge digits for reading from a distance. F11 — full screen, Esc or double-click — close."),
 ("Measurement log", "For series of measurements, e.g. sorting batteries or resistors.\n• “Log ▸” opens the panel on the right.\n• “Add” or the Space key adds the current reading with number, time and label.\n• “Label” — free text for the next entries.\n• “Auto-add stable value”: the program records the reading itself when it stays steady for about a second, and beeps. The next entry is possible only after the reading changes (probes removed — reading dropped or OL). Zero readings are not recorded.\n• Below: count, minimum, maximum, average and spread.\n• “Delete” removes selected rows, “Clear” — the whole log, “Export CSV” saves the table."),
 ("Oscilloscope tab", "Switch the device to the oscilloscope (preferably with a signal).\n• At the top — timebase (time per division) and Run/Stop; each channel card shows its sensitivity (volts per division) or “off”.\n• Channel cards: all 13 measurements the device computes — frequency, period, duty, pulse widths, rising and falling edge counts, peak-to-peak, maximum, minimum, average, RMS. Measurements enabled on the device screen are bright, the rest are grey.\n• The device computes measurements only while at least one is enabled on its screen; otherwise the program shows a hint.\n• “>” before a value — the signal goes beyond the top or bottom of the screen, the real value is larger; “<” — smaller. “—” — the device cannot measure (e.g. too few periods on screen for frequency).\n• The chart shows the selected measurement for both channels over time, with minimum and maximum below.\n• The waveform itself is not transferred: it is drawn inside the device by a separate chip (FPGA), and taking the picture requires stopping acquisition."),
 ("CSV recording", "“Record CSV” starts writing all received data to a file; press again to stop. The file name and row count are shown bottom right. The column separator is chosen in Settings."),
 ("Screenshot", "“Screenshot” saves the program window as a PNG file (requires Pillow: pip install pillow)."),
 ("Settings", "Theme, font size, digit colour, language, polling period, chart points, auto-connect, CSV separator, safety warning. Everything is saved for the next start."),
 ("Troubleshooting", "• “The device does not respond”: UA mod firmware with PC support is required; check the cable (some cables only charge) and that no other program (PuTTY, etc.) holds the port.\n• “Switch the device to …”: the program shows data only for the instrument currently active on the 2D15P.\n• USB drive mode on the device disables communication — leave it."),
]}

# ---------------------------------------------------------------- фільтр викидів мультиметра
class DmmFilter:
    """Медіана з трьох останніх відліків прибирає поодинокі викиди (одиничні стрибки на кілька вольт).
    Напруга, менша за поріг (0,0140 В), показується лише коли щонайменше два з трьох відліків збігаються
    (різниця не більша за 3 одиниці останнього розряду), інакше показується 0 (шум на висячих щупах)."""
    SMALL_V = 0.0140
    def __init__(self): self.key = None; self.h = []
    @staticmethod
    def _small(v, unit): return unit in (0, 1) and abs(v) * (1e-3 if unit == 0 else 1.0) < DmmFilter.SMALL_V
    def push(self, key, val, digits, unit):
        if key != self.key: self.key = key; self.h = []
        self.h.append(val); self.h = self.h[-3:]
        if len(self.h) < 3: return 0.0 if self._small(val, unit) else val
        out = sorted(self.h)[1]
        if self._small(out, unit):
            tol = 3 * 10 ** (-digits)
            if sum(1 for x in self.h if abs(x - out) <= tol) < 2: return 0.0
        return out

# ---------------------------------------------------------------- обмін з приладом
class Device:
    def __init__(self, port):
        self.ser = serial.Serial(port, 115200, timeout=0.03)
        time.sleep(0.15)
        self.ser.reset_input_buffer()
        self.port = port

    def close(self):
        try: self.ser.close()
        except Exception: pass

    def _req(self, cmd, n, wait=0.4):
        self.ser.reset_input_buffer(); self.ser.write(cmd)
        d = bytearray(); t = time.perf_counter()
        while len(d) < n and time.perf_counter() - t < wait:
            d += self.ser.read(n - len(d))
        return bytes(d)

    def _text(self, cmd, wait=0.3):
        self.ser.reset_input_buffer(); self.ser.write(cmd)
        d = bytearray(); t = time.perf_counter(); last = t
        while time.perf_counter() - t < wait:
            c = self.ser.read(128)
            if c:
                d += c; last = time.perf_counter()
                if b"\n" in d: break
            elif d and time.perf_counter() - last > 0.03:
                break
        return d.decode("latin1").strip()

    def ping(self): return self._req(b"PING", 4) == b"PONG"
    def idn(self): return self._text(b"*IDN?")

    def status(self):
        r = self._req(b"STA?", 8)
        if len(r) != 8 or r[:2] != b"ST": return None
        return {"instr": r[2] & 0x3F, "shot": bool(r[2] & 0x40), "run": r[3], "trig": r[4], "tb": r[5], "ch": r[6]}

    def dmm(self):
        r = self._req(b"DMM?", 20)
        if len(r) != 20 or r[:2] != b"DM": return None
        func, unit, digits, flag, hold, rel, relf = struct.unpack_from("<7B", r, 2)
        sub = r[9]            # 1 = постійний, 2 = змінний (прошивка PC3+; у PC2 тут завжди 0)
        val, ref = struct.unpack_from("<2f", r, 12)
        # REL у прошивці зберігає функцію кодом заголовка [+0x461]: 1 пост. напруга, 3 опір, 5 діод, 7 ємність;
        # [+0x460] нумерує інакше (1, 2, 4, 5). 0 = Авто: функцію визначає прилад, приймаємо.
        relf_ok = func == 0 or {1: 1, 3: 2, 5: 4, 7: 5}.get(relf) == func
        if rel and relf_ok and unit < len(REL_SCALE) and REL_SCALE[unit]:
            val -= ref / REL_SCALE[unit]
        else:
            rel = 0
        return {"func": func, "unit": unit, "digits": digits, "flag": flag, "hold": hold, "rel": rel, "val": val, "sub": sub}

    def meas(self, ch, what):
        return self._text(("MEAS:CH%d:%s" % (ch, what)).encode())

    def settings(self):
        r = self._req(b"SET?", 4 + 0x108, wait=0.5)
        if len(r) != 4 + 0x108 or r[:2] != b"SE": return None
        return parse_set(r[4:])


class DemoDevice:
    port = "DEMO"
    def __init__(self, app): self.app = app; self.t0 = time.time()
    def close(self): pass
    def ping(self): return True
    def idn(self): return "FNIRSI 2D15P, NULL, V2.7.0.7 (demo)"
    def status(self):
        return {"instr": 1 if self.app.cur_tab == 0 else 2, "shot": False, "run": 1, "trig": 0, "tb": 19, "ch": 3}
    def dmm(self):
        t = time.time() - self.t0
        return {"func": 5, "unit": 3, "digits": 4, "flag": 0, "hold": 0, "rel": 0,
                "val": 4.698 + 0.004 * math.sin(t / 3) + random.uniform(-0.0004, 0.0004)}
    def meas(self, ch, what):
        t = time.time() - self.t0
        a = (1.0 if ch == 1 else 0.33) * (1 + 0.05 * math.sin(t / 4)) + random.uniform(-0.005, 0.005)
        v = {"VPP": 2 * a, "VAVG": a * 0.02, "VRMS": a * 0.707, "VMAX": a, "VMIN": -a}[what]
        return ("%.2fV" % v) if abs(v) >= 1 else ("%.1fmV" % (v * 1000))
    def settings(self):
        t = time.time() - self.t0; b = bytearray(0x108)
        b[1] = 16; b[0x2F] = 1; b[0xA] = 3; b[0x2C] = 0x67; b[0x106] = 0; b[0x44] = 0
        struct.pack_into("<II", b, 0xF4, 0x1C03, 0x0403)
        for ch, a, f in ((0, 1.0, 1000.0), (1, 0.33, 1000.0)):
            a *= 1 + 0.05 * math.sin(t / 4) + random.uniform(-0.003, 0.003); fr = f * (1 + 0.001 * math.sin(t / 5))
            b[0x51 + ch * 13] = 0xC0; b[0x52 + ch * 13] = 0x40; b[0x55 + ch * 13] = 5; b[0x56 + ch * 13] = 5
            vals = [fr, 1e3 / fr, 50.2, 49.8, 0.502 / fr * 1e3, 0.498 / fr * 1e3, 10, 10, a * 1000 * 0.999, a * 1000 * 0.01,
                    2 * a, a, -a]
            units = [0, 5, 7, 7, 5, 5, 0, 0, 8, 8, 9, 9, 9]
            for i in range(13):
                struct.pack_into("<f", b, 0x70 + ch * 0x34 + i * 4, vals[i]); b[0xD8 + ch * 13 + i] = units[i]
        return parse_set(bytes(b))


def parse_meas(s):
    if not s or s.upper().startswith("ERR"): return None
    num = ""; i = 0
    while i < len(s) and (s[i].isdigit() or s[i] in "+-.eE"): num += s[i]; i += 1
    unit = s[i:].strip()
    try: v = float(num)
    except ValueError: return None
    return v * {"mV": 1e-3, "uV": 1e-6, "µV": 1e-6, "V": 1, "kV": 1e3}.get(unit, 1)


# ---------------------------------------------------------------- графік
def fmt_plain(v, dg=None):
    """Число без наукового запису: зі стільки знаків, скільки показує прилад (dg), або без зайвих нулів."""
    if abs(v) < 1e-9: v = 0.0
    if dg is None: t = ("%.6f" % v).rstrip("0").rstrip(".")
    else:
        t = "%.*f" % (dg, v)
        if float(t) == 0: t = "%.*f" % (dg, 0.0)
    return "0" if t in ("-0", "") else t


def nice_ticks(lo, hi, n=5):
    span = hi - lo
    if span <= 0: return [lo]
    raw = span / n; mag = 10 ** math.floor(math.log10(raw)); step = mag
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag: step = m * mag; break
    s = math.ceil(lo / step) * step; out = []
    while s <= hi + step * 1e-9: out.append(s); s += step
    return out


class Chart(tk.Canvas):
    """Графік кількох рядів у часі: ряди = {ім'я: (колір, [(t, v)])}."""
    def __init__(self, master, app, unit_fmt=None):
        super().__init__(master, highlightthickness=0, bd=0, height=220)
        self.app = app; self.series = {}; self.unit_fmt = unit_fmt or (lambda v: "%.6g" % v)
        self.bind("<Configure>", lambda e: self.redraw())

    min_span = 0.0     # найменший розмах осі Y (щоб розряд, що мерехтить, не виглядав як величезні стрибки)
    def set_series(self, name, color, label=None):
        if name not in self.series: self.series[name] = [color, [], label]
        else: self.series[name][0] = color; self.series[name][2] = label

    def add(self, name, t, v):
        s = self.series[name][1]; s.append((t, v))
        lim = self.app.cfg["points"]
        if len(s) > lim: del s[:len(s) - lim]

    def clear(self):
        for s in self.series.values(): s[1].clear()
        self.redraw()

    def redraw(self):
        p = self.app.pal; f = self.app.fonts
        self.delete("all"); self.configure(bg=p["panel"])
        w, h = self.winfo_width(), self.winfo_height()
        if w < 50 or h < 50: return
        L, R, T, B = 70 * self.app.fs, 14, 14, 28 * self.app.fs
        pts = [(t, v) for _, s, _lb in self.series.values() for t, v in s if v is not None]
        self.create_rectangle(L, T, w - R, h - B, outline=p["grid"])
        if len(pts) < 2:
            self.create_text((L + w - R) / 2, (T + h - B) / 2, text="…", fill=p["muted"], font=f["small"]); return
        t1 = max(t for t, _ in pts); t0 = min(t for t, _ in pts)
        if t1 - t0 < 1: t0 = t1 - 1
        lo = min(v for _, v in pts); hi = max(v for _, v in pts)
        if hi - lo < 1e-12: d = abs(hi) * 0.01 or 1e-6; lo -= d; hi += d
        if hi - lo < self.min_span: c = (hi + lo) / 2; lo = c - self.min_span / 2; hi = c + self.min_span / 2
        pad = (hi - lo) * 0.08; lo -= pad; hi += pad
        X = lambda t: L + (t - t0) / (t1 - t0) * (w - R - L)
        Y = lambda v: h - B - (v - lo) / (hi - lo) * (h - B - T)
        for v in nice_ticks(lo, hi, 5):
            y = Y(v); self.create_line(L, y, w - R, y, fill=p["grid"], dash=(2, 3))
            self.create_text(L - 6, y, text=self.unit_fmt(v), anchor="e", fill=p["muted"], font=f["small"])
        for tv in nice_ticks(t0 - t1, 0, 6):
            x = X(t1 + tv); self.create_line(x, T, x, h - B, fill=p["grid"], dash=(2, 3))
            self.create_text(x, h - B + 4, text="%g %s" % (round(tv, 1), self.app.t("seconds")), anchor="n",
                             fill=p["muted"], font=f["small"])
        for color, s, _lb in self.series.values():
            seg = []
            for t, v in s:
                if v is None:
                    if len(seg) >= 4: self.create_line(*seg, fill=color, width=2)
                    seg = []; continue
                seg += [X(t), Y(v)]
            if len(seg) >= 4: self.create_line(*seg, fill=color, width=2, smooth=False)
            last = next(((t, v) for t, v in reversed(s) if v is not None), None)
            if last: x, y = X(last[0]), Y(last[1]); self.create_oval(x - 4, y - 4, x + 4, y + 4, fill=color, outline=p["panel"], width=2)
        lx = w - R - 8
        for color, s, lb in reversed(list(self.series.values())):
            if not lb: continue
            tid = self.create_text(lx, T + 10, text=lb, anchor="e", fill=p["fg"], font=f["small"])
            x0 = self.bbox(tid)[0]; self.create_rectangle(x0 - 16, T + 6, x0 - 6, T + 14, fill=color, outline="")
            lx = x0 - 26


# ---------------------------------------------------------------- статистика
class Stats:
    def __init__(self): self.reset()
    def reset(self): self.n = 0; self.s = 0.0; self.lo = None; self.hi = None; self.last = None
    def add(self, v):
        if v is None: return
        self.n += 1; self.s += v; self.last = v
        self.lo = v if self.lo is None else min(self.lo, v)
        self.hi = v if self.hi is None else max(self.hi, v)
    @property
    def avg(self): return self.s / self.n if self.n else None



# ---------------------------------------------------------------- сучасні елементи
class Segmented(tk.Frame):
    """Перемикач-«пігулка»: items = [(значення, текст)]."""
    def __init__(self, master, app, items, value, command):
        p = app.pal
        super().__init__(master, bg=p["grid"], padx=1, pady=1)
        self.app, self.cmd, self.val, self.btns = app, command, value, {}
        for v, txt in items:
            b = tk.Label(self, text=txt, font=app.fonts["base"], padx=12, pady=4, cursor="hand2")
            b.pack(side="left", padx=(0, 1)); b.bind("<Button-1>", lambda e, v=v: self.set(v, True)); self.btns[v] = b
        self.paint()
    def paint(self):
        p = self.app.pal
        for v, b in self.btns.items():
            on = v == self.val
            b.config(bg=p["accent"] if on else p["panel"], fg="#ffffff" if on else p["fg"])
    def set(self, v, fire=False):
        self.val = v; self.paint()
        if fire: self.cmd(v)


class Toggle(tk.Frame):
    """Перемикач увімкнено/вимкнено з підписом."""
    def __init__(self, master, app, text, value, command, wrap=420):
        p = app.pal; bg = master.cget("bg")
        super().__init__(master, bg=bg)
        self.app, self.cmd, self.val = app, command, bool(value)
        z = app.fs
        self.cv = tk.Canvas(self, width=int(40 * z), height=int(22 * z), bg=bg, highlightthickness=0, cursor="hand2")
        self.cv.pack(side="left")
        l = tk.Label(self, text=text, bg=bg, fg=p["fg"], font=app.fonts["base"], wraplength=wrap, justify="left", cursor="hand2")
        l.pack(side="left", padx=(8, 0))
        for w in (self.cv, l): w.bind("<Button-1>", lambda e: self.flip())
        self.paint()
    def paint(self):
        p = self.app.pal; c = self.cv; c.delete("all"); z = self.app.fs
        w, h = int(40 * z), int(22 * z); r = h / 2
        col = p["accent"] if self.val else p["grid"]
        c.create_oval(0, 0, h, h, fill=col, outline=col); c.create_oval(w - h, 0, w, h, fill=col, outline=col)
        c.create_rectangle(r, 0, w - r, h, fill=col, outline=col)
        x = w - r if self.val else r
        c.create_oval(x - r + 3, 3, x + r - 3, h - 3, fill="#ffffff", outline="")
    def flip(self):
        self.val = not self.val; self.paint(); self.cmd(self.val)

# ---------------------------------------------------------------- програма
class App(tk.Tk):
    def __init__(self, demo=False):
        super().__init__()
        self.demo = demo; self.cfg = load_cfg()
        self.dev = None; self.q = queue.Queue(); self.stop_evt = threading.Event(); self.worker = None
        self.dflt = DmmFilter(); self.cur_tab = 0; self.paused = False; self.fw = ""; self.has_set = None
        self.journal = []; self.jr_open = False; self.j_note_text = ""; self.j_last = None; self.j_armed = True; self.j_recent = []
        self.last_dmm_full = None; self.dmm_func = None
        self.log_f = None; self.log_w = None; self.log_rows = 0
        self.dmm_stats = Stats(); self.sc_stats = {1: Stats(), 2: Stats()}
        self.dmm_unit = 1; self.last_dmm = None; self.t_start = time.time()
        self.fails = 0; self.state = "offline"
        self.geometry("1240x760"); self.minsize(1080, 660)
        try:
            ic = tk.PhotoImage(width=32, height=32); ic.put("#16181d", to=(0, 0, 32, 32)); ic.put("#3d8bfd", to=(2, 2, 30, 30))
            ic.put("#0d1117", to=(4, 4, 28, 28))
            for x in range(5, 27):
                y = int(16 - 8 * math.sin((x - 5) / 21 * 2 * math.pi)); ic.put("#f5d000", to=(x, y, x + 1, y + 2))
            self.iconphoto(True, ic); self._icon = ic
        except Exception:
            pass
        self.build()
        self.after(60, self.pump)
        self.bind_all("<space>", lambda e: (self.j_add() if self.cur_tab == 0 and not isinstance(e.widget, tk.Entry) else None))
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        if self.cfg["showsafe"]: self.after(300, self.safety)
        if demo: self.after(400, self.connect_demo)
        elif self.cfg["autoconnect"]: self.after(500, self.autosearch)

    def t(self, k): return TXT[self.cfg["lang"]].get(k, k)

    # ---------- оформлення ----------
    def apply_style(self):
        p = self.pal = dict(PAL[self.cfg["theme"]]); self.fs = FSCALE.get(self.cfg["font"], 1.0)
        p["lcd_fg"] = LCDCOL.get(self.cfg.get("lcdcol"), LCDCOL["c_green"])[0 if self.cfg["theme"] == "dark" else 1]
        fam = "Segoe UI" if sys.platform.startswith("win") else "DejaVu Sans"
        mono = "Consolas" if sys.platform.startswith("win") else "DejaVu Sans Mono"
        z = lambda n: max(7, int(round(n * self.fs)))
        self.fonts = {"base": (fam, z(10)), "small": (fam, z(9)), "bold": (fam, z(10), "bold"), "h": (fam, z(12), "bold"),
                      "title": (fam, z(14), "bold"), "lcd": (mono, z(54), "bold"), "unit": (fam, z(24)),
                      "val": (mono, z(16), "bold"), "badge": (fam, z(9), "bold")}
        st = ttk.Style(self); st.theme_use("clam")
        self.configure(bg=p["bg"])
        st.configure(".", background=p["bg"], foreground=p["fg"], font=self.fonts["base"], fieldbackground=p["panel2"],
                     bordercolor=p["grid"], lightcolor=p["panel"], darkcolor=p["panel"], troughcolor=p["panel2"])
        st.configure("TFrame", background=p["bg"]); st.configure("Card.TFrame", background=p["panel"])
        st.configure("TLabel", background=p["bg"], foreground=p["fg"])
        st.configure("Card.TLabel", background=p["panel"], foreground=p["fg"])
        st.configure("Muted.TLabel", background=p["panel"], foreground=p["muted"], font=self.fonts["small"])
        st.configure("H.TLabel", background=p["panel"], foreground=p["fg"], font=self.fonts["h"])
        st.configure("Title.TLabel", background=p["bg"], foreground=p["fg"], font=self.fonts["title"])
        st.configure("Bar.TLabel", background=p["bg"], foreground=p["muted"], font=self.fonts["small"])
        st.configure("TButton", background=p["panel2"], foreground=p["fg"], padding=(12, 6), borderwidth=0, focuscolor=p["panel2"])
        st.map("TButton", background=[("active", p["sel"]), ("disabled", p["panel"])], foreground=[("disabled", p["muted"])])
        st.configure("Accent.TButton", background=p["accent"], foreground="#ffffff", focuscolor=p["accent"])
        st.configure("Rec.TButton", background=p["bad"], foreground="#ffffff", focuscolor=p["bad"])
        st.map("Rec.TButton", background=[("active", p["bad"])])
        st.map("Accent.TButton", background=[("active", p["accent"])])
        st.configure("TNotebook", background=p["bg"], borderwidth=0, tabmargins=(6, 4, 6, 0))
        st.configure("TNotebook.Tab", background=p["bg"], foreground=p["muted"], padding=(16, 7), font=self.fonts["bold"],
                     borderwidth=0)
        st.map("TNotebook.Tab", background=[("selected", p["panel"]), ("active", p["panel2"])], foreground=[("selected", p["fg"])],
               lightcolor=[("selected", p["panel"])], bordercolor=[("selected", p["panel"])])
        st.configure("TNotebook.Tab", bordercolor=p["bg"], lightcolor=p["bg"], darkcolor=p["bg"])
        st.configure("TNotebook", bordercolor=p["panel"], lightcolor=p["panel"], darkcolor=p["panel"])
        st.configure("TCombobox", fieldbackground=p["panel2"], background=p["panel2"], foreground=p["fg"], arrowcolor=p["fg"])
        st.map("TCombobox", fieldbackground=[("readonly", p["panel2"])], foreground=[("readonly", p["fg"])],
               selectbackground=[("readonly", p["panel2"])], selectforeground=[("readonly", p["fg"])])
        self.option_add("*TCombobox*Listbox.background", p["panel2"]); self.option_add("*TCombobox*Listbox.foreground", p["fg"])
        self.option_add("*TCombobox*Listbox.selectBackground", p["sel"]); self.option_add("*TCombobox*Listbox.font", self.fonts["base"])
        st.configure("Card.TCheckbutton", background=p["panel"], foreground=p["fg"])
        st.map("Card.TCheckbutton", background=[("active", p["panel"])], indicatorcolor=[("selected", p["accent"]), ("!selected", p["panel2"])])
        st.configure("Card.TRadiobutton", background=p["panel"], foreground=p["fg"])
        st.map("Card.TRadiobutton", background=[("active", p["panel"])], indicatorcolor=[("selected", p["accent"]), ("!selected", p["panel2"])])
        st.configure("TSpinbox", fieldbackground=p["panel2"], foreground=p["fg"], arrowcolor=p["fg"], background=p["panel2"])

    def card(self, parent, title=None, **pack):
        f = ttk.Frame(parent, style="Card.TFrame", padding=12)
        if title: ttk.Label(f, text=title, style="H.TLabel").pack(anchor="w", pady=(0, 6))
        if pack: f.pack(**pack)
        return f

    def build(self):
        for w in self.winfo_children(): w.destroy()
        self.apply_style(); p = self.pal
        self.title(self.t("app") + "  " + VERSION + ("  —  " + self.t("demo") if self.demo else ""))
        # верхня панель
        top = ttk.Frame(self, padding=(14, 12, 14, 6)); top.pack(fill="x")
        brand = ttk.Frame(top); brand.pack(side="left")
        ttk.Label(brand, text="2D15P UA", style="Title.TLabel").pack(anchor="w")
        ttk.Label(brand, text="FNIRSI 2D15P  ·  UA mod  ·  " + self.t("ver") + " " + VERSION, style="Bar.TLabel").pack(anchor="w")
        right = ttk.Frame(top); right.pack(side="right")
        pill = tk.Frame(top, bg=p["panel"], padx=10, pady=5); pill.pack(side="left", padx=(18, 0))
        self.dot = tk.Canvas(pill, width=12, height=12, bg=p["panel"], highlightthickness=0); self.dot.pack(side="left", padx=(0, 6))
        self.conn_lbl = tk.Label(pill, text="", bg=p["panel"], fg=p["fg"], font=self.fonts["small"]); self.conn_lbl.pack(side="left")
        ttk.Button(right, text="?", width=3, command=self.open_help).pack(side="right", padx=(6, 0))
        ttk.Button(right, text=self.t("shot"), command=self.screenshot).pack(side="right", padx=(6, 0))
        self.port_cb = ttk.Combobox(right, width=22, state="readonly", font=self.fonts["base"]); self.port_cb.pack(side="left", padx=(0, 6))
        ttk.Button(right, text="⟳", width=3, command=self.scan).pack(side="left")
        ttk.Button(right, text=self.t("auto"), command=self.autosearch).pack(side="left", padx=6)
        self.conn_btn = ttk.Button(right, text=self.t("connect"), style="Accent.TButton", command=self.toggle)
        self.conn_btn.pack(side="left")
        # вкладки
        self.nb = ttk.Notebook(self); self.nb.pack(fill="both", expand=True, padx=12, pady=(6, 0))
        self.nb.bind("<<NotebookTabChanged>>", self.on_tab)
        self.build_dmm(); self.build_scope(); self.build_settings()
        # нижній рядок
        bar = ttk.Frame(self, padding=(12, 4, 12, 8)); bar.pack(fill="x")
        self.instr_lbl = ttk.Label(bar, text="", style="Bar.TLabel"); self.instr_lbl.pack(side="left")
        self.rec_lbl = tk.Label(bar, text="", bg=p["bg"], fg=p["bad"], font=self.fonts["badge"]); self.rec_lbl.pack(side="right")
        self.fw_bar = ttk.Label(bar, text=self.fw, style="Bar.TLabel"); self.fw_bar.pack(side="right", padx=16)
        self.scan(); self.set_conn_state(self.state)
        try: self.nb.select(self.cur_tab)
        except Exception: pass

    # ---------- мультиметр ----------
    def build_dmm(self):
        p = self.pal
        tab = ttk.Frame(self.nb, style="Card.TFrame", padding=10); self.nb.add(tab, text="  " + self.t("tab_dmm") + "  ")
        f = ttk.Frame(tab, style="Card.TFrame"); f.pack(side="left", fill="both", expand=True)
        self.build_journal(tab, f)
        up = ttk.Frame(f, style="Card.TFrame"); up.pack(fill="x")
        lcd = tk.Frame(up, bg=p["lcd_bg"], highlightbackground=p["grid"], highlightthickness=1)
        lcd.pack(side="left", fill="both", expand=True, padx=(0, 10))
        hdr = tk.Frame(lcd, bg=p["lcd_bg"]); hdr.pack(fill="x", padx=16, pady=(12, 0))
        self.dmm_q = tk.Label(hdr, text="", bg=p["lcd_bg"], fg=p["muted"], font=self.fonts["bold"], anchor="w")
        self.dmm_q.pack(side="left")
        self.badges = tk.Frame(hdr, bg=p["lcd_bg"]); self.badges.pack(side="right")
        self.badge_w = {}
        for k in ("ERR", "AUTO", "OL", "REL", "HOLD"):
            b = tk.Label(self.badges, text=k, font=self.fonts["badge"], padx=8, pady=2, bg=p["lcd_bg"], fg=p["lcd_bg"])
            b.pack(side="right", padx=(6, 0)); self.badge_w[k] = b
        row = tk.Frame(lcd, bg=p["lcd_bg"]); row.pack(fill="x", padx=16, pady=(4, 0))
        mono = self.fonts["lcd"][0]
        self.lcd_font = tkfont.Font(family=mono, size=self.fonts["lcd"][1], weight="bold")
        self.lcd_ufont = tkfont.Font(family=self.fonts["unit"][0], size=self.fonts["unit"][1])
        self.dmm_val = tk.Label(row, text="—", bg=p["lcd_bg"], fg=p["lcd_fg"], font=self.lcd_font, anchor="e")
        self.dmm_val.pack(side="left", fill="x", expand=True)
        self.dmm_unit_l = tk.Label(row, text="", bg=p["lcd_bg"], fg=p["lcd_fg"], font=self.lcd_ufont, anchor="w", width=4)
        self.lcd_box = lcd; lcd.bind("<Configure>", lambda e: self.fit_lcd())
        self.dmm_unit_l.pack(side="left", padx=(10, 0), pady=(22, 0))
        self.dmm_msg = tk.Label(lcd, text="", bg=p["lcd_bg"], fg=p["warn"], font=self.fonts["bold"])
        self.dmm_msg.pack(fill="x", padx=16, pady=(0, 4))
        self.dmm_tip = tk.Label(lcd, text="", bg=p["lcd_bg"], fg=p["warn"], font=self.fonts["small"])
        self.dmm_tip.pack(fill="x", padx=16, pady=(0, 10))
        st = ttk.Frame(up, style="Card.TFrame"); st.pack(side="left", fill="y")
        ttk.Label(st, text=self.t("stats"), style="H.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 6))
        self.dmm_stat_l = {}
        for i, k in enumerate(("min", "max", "avg", "n")):
            ttk.Label(st, text=self.t(k), style="Muted.TLabel").grid(row=i + 1, column=0, sticky="w", pady=2)
            l = ttk.Label(st, text="—", style="Card.TLabel", font=self.fonts["val"]); l.grid(row=i + 1, column=1, sticky="e", padx=(16, 0))
            self.dmm_stat_l[k] = l
        ttk.Button(st, text=self.t("reset"), command=self.reset_dmm_stats).grid(row=6, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        self.dmm_chart = Chart(f, self, self.dmm_axis_fmt); self.dmm_chart.pack(fill="both", expand=True, pady=(10, 6))
        self.dmm_chart.set_series("dmm", p["line"])
        bt = ttk.Frame(f, style="Card.TFrame"); bt.pack(fill="x")
        self.pause_btn = ttk.Button(bt, text=self.t("pause"), command=self.toggle_pause); self.pause_btn.pack(side="left")
        ttk.Button(bt, text=self.t("copy"), command=self.copy_dmm).pack(side="left", padx=6)
        ttk.Button(bt, text=self.t("big") + "  ⛶", command=self.open_big).pack(side="left", padx=(0, 6))
        ttk.Button(bt, text=self.t("clear"), command=lambda: (self.dmm_chart.clear())).pack(side="left")
        self.rec_btn1 = ttk.Button(bt, text=self.t("rec"), command=self.toggle_log); self.rec_btn1.pack(side="right")
        self.jr_btn = ttk.Button(bt, text=self.t("journal") + ("  ◂" if self.jr_open else "  ▸"), command=self.toggle_journal)
        self.jr_btn.pack(side="right", padx=6)

    # ---------- журнал вимірів ----------
    def build_journal(self, tab, main):
        p = self.pal
        jr = self.jr_frame = tk.Frame(tab, bg=p["panel2"], highlightbackground=p["grid"], highlightthickness=1)
        tk.Label(jr, text=self.t("journal"), bg=p["panel2"], fg=p["fg"], font=self.fonts["h"]).pack(anchor="w", padx=12, pady=(10, 6))
        nr = tk.Frame(jr, bg=p["panel2"]); nr.pack(fill="x", padx=12)
        tk.Label(nr, text=self.t("j_note") + ":", bg=p["panel2"], fg=p["muted"], font=self.fonts["small"]).pack(side="left")
        self.j_note = tk.Entry(nr, bg=p["panel"], fg=p["fg"], insertbackground=p["fg"], relief="flat", font=self.fonts["base"],
                               highlightthickness=1, highlightbackground=p["grid"], highlightcolor=p["accent"])
        self.j_note.pack(side="left", fill="x", expand=True, padx=(6, 0)); self.j_note.insert(0, self.j_note_text)
        br = tk.Frame(jr, bg=p["panel2"]); br.pack(fill="x", padx=12, pady=8)
        ttk.Button(br, text=self.t("j_add") + "  ␣", style="Accent.TButton", command=self.j_add).pack(side="left")
        ttk.Button(br, text=self.t("j_del"), command=self.j_del).pack(side="left", padx=6)
        ttk.Button(br, text=self.t("j_clear"), command=self.j_clear).pack(side="left")
        Toggle(jr, self, self.t("j_auto"), self.cfg["j_auto"], lambda v: self.set_cfg("j_auto", v), wrap=260).pack(anchor="w", padx=12)
        st = ttk.Style(self)
        st.configure("J.Treeview", background=p["panel"], fieldbackground=p["panel"], foreground=p["fg"], rowheight=int(24 * self.fs),
                     font=self.fonts["base"], borderwidth=0)
        st.configure("J.Treeview.Heading", background=p["panel2"], foreground=p["muted"], font=self.fonts["small"], borderwidth=0)
        st.map("J.Treeview", background=[("selected", p["sel"])], foreground=[("selected", p["fg"])])
        tf = tk.Frame(jr, bg=p["panel2"]); tf.pack(fill="both", expand=True, padx=12, pady=(8, 0))
        self.jt = ttk.Treeview(tf, style="J.Treeview", columns=("n", "t", "v", "note"), show="headings", height=10)
        for c, k, w, a in (("n", "j_num", 36, "e"), ("t", "time", 74, "center"), ("v", "value", 118, "e"), ("note", "j_note", 100, "w")):
            self.jt.heading(c, text=self.t(k)); self.jt.column(c, width=int(w * self.fs), anchor=a, stretch=(c == "note"))
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.jt.yview); self.jt.configure(yscrollcommand=sb.set)
        self.jt.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")
        self.j_sum = tk.Label(jr, text="", bg=p["panel2"], fg=p["fg"], font=self.fonts["small"], justify="left", anchor="w")
        self.j_sum.pack(fill="x", padx=12, pady=8)
        ttk.Button(jr, text=self.t("j_export"), command=self.j_export).pack(fill="x", padx=12, pady=(0, 12))
        for e in self.journal: self.jt.insert("", "end", values=(e["n"], e["t"], "%s %s" % (e["txt"], e["unit"]), e["note"]))
        self.j_summary()
        if self.jr_open: jr.pack(side="right", fill="y", padx=(10, 0), before=main)

    def toggle_journal(self):
        self.jr_open = not self.jr_open
        add = int(400 * self.fs)
        if self.wm_state() == "normal":
            w, h = self.winfo_width(), self.winfo_height(); sw = self.winfo_screenwidth()
            nw = min(w + add, sw - 20) if self.jr_open else max(w - add, 1080)
            self.geometry("%dx%d" % (nw, h))
        if self.jr_open: self.jr_frame.pack(side="right", fill="y", padx=(10, 0), before=self.jr_frame.master.winfo_children()[0])
        else: self.jr_frame.pack_forget()
        self.jr_btn.config(text=self.t("journal") + ("  ◂" if self.jr_open else "  ▸"))

    def j_add(self, auto=False):
        if not self.last_dmm_full: return
        txt, unit, val = self.last_dmm_full
        self.j_note_text = self.j_note.get()
        e = {"n": len(self.journal) + 1, "t": datetime.datetime.now().strftime("%H:%M:%S"), "txt": txt, "unit": unit,
             "val": val, "note": self.j_note_text}
        self.journal.append(e)
        iid = self.jt.insert("", "end", values=(e["n"], e["t"], "%s %s" % (txt, unit), e["note"])); self.jt.see(iid)
        self.j_last = val; self.j_armed = False; self.j_summary()
        if auto: self.bell()

    def j_del(self):
        sel = self.jt.selection()
        if not sel: return
        idx = sorted((self.jt.index(i) for i in sel), reverse=True)
        for i in idx: del self.journal[i]
        for n, e in enumerate(self.journal, 1): e["n"] = n
        self.jt.delete(*self.jt.get_children())
        for e in self.journal: self.jt.insert("", "end", values=(e["n"], e["t"], "%s %s" % (e["txt"], e["unit"]), e["note"]))
        self.j_summary()

    def j_clear(self):
        if self.journal and messagebox.askyesno(self.t("journal"), self.t("j_clear_q")):
            self.journal.clear(); self.jt.delete(*self.jt.get_children()); self.j_last = None; self.j_summary()

    def j_summary(self):
        vals = [e["val"] for e in self.journal if e["val"] is not None]
        if not vals: self.j_sum.config(text=self.t("j_empty")); return
        u = self.journal[-1]["unit"]; lo, hi = min(vals), max(vals); avg = sum(vals) / len(vals)
        self.j_sum.config(text="%s: %d\n%s: %.6g %s\n%s: %.6g %s\n%s: %.6g %s\n%s: %.6g %s" % (
            self.t("n"), len(self.journal), self.t("min"), lo, u, self.t("max"), hi, u, self.t("avg"), avg, u,
            self.t("j_spread"), hi - lo, u))

    def j_export(self):
        if not self.journal: return
        name = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")],
                                            initialfile="2d15p_journal_%s.csv" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
        if not name: return
        with open(name, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=self.cfg["csvsep"])
            w.writerow([self.t("j_num"), self.t("time"), self.t("value"), self.t("unit"), self.t("j_note")])
            for e in self.journal: w.writerow([e["n"], e["t"], e["txt"], e["unit"], e["note"]])

    def j_auto_check(self, val, digits):
        """Автозапис: значення стабільне ~1 с, відрізняється від попереднього запису, не OL і не «нуль»."""
        if not self.cfg["j_auto"]: return
        self.j_recent.append(val); self.j_recent = self.j_recent[-6:]
        if val is None:
            self.j_armed = True; return
        if self.j_last is not None and abs(val - self.j_last) > max(abs(self.j_last) * 0.05, 10 ** -max(digits, 0) * 5):
            self.j_armed = True
        step = 10 ** -max(min(digits, 6), 0)
        if abs(val) <= step * 5: self.j_armed = True; return
        r = self.j_recent[-5:]
        if len(r) < 5 or any(x is None for x in r): return
        if max(r) - min(r) <= max(abs(val) * 0.002, step * 2) and self.j_armed:
            self.j_armed = False; self.j_add(auto=True)

    def fit_lcd(self):
        w, h = self.lcd_box.winfo_width(), self.lcd_box.winfo_height()
        if w < 50: return
        chars = max(len(self.dmm_val.cget("text")), 7)
        px = int(min(h * 0.5, (w - 140 * self.fs) / (chars * 0.62)))
        px = max(24, px)
        if abs(self.lcd_font.cget("size") + px) > 1:
            self.lcd_font.configure(size=-px); self.lcd_ufont.configure(size=-max(14, int(px * 0.42)))

    def dmm_axis_fmt(self, v):
        return fmt_plain(v)

    # ---------- осцилограф ----------
    def build_scope(self):
        p = self.pal
        f = ttk.Frame(self.nb, style="Card.TFrame", padding=10); self.nb.add(f, text="  " + self.t("tab_scope") + "  ")
        top = tk.Frame(f, bg=p["panel"]); top.pack(fill="x", pady=(0, 8))
        self.sc_info = tk.Label(top, text="", bg=p["panel"], fg=p["fg"], font=self.fonts["bold"], anchor="w")
        self.sc_info.pack(side="left")
        self.sc_hint = tk.Label(top, text="", bg=p["panel"], fg=p["warn"], font=self.fonts["small"], anchor="e")
        self.sc_hint.pack(side="right")
        up = ttk.Frame(f, style="Card.TFrame"); up.pack(fill="x")
        self.sc_cells = {}; self.sc_head = {}; self.sc_card = {}
        for ch in (1, 2):
            col = p["ch%d" % ch]
            c = tk.Frame(up, bg=p["panel2"], highlightbackground=col, highlightthickness=2); self.sc_card[ch] = c
            c.pack(side="left", fill="both", expand=True, padx=(0, 10) if ch == 1 else 0)
            hd = tk.Frame(c, bg=p["panel2"]); hd.pack(fill="x", padx=12, pady=(8, 4))
            tk.Label(hd, text=self.t("ch%d" % ch), bg=p["panel2"], fg=col, font=self.fonts["h"]).pack(side="left")
            self.sc_head[ch] = tk.Label(hd, text="", bg=p["panel2"], fg=p["muted"], font=self.fonts["base"])
            self.sc_head[ch].pack(side="right")
            g = tk.Frame(c, bg=p["panel2"]); g.pack(fill="x", padx=12, pady=(0, 10))
            g.columnconfigure(1, weight=1); g.columnconfigure(4, weight=1); g.columnconfigure(2, minsize=int(24 * self.fs))
            for cc, idxs in enumerate(SM_ORDER):
                for r, i in enumerate(idxs):
                    tk.Label(g, text=self.t(SM_KEYS[i]), bg=p["panel2"], fg=p["muted"], font=self.fonts["small"]).grid(
                        row=r, column=cc * 3, sticky="w", pady=1)
                    l = tk.Label(g, text="—", bg=p["panel2"], fg=p["fg"], font=self.fonts["val"], anchor="e")
                    l.grid(row=r, column=cc * 3 + 1, sticky="e", padx=(12, 0)); self.sc_cells[(ch, i)] = l
        sel = ttk.Frame(f, style="Card.TFrame"); sel.pack(fill="x", pady=(10, 0))
        ttk.Label(sel, text=self.t("chart") + ":", style="Card.TLabel").pack(side="left")
        self.sc_param = ttk.Combobox(sel, values=[self.t(SM_KEYS[i]) for i in SM_ORDER[1] + SM_ORDER[0]], width=18,
                                     state="readonly", font=self.fonts["base"])
        self.sc_param.current(0); self.sc_param.pack(side="left", padx=6)
        self.sc_param.bind("<<ComboboxSelected>>", lambda e: self.sc_reset())
        self.sc_msg = ttk.Label(sel, text="", style="Card.TLabel", foreground=p["warn"], font=self.fonts["bold"]); self.sc_msg.pack(side="left", padx=12)
        self.sc_q = "V"
        self.sc_chart = Chart(f, self, lambda v: fmt_si(v, self.sc_q, 6)); self.sc_chart.pack(fill="both", expand=True, pady=(8, 6))
        self.sc_chart.set_series(1, p["ch1"], self.t("ch1")); self.sc_chart.set_series(2, p["ch2"], self.t("ch2"))
        bt = ttk.Frame(f, style="Card.TFrame"); bt.pack(fill="x")
        self.pause_btn2 = ttk.Button(bt, text=self.t("pause"), command=self.toggle_pause); self.pause_btn2.pack(side="left")
        ttk.Button(bt, text=self.t("clear"), command=lambda: self.sc_chart.clear()).pack(side="left", padx=6)
        self.sc_stat_lbl = ttk.Label(bt, text="", style="Muted.TLabel"); self.sc_stat_lbl.pack(side="left", padx=10)
        self.rec_btn2 = ttk.Button(bt, text=self.t("rec"), command=self.toggle_log); self.rec_btn2.pack(side="right")

    def sc_reset(self):
        self.sc_chart.clear(); [s.reset() for s in self.sc_stats.values()]; self.sc_stat_lbl.config(text="")

    def sc_sel(self):
        return (SM_ORDER[1] + SM_ORDER[0])[self.sc_param.current()]

    # ---------- налаштування ----------
    def build_settings(self):
        outer = ttk.Frame(self.nb, style="Card.TFrame", padding=14); self.nb.add(outer, text="  " + self.t("tab_set") + "  ")
        cols = ttk.Frame(outer, style="Card.TFrame"); cols.pack(fill="both", expand=True)
        left = ttk.Frame(cols, style="Card.TFrame"); left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right = ttk.Frame(cols, style="Card.TFrame"); right.pack(side="left", fill="both", expand=True)
        p = self.pal

        def section(parent, key):
            fr = tk.Frame(parent, bg=p["panel2"], highlightbackground=p["grid"], highlightthickness=1)
            fr.pack(fill="x", pady=(0, 12))
            tk.Label(fr, text=self.t(key), bg=p["panel2"], fg=p["fg"], font=self.fonts["h"]).pack(anchor="w", padx=14, pady=(10, 6))
            inner = tk.Frame(fr, bg=p["panel2"]); inner.pack(fill="x", padx=14, pady=(0, 12))
            return inner

        def row(parent, key, widget_fn):
            tk.Label(parent, text=self.t(key), bg=p["panel2"], fg=p["muted"], font=self.fonts["small"]).pack(anchor="w", pady=(6, 3))
            w = widget_fn(parent); w.pack(anchor="w")

        s = section(left, "s_view")
        row(s, "theme", lambda m: Segmented(m, self, [("dark", self.t("dark")), ("light", self.t("light"))], self.cfg["theme"],
                                             lambda v: self.set_cfg("theme", v, True)))
        row(s, "fsize", lambda m: Segmented(m, self, [(k, self.t(k)) for k in FSCALE], self.cfg["font"],
                                             lambda v: self.set_cfg("font", v, True)))
        lc = tk.Label(s, text=self.t("lcdcol"), bg=p["panel2"], fg=p["muted"], font=self.fonts["small"]); lc.pack(anchor="w", pady=(6, 3))
        cr = tk.Frame(s, bg=p["panel2"]); cr.pack(anchor="w")
        for k, (dk, lt) in LCDCOL.items():
            col = dk if self.cfg["theme"] == "dark" else lt
            on = self.cfg["lcdcol"] == k
            b = tk.Label(cr, text="8.8", font=(self.fonts["lcd"][0], int(13 * self.fs), "bold"), fg=col, bg=p["lcd_bg"], padx=8, pady=2,
                         highlightthickness=2, highlightbackground=p["accent"] if on else p["grid"], cursor="hand2")
            b.pack(side="left", padx=(0, 6)); b.bind("<Button-1>", lambda e, k=k: self.set_cfg("lcdcol", k, True))
        s = section(left, "s_lang")
        Segmented(s, self, [("uk", "Українська"), ("en", "English")], self.cfg["lang"], lambda v: self.set_cfg("lang", v, True)).pack(anchor="w")
        s = section(left, "s_safe")
        Toggle(s, self, self.t("showsafe"), self.cfg["showsafe"], lambda v: self.set_cfg("showsafe", v)).pack(anchor="w")
        Toggle(s, self, self.t("probetip"), self.cfg["probetip"], lambda v: self.set_cfg("probetip", v)).pack(anchor="w", pady=(6, 0))

        s = section(right, "s_link")
        row(s, "period", lambda m: Segmented(m, self, [(v, str(v)) for v in (100, 200, 500, 1000)], self.cfg["period"],
                                              lambda v: self.set_cfg("period", v)))
        Toggle(s, self, self.t("dmmflt"), self.cfg["dmmflt"], lambda v: self.set_cfg("dmmflt", v), wrap=260).pack(anchor="w", pady=(6, 0))
        row(s, "points", lambda m: Segmented(m, self, [(v, str(v)) for v in (300, 600, 1200, 3000)], self.cfg["points"],
                                              lambda v: self.set_cfg("points", v)))
        tk.Frame(s, bg=p["panel2"], height=8).pack()
        Toggle(s, self, self.t("autoconn"), self.cfg["autoconnect"], lambda v: self.set_cfg("autoconnect", v)).pack(anchor="w")
        s = section(right, "s_rec")
        row(s, "csvsep", lambda m: Segmented(m, self, [(";", self.t("sep_semi")), (",", self.t("sep_comma")), ("\t", self.t("sep_tab"))],
                                              self.cfg["csvsep"], lambda v: self.set_cfg("csvsep", v)))
        s = section(right, "s_about")
        tk.Label(s, text="2D15P UA  " + VERSION, bg=p["panel2"], fg=p["fg"], font=self.fonts["bold"]).pack(anchor="w")
        for txt in (self.t("lic"), self.t("author")):
            tk.Label(s, text=txt, bg=p["panel2"], fg=p["fg"], font=self.fonts["base"]).pack(anchor="w")
        self.fw_lbl = tk.Label(s, text=self.t("fw") + ": " + (self.fw or "—"), bg=p["panel2"], fg=p["muted"], font=self.fonts["small"])
        self.fw_lbl.pack(anchor="w", pady=(4, 8))
        ttk.Button(s, text=self.t("open_repo") + "  ↗", command=lambda: webbrowser.open(REPO)).pack(anchor="w")

    def set_cfg(self, k, v, rebuild=False):
        try:
            if k in ("period", "points"): v = int(v)
        except Exception:
            return
        self.cfg[k] = v; save_cfg(self.cfg)
        if rebuild:
            try: self.j_note_text = self.j_note.get()
            except Exception: pass
            keep = {"d": self.dmm_chart.series.get("dmm", [None, []])[1], 1: self.sc_chart.series.get(1, [None, []])[1],
                    2: self.sc_chart.series.get(2, [None, []])[1]}
            self.cur_tab = 2; self.build()
            self.dmm_chart.series["dmm"][1] = keep["d"]; self.sc_chart.series[1][1] = keep[1]; self.sc_chart.series[2][1] = keep[2]

    # ---------- стан підключення ----------
    def set_conn_state(self, state, extra=""):
        self.state = state; p = self.pal
        col = {"online": p["ok"], "searching": p["warn"], "lost": p["bad"]}.get(state, p["muted"])
        self.dot.delete("all"); self.dot.create_oval(2, 2, 12, 12, fill=col, outline="")
        port = (" · " + self.dev.port) if self.dev else ""
        self.conn_lbl.config(text=self.t(state) + port + (("  " + extra) if extra else ""))
        self.conn_btn.config(text=self.t("disconnect") if self.dev else self.t("connect"))

    def scan(self):
        if serial is None: self.port_cb["values"] = []; return
        ports = [p.device + " — " + (p.description or "") for p in serial.tools.list_ports.comports()]
        self.port_cb["values"] = ports
        last = self.cfg.get("last_port", "")
        for i, s in enumerate(ports):
            if s.split(" — ")[0] == last: self.port_cb.current(i); return
        if ports and not self.port_cb.get(): self.port_cb.current(0)

    def open_port(self, name, quiet=False):
        try:
            d = Device(name)
            if d.ping(): return d
            d.close()
            if not quiet: messagebox.showerror(self.t("app"), self.t("noreply"))
        except Exception as e:
            if not quiet: messagebox.showerror(self.t("app"), self.t("openfail") + "\n" + str(e))
        return None

    def toggle(self):
        if self.dev: self.disconnect(); return
        name = self.port_cb.get().split(" — ")[0]
        if not name: messagebox.showerror(self.t("app"), self.t("noport")); return
        d = self.open_port(name)
        if d: self.start(d)

    def autosearch(self):
        # Пошук іде у фоновому потоці: відкриття деяких портів (наприклад, Bluetooth) може тривати секундами,
        # і тоді вікно програми «зависало» б.
        if self.dev or serial is None or getattr(self, "_searching", False): return
        self._searching = True
        self.set_conn_state("searching")
        names = [p.device for p in serial.tools.list_ports.comports()]
        last = self.cfg.get("last_port")
        if last in names: names.remove(last); names.insert(0, last)
        def work():
            found = None
            for n in names:
                if self.stop_search: break
                found = self.open_port_bg(n)
                if found: break
            self.q.put(("found", found))
        self.stop_search = False
        threading.Thread(target=work, daemon=True).start()

    def open_port_bg(self, name):
        try:
            d = Device(name)
            if d.ping(): return d
            d.close()
        except Exception:
            pass
        return None

    def connect_demo(self): self.start(DemoDevice(self))

    def start(self, d):
        self._st = None
        self.dev = d; self.fails = 0; self.has_set = None
        if not self.demo: self.cfg["last_port"] = d.port; save_cfg(self.cfg); self.scan()
        try: self.fw = d.idn()
        except Exception: self.fw = ""
        if hasattr(self, "fw_lbl"): self.fw_lbl.config(text=self.t("fw") + ": " + (self.fw or "—"))
        if hasattr(self, "fw_bar"): self.fw_bar.config(text=self.fw)
        self.set_conn_state("online"); self.stop_evt.clear()
        self.worker = threading.Thread(target=self.loop, daemon=True); self.worker.start()

    def disconnect(self, lost=False):
        self.dmm_func = None
        self.stop_evt.set()
        if self.worker and self.worker is not threading.current_thread(): self.worker.join(timeout=1.5)
        if self.dev: self.dev.close()
        self.dev = None; self.set_conn_state("lost" if lost else "offline"); self.instr_lbl.config(text="")

    # ---------- потік опитування ----------
    def loop(self):
        while not self.stop_evt.is_set():
            t0 = time.time()
            try:
                if t0 - getattr(self, "_st_t", 0) >= 1.0 or getattr(self, "_st", None) is None:
                    st = self.dev.status()
                    if st is None:
                        self._st = None; self.fails += 1
                        if self.fails >= 5: self.q.put(("lost", None)); return
                        time.sleep(0.3); continue
                    self._st = st; self._st_t = t0; self.q.put(("st", st))
                else:
                    st = self._st
                self.fails = 0
                if not self.paused:
                    if self.cur_tab == 0 and st["instr"] == 1:
                        self.q.put(("dmm", (time.time(), self.dev.dmm())))
                    elif self.cur_tab == 1 and st["instr"] == 2:
                        d = self.dev.settings() if self.has_set is not False else None
                        if d is not None:
                            self.has_set = True; self.q.put(("set", (time.time(), d)))
                        else:
                            if self.has_set is None: self.has_set = False
                            res = {}
                            for ch in (1, 2):
                                if st["ch"] & ch:
                                    for m in MEAS: res[(ch, m)] = self.dev.meas(ch, m)
                            self.q.put(("meas", (time.time(), res)))
            except Exception as e:
                self.fails += 1
                if self.fails >= 5: self.q.put(("lost", str(e))); return
            dt = self.cfg["period"] / 1000.0 - (time.time() - t0)
            if dt > 0: self.stop_evt.wait(dt)

    def pump(self):
        try:
            while True:
                k, d = self.q.get_nowait()
                if k == "st": self.show_status(d)
                elif k == "dmm": self.show_dmm(*d)
                elif k == "meas": self.show_meas(*d)
                elif k == "set": self.show_set(*d)
                elif k == "lost": self.disconnect(lost=True)
                elif k == "found":
                    self._searching = False
                    if d and not self.dev: self.start(d)
                    elif d: d.close()
                    elif not self.dev: self.set_conn_state("offline", self.t("notfound"))
        except queue.Empty:
            pass
        self.after(50, self.pump)

    def on_tab(self, e=None):
        try: self.cur_tab = self.nb.index(self.nb.select())
        except Exception: pass

    # ---------- показ ----------
    def show_status(self, st):
        name = self.t({1: "i1", 2: "i2", 3: "i3"}.get(st["instr"], "i?"))
        extra = ("  ·  " + ("Run" if st["run"] else "Stop")) if st["instr"] == 2 else ""
        self.instr_lbl.config(text=self.t("instr") + ": " + name + extra)
        self.dmm_msg.config(text="" if st["instr"] == 1 else self.t("need_dmm"))
        self.sc_msg.config(text="" if st["instr"] == 2 else self.t("need_scope"))

    def set_badge(self, k, on, color=None):
        p = self.pal; b = self.badge_w[k]
        b.config(bg=(color or p["accent"]) if on else p["lcd_bg"], fg="#ffffff" if on else p["lcd_bg"])

    def show_dmm(self, t, d):
        if not d: return
        p = self.pal; u = d["unit"]
        unit = UNITS[u] if u < len(UNITS) else "?"
        q = self.t(UNIT_Q[u]) if u < len(UNIT_Q) else self.t("q_other")
        fn, sub = d["func"], d.get("sub", 0)
        key = {2: "f_res", 3: "f_cont", 4: "f_diode", 5: "f_cap"}.get(fn)      # 0 = авто: підпис за одиницею
        if key is None and fn in (1, 6, 7) and sub in (1, 2):
            key = {(1, 1): "f_vdc", (1, 2): "f_vac", (6, 1): "f_madc", (6, 2): "f_maac", (7, 1): "f_adc", (7, 2): "f_aac"}[(fn, sub)]
        if key: q = self.t(key)
        ol = d["flag"] == 2
        if ol: txt = "OL"; num = None; self.dflt.h = []
        else:
            dg = d["digits"] if d["digits"] <= 6 else 4
            self._dmm_dg = dg
            self.dmm_chart.min_span = 20 * 10 ** (-dg)
            num = d["val"]
            if self.cfg.get("dmmflt", True): num = self.dflt.push((fn, sub, u), num, dg, u)
            txt = ("%." + str(dg) + "f") % num
        if self.dmm_unit != u or getattr(self, "_dmm_mode", None) != (fn, sub):
            self.dmm_chart.clear(); self.dmm_stats.reset(); self.dmm_unit = u; self._dmm_mode = (fn, sub)
        if d["func"] != self.dmm_func:
            self.dmm_func = d["func"]
            if self.cfg["probetip"]: self.show_tip()
        self.dmm_q.config(text=q); self.dmm_val.config(text=txt); self.dmm_unit_l.config(text=unit)
        self.set_badge("HOLD", d["hold"]); self.set_badge("REL", d["rel"], p["warn"]); self.set_badge("OL", ol, p["bad"])
        self.set_badge("AUTO", d["flag"] == 1); self.set_badge("ERR", d["flag"] >= 4, p["bad"])
        self.dmm_stats.add(num); self.last_dmm = (txt, unit); self.last_dmm_full = (txt, unit, num)
        self.j_auto_check(num, d["digits"] if d["digits"] <= 6 else 4)
        s = self.dmm_stats
        for k, v in (("min", s.lo), ("max", s.hi), ("avg", s.avg)):
            self.dmm_stat_l[k].config(text="—" if v is None else fmt_plain(v, getattr(self, "_dmm_dg", 4)))
        self.dmm_stat_l["n"].config(text=str(s.n))
        self.dmm_chart.add("dmm", t - self.t_start, num); self.dmm_chart.redraw()
        marks = " ".join(k for k, on in (("HOLD", d["hold"]), ("REL", d["rel"]), ("OL", ol)) if on)
        self.update_big(q, txt, unit, "  ".join(marks.split()))
        if len(txt) != getattr(self, "_lcd_len", 0): self._lcd_len = len(txt); self.fit_lcd()
        self.log([self.t("i1"), txt, unit, marks])

    def show_tip(self):
        self.dmm_tip.config(text="⚠  " + self.t("tip_plug"))
        if getattr(self, "_tip_job", None): self.after_cancel(self._tip_job)
        self._tip_job = self.after(8000, lambda: self.dmm_tip.winfo_exists() and self.dmm_tip.config(text=""))

    def show_set(self, t, d):
        if not d: return
        p = self.pal; sel = self.sc_sel(); row = []
        tb = TB[d["tb"]] if d["tb"] < len(TB) else "?"
        self.sc_info.config(text="%s: %s%s    ·    %s" % (self.t("timebase"), tb, self.t("perdiv"), "Run" if d["run"] else "Stop"))
        self.sc_hint.config(text="" if any(d["mask"]) else self.t("need_meas"))
        for ch in (1, 2):
            on = bool(d["chmask"] & ch)
            vd = VDIV[d["vdiv"][ch - 1]] if d["vdiv"][ch - 1] < len(VDIV) else "?"
            self.sc_head[ch].config(text=(vd + self.t("perdiv")) if on else self.t("ch_off"))
            self.sc_card[ch].config(highlightbackground=p["ch%d" % ch] if on else p["grid"])
            for i in range(13):
                m = d["m"][(ch, i)]
                if not on or m["st"] == "inv": txt = "—"
                elif i in (6, 7): txt = "%.0f" % m["val"]
                else: txt = ("%s%.4g %s" % (m["st"], m["val"], m["unit"])).strip()
                shown = bool(d["mask"][ch - 1] >> i & 1)
                self.sc_cells[(ch, i)].config(text=txt, fg=p["fg"] if shown or txt == "—" else p["muted"])
                row.append("" if txt == "—" else txt)
            m = d["m"][(ch, sel)]
            v = m["base"] if on else None
            if on: self.sc_q = "" if sel in (6, 7) else m["q"]
            self.sc_chart.add(ch, t - self.t_start, v); self.sc_stats[ch].add(v)
        self.sc_chart.redraw(); self.sc_stats_lbl()
        self.log([self.t("i2"), tb] + row)

    def sc_stats_lbl(self):
        parts = []
        for ch in (1, 2):
            s = self.sc_stats[ch]
            if s.n: parts.append("CH%d: %s %s  %s %s" % (ch, self.t("min").lower(), fmt_si(s.lo, self.sc_q), self.t("max").lower(),
                                                          fmt_si(s.hi, self.sc_q)))
        self.sc_stat_lbl.config(text="    ".join(parts))

    def show_meas(self, t, res):
        """Запасний шлях для прошивки без SET? (PC1): лише 5 напруг через заводську команду MEAS."""
        idx = {"VPP": 10, "VAVG": 9, "VRMS": 8, "VMAX": 11, "VMIN": 12}
        sel = self.sc_sel(); row = []
        self.sc_hint.config(text=self.t("old_fw")); self.sc_q = "V"
        for ch in (1, 2):
            for mm in MEAS:
                v = parse_meas(res.get((ch, mm)))
                self.sc_cells[(ch, idx[mm])].config(text=fmt_si(v)); row.append(res.get((ch, mm)) or "")
            mm = {v: k for k, v in idx.items()}.get(sel)
            v = parse_meas(res.get((ch, mm))) if mm else None
            self.sc_chart.add(ch, t - self.t_start, v); self.sc_stats[ch].add(v)
        self.sc_chart.redraw(); self.sc_stats_lbl()
        self.log([self.t("i2")] + row)

    # ---------- великий показ ----------
    def open_big(self):
        if getattr(self, "big", None) and self.big.winfo_exists(): self.big.lift(); return
        p = self.pal; b = self.big = tk.Toplevel(self); b.configure(bg=p["lcd_bg"]); b.title(self.t("big"))
        b.geometry("900x420")
        self.big_f = tkfont.Font(family=self.fonts["lcd"][0], size=-120, weight="bold")
        self.big_u = tkfont.Font(family=self.fonts["unit"][0], size=-50)
        self.big_s = tkfont.Font(family=self.fonts["bold"][0], size=-24, weight="bold")
        top = tk.Frame(b, bg=p["lcd_bg"]); top.pack(fill="x", padx=24, pady=(18, 0))
        self.big_q = tk.Label(top, text=self.dmm_q.cget("text"), bg=p["lcd_bg"], fg=p["muted"], font=self.big_s); self.big_q.pack(side="left")
        self.big_b = tk.Label(top, text="", bg=p["lcd_bg"], fg=p["warn"], font=self.big_s); self.big_b.pack(side="right")
        mid = tk.Frame(b, bg=p["lcd_bg"]); mid.pack(expand=True)
        self.big_v = tk.Label(mid, text=self.dmm_val.cget("text"), bg=p["lcd_bg"], fg=p["lcd_fg"], font=self.big_f); self.big_v.pack(side="left")
        self.big_un = tk.Label(mid, text=self.dmm_unit_l.cget("text"), bg=p["lcd_bg"], fg=p["lcd_fg"], font=self.big_u)
        self.big_un.pack(side="left", padx=(16, 0), pady=(40, 0))
        tk.Label(b, text=self.t("big_hint"), bg=p["lcd_bg"], fg=p["muted"], font=self.fonts["small"]).pack(side="bottom", pady=8)
        def fit(e=None):
            w, h = b.winfo_width(), b.winfo_height(); n = max(len(self.big_v.cget("text")), 7)
            px = max(40, int(min(h * 0.55, w * 0.8 / (n * 0.62))))
            self.big_f.configure(size=-px); self.big_u.configure(size=-int(px * 0.4)); self.big_s.configure(size=-max(16, int(px * 0.16)))
        b.bind("<Configure>", fit)
        for k in ("<Escape>", "<Double-Button-1>"): b.bind(k, lambda e: b.destroy())
        b.bind("<F11>", lambda e: b.attributes("-fullscreen", not b.attributes("-fullscreen")))

    def open_help(self):
        if getattr(self, "helpw", None) and self.helpw.winfo_exists(): self.helpw.lift(); return
        p = self.pal; w = self.helpw = tk.Toplevel(self); w.title(self.t("help")); w.geometry("760x640"); w.configure(bg=p["bg"])
        fr = tk.Frame(w, bg=p["panel"]); fr.pack(fill="both", expand=True, padx=10, pady=10)
        txt = tk.Text(fr, wrap="word", bg=p["panel"], fg=p["fg"], relief="flat", padx=18, pady=14, font=self.fonts["base"],
                      spacing1=2, spacing3=4, highlightthickness=0, cursor="arrow")
        sb = ttk.Scrollbar(fr, orient="vertical", command=txt.yview); txt.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y"); txt.pack(side="left", fill="both", expand=True)
        txt.tag_configure("h", font=self.fonts["title"], foreground=p["accent"], spacing1=14, spacing3=6)
        txt.tag_configure("warn", foreground=p["bad"])
        for title, body in HELP[self.cfg["lang"]]:
            txt.insert("end", title + "\n", ("h", "warn") if "afety" in title or "Безпека" in title else "h")
            txt.insert("end", body + "\n")
        txt.configure(state="disabled")
        w.bind("<Escape>", lambda e: w.destroy())

    def screenshot(self):
        try:
            from PIL import ImageGrab
        except ImportError:
            messagebox.showinfo(self.t("shot"), self.t("shot_need")); return
        self.update(); x, y = self.winfo_rootx(), self.winfo_rooty(); w, h = self.winfo_width(), self.winfo_height()
        try:
            img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        except Exception as e:
            messagebox.showerror(self.t("shot"), str(e)); return
        name = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")],
                                            initialfile="2d15p_%s.png" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
        if name:
            img.save(name); self.rec_lbl.config(text=self.t("shot_ok") + " " + os.path.basename(name)); self.after(3000, self.update_rec_lbl)

    def update_big(self, q, txt, unit, marks):
        if getattr(self, "big", None) and self.big.winfo_exists():
            self.big_q.config(text=q); self.big_v.config(text=txt); self.big_un.config(text=unit); self.big_b.config(text=marks)

    # ---------- дії ----------
    def toggle_pause(self):
        self.paused = not self.paused
        for b in (self.pause_btn, self.pause_btn2): b.config(text=self.t("resume") if self.paused else self.t("pause"))

    def copy_dmm(self):
        if not self.last_dmm: return
        self.clipboard_clear(); self.clipboard_append("%s %s" % self.last_dmm)
        self.rec_lbl.config(text=self.t("copied")); self.after(1500, self.update_rec_lbl)

    def reset_dmm_stats(self):
        self.dmm_stats.reset()
        for k in self.dmm_stat_l: self.dmm_stat_l[k].config(text="—")

    def toggle_log(self):
        if self.log_f:
            self.log_f.close(); self.log_f = None; self.log_w = None
            for b in (self.rec_btn1, self.rec_btn2): b.config(text=self.t("rec"))
            self.update_rec_lbl(); return
        name = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")],
                                            initialfile="2d15p_%s.csv" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
        if not name: return
        self.log_f = open(name, "w", newline="", encoding="utf-8-sig")
        self.log_w = csv.writer(self.log_f, delimiter=self.cfg["csvsep"]); self.log_rows = 0
        self.log_kind = None
        for b in (self.rec_btn1, self.rec_btn2): b.config(text=self.t("rec_stop"))
        self.log_name = os.path.basename(name); self.update_rec_lbl()

    def log(self, row):
        if not self.log_w: return
        kind = (row[0], len(row))
        if kind != getattr(self, "log_kind", None):
            self.log_kind = kind
            if row[0] == self.t("i1"): h = [self.t("value"), self.t("unit"), self.t("marks")]
            elif len(row) == 28: h = [self.t("timebase")] + ["CH%d %s" % (c, self.t(SM_KEYS[i])) for c in (1, 2) for i in range(13)]
            else: h = ["CH%d %s" % (c, self.t(m)) for c in (1, 2) for m in MEAS]
            self.log_w.writerow([self.t("time"), self.t("dev")] + h)
        self.log_w.writerow([datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]] + row)
        self.log_rows += 1
        if self.log_rows % 20 == 0: self.log_f.flush(); self.update_rec_lbl()

    def update_rec_lbl(self):
        self.rec_lbl.config(text=("● %s · %d %s" % (self.log_name, self.log_rows, self.t("rows"))) if self.log_f else "")

    SAFE = {"uk": [("USB і земля", "Коли прилад підключено до комп'ютера кабелем USB, земля щупів осцилографа з'єднана із землею комп'ютера. Не під'єднуйте землю щупа до точок, що не мають потенціалу землі (мережа 230 В, «гарячі» частини блоків живлення, плаваючі кола): це може пошкодити прилад, кабель і комп'ютер та бути небезпечним для вас. Для таких вимірів працюйте від акумулятора, без кабелю USB."),
                   ("Категорія вимірювань", "В інструкції виробника на весь прилад вказано CAT I 300 В, а на корпусі біля гнізд мультиметра — CAT III 1000 В / CAT IV 600 В. Входи осцилографа категорії не мають. Значення суперечать одне одному, тож дотримуйтесь нижчого — CAT I 300 В. Прилад не призначено для вимірів у мережі 230 В."),
                   ("Штекери щупів", "Перед виміром перевірте, чи до кінця вставлені штекери: недотиснутий штекер спотворює покази.")],
            "en": [("USB and ground", "While the device is connected to a computer by USB, the oscilloscope probe ground is connected to the computer ground. Do not connect the probe ground to points that are not at ground potential (230 V mains, live parts of power supplies, floating circuits): this can damage the device, the cable and the computer and can be dangerous to you. For such measurements run on battery, without the USB cable."),
                   ("Measurement category", "The manufacturer's manual states CAT I 300 V for the whole device, while the case next to the multimeter jacks is marked CAT III 1000 V / CAT IV 600 V. The oscilloscope inputs have no category. The values contradict each other, so follow the lower one — CAT I 300 V. The device is not intended for measurements on 230 V mains."),
                   ("Probe plugs", "Before measuring, check that the plugs are fully inserted: a loose plug distorts the readings.")]}

    def safety(self):
        p = self.pal; w = tk.Toplevel(self); w.title(self.t("safety_t")); w.configure(bg=p["panel"]); w.resizable(False, False)
        w.transient(self)
        tk.Frame(w, bg=p["bad"], height=5).pack(fill="x")
        body = tk.Frame(w, bg=p["panel"], padx=26, pady=18); body.pack(fill="both")
        hd = tk.Frame(body, bg=p["panel"]); hd.pack(fill="x", pady=(0, 10))
        tk.Label(hd, text="⚠", bg=p["panel"], fg=p["bad"], font=(self.fonts["title"][0], int(26 * self.fs), "bold")).pack(side="left")
        tk.Label(hd, text=self.t("safety_t"), bg=p["panel"], fg=p["fg"], font=self.fonts["title"]).pack(side="left", padx=(10, 0))
        wl = int(600 * self.fs)
        for i, (h, t) in enumerate(self.SAFE[self.cfg["lang"]], 1):
            tk.Label(body, text="%d.  %s" % (i, h), bg=p["panel"], fg=p["warn"], font=self.fonts["bold"], anchor="w").pack(fill="x", pady=(8, 2))
            tk.Label(body, text=t, bg=p["panel"], fg=p["fg"], font=self.fonts["base"], justify="left", anchor="w", wraplength=wl).pack(fill="x")
        tk.Label(body, text=self.t("safe_hint"), bg=p["panel"], fg=p["muted"], font=self.fonts["small"],
                 anchor="w").pack(fill="x", pady=(14, 0))
        b = ttk.Button(body, text=self.t("safe_ok"), style="Accent.TButton", command=w.destroy); b.pack(anchor="e", pady=(12, 0))
        b.focus_set(); w.bind("<Return>", lambda e: w.destroy()); w.bind("<Escape>", lambda e: w.destroy())
        w.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - w.winfo_width()) // 2; y = self.winfo_rooty() + (self.winfo_height() - w.winfo_height()) // 3
        w.geometry("+%d+%d" % (max(x, 0), max(y, 0)))
        try: w.grab_set()
        except tk.TclError: pass

    def on_close(self):
        self.disconnect()
        if self.log_f: self.log_f.close()
        self.destroy()


if __name__ == "__main__":
    if serial is None and "--demo" not in sys.argv:
        print("Потрібно встановити pyserial:  pip install pyserial"); sys.exit(1)
    App(demo="--demo" in sys.argv).mainloop()
