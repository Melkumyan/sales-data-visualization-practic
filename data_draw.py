"""Ручные пометки на изображении и одноуровневая отмена."""
import tkinter as tk
from tkinter.colorchooser import askcolor
from PIL import ImageDraw
from data_visual import Visual, run, INK


class Draw(Visual):
    title = "Пометки"

    def tools(self):
        super().tools()
        self.active = False
        self.color = "#122955"
        self.width = tk.IntVar(value=8)
        self.pen = tk.Button(self.top, text="Карандаш", command=lambda: self.mode(not self.active))
        self.pen.pack(side="left", padx=6)
        self.swatch = tk.Button(self.top, width=3, bg=self.color, command=self.pick,
                                highlightbackground="white", bd=3)
        self.swatch.pack(side="left")
        tk.Scale(self.top, from_=1, to=32, variable=self.width, orient="horizontal",
                 length=134, bg=INK, fg="white", highlightthickness=0).pack(side="left", padx=8)
        self.root.bind("<Button-3>", lambda event: self.mode(False))
        self.root.bind("<Control-KeyPress>", self.shortcut)
        self.root.bind("<ButtonRelease-1>", self.end)

    def __init__(self, root):
        super().__init__(root)
        self.canvas.bind("<Button-1>", self.start)
        self.canvas.bind("<B1-Motion>", self.move)

    def shortcut(self, event):
        # В Windows физическая Z имеет код 90 и при русской раскладке.
        if event.keysym.lower() in ("z", "cyrillic_ya") or (
            self.root.tk.call("tk", "windowingsystem") == "win32" and event.keycode == 90
        ):
            self.undo(event)

    def pick(self):
        chosen = askcolor(color=self.color, title="Цвет карандаша", parent=self.root)[1]
        if chosen:
            self.color = chosen
            self.swatch.config(bg=chosen)

    def refresh(self):
        self.mode(False)
        self.before = None
        super().refresh()

    def mode(self, enabled):
        self.active = enabled
        self.last = None
        self.pen.config(relief="sunken" if enabled else "raised")
        self.canvas.config(cursor="pencil" if enabled else "")

    def start(self, e):
        if self.active:
            self.canvas.focus_set()
            self.before = self.image.copy()
            self.last = (e.x, e.y)
            self.move(e)

    def move(self, e):
        if self.last is None:
            return
        brush = ImageDraw.Draw(self.image)
        size = self.width.get()
        brush.line([self.last, (e.x, e.y)], fill=self.color, width=size)
        x, y = e.x-size//2, e.y-size//2
        brush.rectangle((x, y, x+size-1, y+size-1), fill=self.color)
        self.last = (e.x, e.y)
        self.photo.paste(self.image)
        self.status.config(text="Пометка на графике    •    Ctrl+Z отменяет последний штрих")

    def end(self, event):
        self.last = None

    def undo(self, event):
        if self.last is None and self.before is not None:
            self.image, self.before = self.before, None
            self.display()
            self.status.config(text="Последний штрих отменён")


if __name__ == "__main__":
    run(Draw)
