import psutil
import tkinter as tk
import threading
import keyboard
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume


# Az ablak megjelenítése


def show_window():
    root.deiconify()
    root.lift()
    root.attributes('-topmost', True)

# Az ablak elrejtése


def hide_window():
    root.withdraw()


root = tk.Tk()
root.title("Felugró ablak")
root.geometry("650x230+500+0")
root.overrideredirect(True)
if hasattr(root, 'attributes'):
    root.attributes('-alpha', 1.0)  # teljesen átlátszatlan
root.configure(bg="#292d32")  # halványabb háttér

# Bezáró X gomb


def close_overlay():
    root.destroy()


notif_apps = [
    {"name": "Messenger", "proc": "Messenger.exe", "color": "#0084FF"},
    {"name": "Chrome", "proc": "chrome.exe", "color": "#F4B400"},
    {"name": "WinDefend", "proc": "MsMpEng.exe", "color": "#FF3333"},
    {"name": "Discord", "proc": "Discord.exe", "color": "#7289DA"},
]
notif_frame = tk.LabelFrame(root, text="Értesítések", bg="#292d32", fg="#bbbbbb", font=(
    "Segoe UI", 10, "bold"), bd=0, labelanchor="n")
notif_frame.place(x=16, y=10, width=570, height=70)

notif_inner = tk.Frame(notif_frame, bg="#292d32")
notif_inner.pack(anchor="center", pady=(2, 0))
notif_indicators = []
for i, app in enumerate(notif_apps):
    canvas = tk.Canvas(notif_inner, width=22, height=22,
                       bg="#292d32", highlightthickness=0, bd=0)
    circle = canvas.create_oval(
        2, 2, 20, 20, fill="#444444", outline="#444444")
    canvas.grid(row=0, column=i, padx=18, pady=2)
    txt = tk.Label(
        notif_inner, text=app["name"], bg="#292d32", fg="#bbbbbb", font=("Segoe UI", 9))
    txt.grid(row=1, column=i)
    notif_indicators.append((canvas, circle))


def update_notif_indicators():
    running = [p.name() for p in psutil.process_iter(['name'])]
    for i, app in enumerate(notif_apps):
        canvas, circle = notif_indicators[i]
        color = app["color"] if app["proc"] in running else "#444444"
        canvas.itemconfig(circle, fill=color, outline=color)
    root.after(2000, update_notif_indicators)


update_notif_indicators()
root.configure(bg="#222222")

# Kis fények (indikátorok) bal oldalon
sidebox = tk.LabelFrame(root, text="Futó appok", bg="#292d32", fg="#bbbbbb", font=(
    "Segoe UI", 10, "bold"), bd=0, labelanchor="n")
sidebox.place(x=10, y=100, width=120, height=120)
apps = [
    {"name": "Spotify", "proc": "Spotify.exe", "color": "#1DB954"},
    {"name": "Discord", "proc": "Discord.exe", "color": "#7289DA"},
    {"name": "Chrome", "proc": "chrome.exe", "color": "#F4B400"},
]
indicators = []
for i, app in enumerate(apps):
    canvas = tk.Canvas(sidebox, width=22, height=22,
                       bg="#292d32", highlightthickness=0, bd=0)
    circle = canvas.create_oval(
        2, 2, 20, 20, fill="#444444", outline="#444444")
    canvas.grid(row=i, column=0, pady=6, padx=(8, 2))
    txt = tk.Label(sidebox, text=app["name"], bg="#292d32", fg="#bbbbbb", font=(
        "Segoe UI", 9), anchor="w")
    txt.grid(row=i, column=1, sticky="w", padx=(2, 0))
    indicators.append((canvas, circle))


def update_indicators():
    running = [p.name() for p in psutil.process_iter(['name'])]
    for i, app in enumerate(apps):
        canvas, circle = indicators[i]
        color = app["color"] if app["proc"] in running else "#444444"
        canvas.itemconfig(circle, fill=color, outline=color)
    root.after(2000, update_indicators)


update_indicators()
root.attributes('-topmost', True)


# Hangerőszabályzó csúszka


def set_volume(val):
    try:
        volume = float(val) / 100
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(
            IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume_interface = cast(interface, POINTER(IAudioEndpointVolume))
        volume_interface.SetMasterVolumeLevelScalar(volume, None)
    except Exception as e:
        pass


def get_volume():
    try:
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(
            IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume_interface = cast(interface, POINTER(IAudioEndpointVolume))
        return int(volume_interface.GetMasterVolumeLevelScalar() * 100)
    except Exception:
        return 50


# Hangerő blokk

volbox = tk.LabelFrame(root, bg="#292d32", fg="#bbbbbb", bd=0, labelanchor="n")
volbox.place(x=600, y=10, width=40, height=200)

# Hangerő gyorsgombok a csúszka tetején
quick_btn_frame = tk.Frame(volbox, bg="#292d32")
quick_btn_frame.pack(anchor="n", pady=(2, 2))
quick_btn_style = {"font": ("Segoe UI", 9), "width": 3, "bg": "#bbbbbb", "fg": "#292d32",
                   "activebackground": "#e0e0e0", "activeforeground": "#292d32", "bd": 0, "highlightthickness": 0, "relief": "flat", "borderwidth": 0}


def set_volume_button(val):
    vol_slider.set(val)
    set_volume(val)


for v in (100, 50, 10):
    tk.Button(quick_btn_frame, text=str(v), command=lambda val=v: set_volume_button(
        val), **quick_btn_style).pack(side=tk.TOP, pady=2)

vol_slider = tk.Scale(volbox, from_=100, to=0, orient=tk.VERTICAL, command=set_volume, length=140,
                      bg="#e0e0e0", fg="#222222", troughcolor="#bbbbbb", highlightbackground="#292d32", bd=0, sliderrelief="flat", highlightthickness=0)
vol_slider.set(get_volume())
vol_slider.pack(pady=(0, 2))


# Spotify vezérlőgombok (médialejátszó billentyűk)


def media_play_pause():
    keyboard.send('play/pause media')


def media_next():
    keyboard.send('next track')


def media_prev():
    keyboard.send('previous track')


# Lejátszás vezérlő blokk
playbox = tk.LabelFrame(root, text="Lejátszás vezérlés", bg="#292d32",
                        fg="#bbbbbb", font=("Segoe UI", 10, "bold"), bd=0, labelanchor="n")
playbox.place(x=150, y=160, width=370, height=60)
btn_frame = tk.Frame(playbox, bg="#292d32")
btn_frame.grid(row=0, column=0, sticky="nsew")
playbox.grid_rowconfigure(0, weight=1)
playbox.grid_columnconfigure(0, weight=1)
btn_style = {"font": ("Segoe UI Symbol", 16), "width": 4, "height": 1, "bg": "#bbbbbb", "fg": "#292d32",
             "activebackground": "#e0e0e0", "activeforeground": "#292d32", "bd": 0, "highlightthickness": 0, "relief": "flat", "padx": 0, "pady": 0, "borderwidth": 0}
btn_prev = tk.Button(btn_frame, text='⏮️', command=media_prev, **btn_style)
btn_play = tk.Button(btn_frame, text='⏯️',
                     command=media_play_pause, **btn_style)
btn_next = tk.Button(btn_frame, text='⏭️', command=media_next, **btn_style)
btn_prev.grid(row=0, column=0, padx=(8, 8), pady=2, sticky="nsew")
btn_play.grid(row=0, column=1, padx=8, pady=2, sticky="nsew")
btn_next.grid(row=0, column=2, padx=(8, 8), pady=2, sticky="nsew")
btn_frame.grid_columnconfigure((0, 1, 2), weight=1)

# Induláskor legyen elrejtve
hide_window()

# Globális hotkey figyelés külön szálon


def listen_hotkeys():
    keyboard.add_hotkey('down', show_window)
    keyboard.add_hotkey('up', hide_window)
    keyboard.wait()  # futás végtelen ciklusban


threading.Thread(target=listen_hotkeys, daemon=True).start()

root.mainloop()
