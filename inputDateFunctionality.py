"""
N-Day Date Widget
-----------------
User types how many days ahead — result updates live.
Auto-fetches today's date. Drag to move. − to roll-up. × to close.

Run with:  python 14day_widget.py
Requires:  Python 3.x  (tkinter ships with Python on Windows/macOS/Linux)
           Linux only:  sudo apt install python3-tk
"""

import tkinter as tk
from datetime import datetime, timedelta
import platform

# ── Palette ───────────────────────────────────────────────────────────────────
INK    = "#1a1612"
PAPER  = "#f5f0e8"
CREAM  = "#ede7d5"
GOLD   = "#c9a84c"
RUST   = "#b85c38"
MUTED  = "#7a7060"
GREEN  = "#4caf50"
BORDER = "#c8bfaa"

MONTHS_FULL = ["January","February","March","April","May","June",
               "July","August","September","October","November","December"]
DAYS_FULL   = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]

W            = 260
H_FULL       = 215
H_MINI       = 26
BAR          = 24
DEFAULT_DAYS = 14


class DayWidget(tk.Tk):
    def __init__(self):
        super().__init__()

        self._minimised = False
        self._days_var  = tk.StringVar(value=str(DEFAULT_DAYS))
        self._days_var.trace_add("write", lambda *_: self.after_idle(self._refresh))

        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.resizable(False, False)
        self.config(bg=INK)

        if platform.system() == "Darwin":
            self.attributes("-transparent", True)

        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{W}x{H_FULL}+{(sw-W)//2}+{(sh-H_FULL)//2}")

        # ── canvas ────────────────────────────────────────────────────────────
        self.cv = tk.Canvas(self, width=W, height=H_FULL,
                            bg=PAPER, highlightthickness=1,
                            highlightbackground=BORDER)
        self.cv.place(x=0, y=0)

        self.cv.bind("<ButtonPress-1>", self._drag_start)
        self.cv.bind("<B1-Motion>",     self._drag_move)

        # ── input widgets (overlaid on canvas) ────────────────────────────────
        # "DAYS FROM TODAY" label
        self._lbl = tk.Label(self, text="DAYS FROM TODAY",
                             bg=CREAM, fg=MUTED,
                             font=("Courier", 6, "bold"))
        self._lbl.place(x=12, y=BAR + 8)

        # − stepper
        self._btn_minus = tk.Label(self, text="−", bg=CREAM, fg=MUTED,
                                   font=("Georgia", 14), cursor="hand2")
        self._btn_minus.place(x=12, y=BAR + 21)
        self._btn_minus.bind("<ButtonPress-1>", lambda e: self._step(-1))
        self._btn_minus.bind("<Enter>", lambda e: self._btn_minus.config(fg=RUST))
        self._btn_minus.bind("<Leave>", lambda e: self._btn_minus.config(fg=MUTED))

        # numeric entry
        self._entry = tk.Entry(self, textvariable=self._days_var,
                               font=("Georgia", 14, "bold"),
                               fg=INK, bg=CREAM,
                               insertbackground=INK,
                               relief="flat", bd=0,
                               width=4, justify="center",
                               highlightthickness=1,
                               highlightbackground=BORDER,
                               highlightcolor=GOLD)
        self._entry.place(x=32, y=BAR + 22)
        self._entry.bind("<Return>",        lambda e: self.focus())
        self._entry.bind("<ButtonPress-1>", lambda e: "break")   # no drag

        # + stepper
        self._btn_plus = tk.Label(self, text="+", bg=CREAM, fg=MUTED,
                                  font=("Georgia", 11), cursor="hand2")
        self._btn_plus.place(x=100, y=BAR + 26)
        self._btn_plus.bind("<ButtonPress-1>", lambda e: self._step(+1))
        self._btn_plus.bind("<Enter>", lambda e: self._btn_plus.config(fg=GOLD))
        self._btn_plus.bind("<Leave>", lambda e: self._btn_plus.config(fg=MUTED))

        self._draw_chrome()
        self._refresh()
        self._schedule_midnight_refresh()

    # ── Title bar + window buttons (drawn once) ───────────────────────────────
    def _draw_chrome(self):
        c = self.cv

        # title bar bg
        c.create_rectangle(0, 0, W, BAR, fill=INK, outline="", tags="chrome")
        c.create_text(10, BAR // 2, text="Date Calculator",
                      anchor="w", fill="#888",
                      font=("Courier", 6, "bold"), tags="chrome")

        # input strip bg
        c.create_rectangle(0, BAR, W, BAR + 52,
                           fill=CREAM, outline="", tags="chrome")
        c.create_line(0, BAR + 52, W, BAR + 52,
                      fill=BORDER, width=1, tags="chrome")

        # CLOSE ×
        c.create_oval(W-18, 4, W-6,  16, fill="#3a3330", outline="", tags=("chrome","cl_bg"))
        c.create_text(W-12, BAR//2,  text="×", anchor="center", fill="#aaa",
                      font=("Arial", 10, "bold"),              tags=("chrome","cl_lbl"))
        c.create_rectangle(W-20, 2, W-4, BAR-2,
                           fill="", outline="",                tags=("chrome","cl_hit"))
        for t in ("cl_bg","cl_lbl","cl_hit"):
            c.tag_bind(t, "<Enter>",         lambda e: (c.itemconfig("cl_bg",  fill=RUST),
                                                        c.itemconfig("cl_lbl", fill=PAPER)))
            c.tag_bind(t, "<Leave>",         lambda e: (c.itemconfig("cl_bg",  fill="#3a3330"),
                                                        c.itemconfig("cl_lbl", fill="#aaa")))
            c.tag_bind(t, "<ButtonPress-1>", lambda e: self.destroy())

        # MINIMISE −
        c.create_oval(W-36, 4, W-24, 16, fill="#3a3330", outline="", tags=("chrome","mn_bg"))
        c.create_text(W-30, BAR//2,  text="−", anchor="center", fill="#aaa",
                      font=("Arial", 11, "bold"),              tags=("chrome","mn_lbl"))
        c.create_rectangle(W-38, 2, W-22, BAR-2,
                           fill="", outline="",                tags=("chrome","mn_hit"))
        for t in ("mn_bg","mn_lbl","mn_hit"):
            c.tag_bind(t, "<Enter>",         lambda e: (c.itemconfig("mn_bg",  fill=GOLD),
                                                        c.itemconfig("mn_lbl", fill=INK)))
            c.tag_bind(t, "<Leave>",         lambda e: (c.itemconfig("mn_bg",  fill="#3a3330"),
                                                        c.itemconfig("mn_lbl", fill="#aaa")))
            c.tag_bind(t, "<ButtonPress-1>", lambda e: self._toggle_minimise())

    # ── Redraw dynamic result area ─────────────────────────────────────────────
    def _refresh(self):
        c = self.cv
        c.delete("content")

        try:
            days = max(1, min(int(self._days_var.get()), 9999))
        except ValueError:
            days = DEFAULT_DAYS

        today  = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        result = today + timedelta(days=days)
        wd_idx = result.weekday()          # 0 = Monday

        y = BAR + 62

        # "N DAYS LATER" label
        lbl_txt = f"{days} {'DAY' if days == 1 else 'DAYS'} LATER"
        c.create_text(12, y, text=lbl_txt,
                      anchor="w", fill=RUST,
                      font=("Courier", 6, "bold"), tags="content")

        # big date
        c.create_text(12, y + 20,
                      text=f"{result.day} {MONTHS_FULL[result.month-1]} {result.year}",
                      anchor="w", fill=INK,
                      font=("Georgia", 17, "bold"), tags="content")

        # weekday name
        c.create_text(12, y + 36, text=DAYS_FULL[wd_idx],
                      anchor="w", fill=MUTED,
                      font=("Arial", 8), tags="content")

        # separator
        sep_y = y + 50
        c.create_line(12, sep_y, W - 12, sep_y,
                      fill="#d8d0be", width=1, tags="content")

        # journey label
        lbl_y = sep_y + 8
        c.create_text(12, lbl_y,
                      text=f"{days}-DAY JOURNEY",
                      anchor="w", fill=MUTED,
                      font=("Courier", 6, "bold"), tags="content")

        # ── bar strip ─────────────────────────────────────────────────────────
        strip_top = lbl_y + 10
        sx        = 12
        avail     = W - 24
        n_cells   = min(days + 1, 32)   # cap at 31 bars
        gap       = 2
        cell_w    = (avail - (n_cells - 1) * gap) / n_cells
        BAR_MAX   = 16

        for i in range(n_cells):
            # map bar index → actual day offset
            if n_cells == days + 1:
                offset = i
            else:
                offset = round(i * days / (n_cells - 1))

            d          = today + timedelta(days=offset)
            is_weekend = d.weekday() >= 5
            cx         = sx + i * (cell_w + gap)

            if i == 0:
                col, bh = INK, 14
            elif i == n_cells - 1:
                col, bh = GOLD, 16
            else:
                col, bh = ("#d8cdb4" if is_weekend else "#e8e0cc"), 10

            c.create_rectangle(cx, strip_top + (BAR_MAX - bh),
                               cx + cell_w, strip_top + BAR_MAX,
                               fill=col, outline="", tags="content")

        # labels under first, middle, last bar
        for idx, offset in [(0, 0), (n_cells // 2, days // 2), (n_cells - 1, days)]:
            d   = today + timedelta(days=offset)
            cx  = sx + idx * (cell_w + gap)
            col = INK if idx in (0, n_cells - 1) else MUTED
            c.create_text(cx + cell_w / 2, strip_top + BAR_MAX + 7,
                           text=str(d.day), anchor="center",
                           fill=col, font=("Courier", 6), tags="content")

        # live dot
        c.create_oval(W - 16, H_FULL - 12, W - 10, H_FULL - 6,
                      fill=GREEN, outline="", tags="content")

        # hide content if minimised
        if self._minimised:
            c.itemconfigure("content", state="hidden")

    # ── +/− stepper ──────────────────────────────────────────────────────────
    def _step(self, delta):
        try:
            val = int(self._days_var.get())
        except ValueError:
            val = DEFAULT_DAYS
        self._days_var.set(str(max(1, val + delta)))

    # ── Roll-up / restore ─────────────────────────────────────────────────────
    def _toggle_minimise(self):
        c = self.cv
        if not self._minimised:
            self._minimised = True
            c.itemconfigure("content", state="hidden")
            # hide input widgets
            for w in (self._lbl, self._entry, self._btn_minus, self._btn_plus):
                w.place_forget()
            self.geometry(f"{W}x{H_MINI}+{self.winfo_x()}+{self.winfo_y()}")
            c.itemconfig("mn_lbl", text="+")
        else:
            self._minimised = False
            self.geometry(f"{W}x{H_FULL}+{self.winfo_x()}+{self.winfo_y()}")
            c.itemconfigure("content", state="normal")
            self._lbl.place(x=12, y=BAR + 8)
            self._btn_minus.place(x=12, y=BAR + 21)
            self._entry.place(x=32, y=BAR + 22)
            self._btn_plus.place(x=100, y=BAR + 26)
            c.itemconfig("mn_lbl", text="−")

    # ── Drag ─────────────────────────────────────────────────────────────────
    def _drag_start(self, event):
        self._drag_x = event.x_root - self.winfo_x()
        self._drag_y = event.y_root - self.winfo_y()

    def _drag_move(self, event):
        self.geometry(f"+{event.x_root-self._drag_x}+{event.y_root-self._drag_y}")

    # ── Midnight auto-refresh ─────────────────────────────────────────────────
    def _schedule_midnight_refresh(self):
        now      = datetime.now()
        midnight = (now + timedelta(days=1)).replace(hour=0, minute=0,
                                                     second=5, microsecond=0)
        self.after(int((midnight - now).total_seconds() * 1000),
                   self._midnight_refresh)

    def _midnight_refresh(self):
        self._refresh()
        self._schedule_midnight_refresh()


if __name__ == "__main__":
    DayWidget().mainloop()