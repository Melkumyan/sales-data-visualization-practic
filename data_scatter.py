"""Точечная диаграмма и общее окно приложения."""
import tkinter as tk
from datetime import datetime
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib import colormaps
from PIL import Image, ImageTk
import dataset as ds

BLUE, INK = "#185d79", "#122955"
W, H = 840, 440


class Scatter:
    fields = ds.NUM
    title = "Точечная диаграмма"

    def __init__(self, root):
        self.root = root
        root.title("Заказы   •   " + self.title)
        root.configure(bg=INK)
        self.axes = ds.NUM[:2]
        self.palette = tk.StringVar(value="YlOrRd")
        self.top = tk.Frame(root, bg=INK, pady=9)
        self.top.pack(fill="x")
        tk.Label(self.top, text="Заказы  /  " + self.title, bg=INK, fg="white",
                 font=("Segoe UI", 12, "bold")).pack(side="left", padx=12)
        tk.Button(self.top, text="Сохранить PNG", command=self.save,
                  bg="#a7ead8", relief="flat", padx=10).pack(side="right", padx=10)
        self.tools()
        body = tk.Frame(root, bg="white")
        body.pack()
        self.canvas = tk.Canvas(body, width=W, height=H, highlightthickness=0)
        self.canvas.grid(row=0, column=1)
        self.buttons = {}
        for axis in (0, 1):
            bar = tk.Frame(body, bg="#edf3f7")
            bar.grid(row=1-axis, column=1-axis, sticky="nsew")
            side = "top" if axis else "left"
            tk.Label(bar, text="Ось " + "XY"[axis], bg="#edf3f7", fg=INK).pack(side=side)
            for key in self.fields:
                b = tk.Button(bar, text=ds.LABEL[key], relief="flat", font=("Segoe UI", 9),
                              command=lambda a=axis, k=key: self.choose(a, k))
                b.pack(side=side, expand=True, fill="both", padx=1, pady=1)
                self.buttons[axis, key] = b
        self.status = tk.Label(root, bg=INK, fg="white", pady=5)
        self.status.pack()
        self.refresh()

    def tools(self):
        pass

    def choose(self, axis, key):
        self.axes[axis] = key
        self.refresh()

    def plot(self, ax, x, y, cmap):
        ax.scatter(ds.df[x], ds.df[y], marker="*", s=28, color=cmap(.72), alpha=.55)
        ax.set(xlabel=ds.LABEL[x], ylabel=ds.LABEL[y])
        return "Точечная диаграмма"

    def refresh(self):
        for (axis, key), btn in self.buttons.items():
            active = key == self.axes[axis]
            btn.config(bg=BLUE if active else "#edf3f7", fg="white" if active else INK)
        fig = Figure(figsize=(W/100, H/100), dpi=100, layout="constrained")
        renderer = FigureCanvasAgg(fig)
        ax = fig.subplots()
        ax.grid(alpha=.18)
        ax.set_axisbelow(True)
        self.kind = self.plot(ax, *self.axes, colormaps[self.palette.get()])
        if self.kind == "Точечная диаграмма":
            ax.ticklabel_format(style="plain", axis="both")
        elif self.kind in ("Коробочная диаграмма", "Гистограмма"):
            ax.ticklabel_format(style="plain", axis="x" if self.kind.startswith("Коробочная") else "both")
        ax.set_title(self.kind, loc="left", color=INK, fontweight="bold", pad=12)
        renderer.draw()
        self.image = Image.frombytes(
            "RGBA", (W, H), renderer.buffer_rgba().tobytes()).convert("RGB")
        self.display()
        self.status.config(text=f"Вариант 12     •     Записей: {len(ds.df)}     •     {self.kind}")

    def display(self):
        self.photo = ImageTk.PhotoImage(self.image)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.photo, anchor="nw")

    def save(self):
        path = ds.ROOT / datetime.now().strftime("graph%H_%M_%S.png")
        folder = ds.ROOT
        copy = 0
        while True:
            try:
                with path.open("xb") as stream:
                    self.image.save(stream, format="PNG")
                break
            except FileExistsError:
                copy += 1
                folder = ds.ROOT / f"Копия_{copy}"
                folder.mkdir(exist_ok=True)
                path = folder / path.name
        self.status.config(text="Сохранено: " + str(path.relative_to(ds.ROOT)))
        return path


def run(app):
    root = tk.Tk()
    app(root)
    root.mainloop()


if __name__ == "__main__":
    run(Scatter)
