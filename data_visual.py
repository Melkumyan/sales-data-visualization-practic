"""Автоматический выбор диаграммы по смыслу полей."""
import tkinter as tk
from tkinter import ttk
import dataset as ds
from data_scatter import Scatter, run, INK

MAPS = ("viridis plasma inferno magma cividis Greys Purples Blues Greens Oranges "
        "Reds YlOrBr YlOrRd OrRd PuRd RdPu BuPu GnBu PuBu YlGnBu PuBuGn BuGn "
        "YlGn binary gist_yarg spring summer autumn winter").split()
RU = dict(zip(
    ("Order Finished|Order Returned|Order Cancelled|Office Supplies|Technology|Furniture|"
     "Paper|Binders & Binder Accessories|Computer Peripherals|Office Furnishings|"
     "Telephones & Communication|Appliances|Pens & Art Supplies|Chairs & Chairmats|"
     "Storage & Organization|Labels|Office Machines|Tables|Envelopes|Bookcases|"
     "Rubber Bands|Scissors, Rulers & Trimmers|Copiers & Fax").split("|"),
    ("Завершён|Возврат|Отменён|Канцтовары|Техника|Мебель|Бумага|Папки|Периферия|"
     "Обстановка|Связь|Приборы|Ручки и краски|Кресла|Хранение|Этикетки|Оргтехника|"
     "Столы|Конверты|Шкафы|Резинки|Ножницы|Копиры").split("|")))


def categories(key):
    s = ds.df[key]
    if key == "customer":
        codes = {name: f"Клиент {i}" for i, name in enumerate(sorted(s.unique()), 1)}
        return s.map(codes)
    return s.replace(RU)


class Visual(Scatter):
    title = "Анализ продаж"
    fields = [k for k in ds.df if k in ds.NUM + ds.CAT]

    def tools(self):
        tk.Label(self.top, text="Палитра", fg="white", bg=INK).pack(side="left")
        box = ttk.Combobox(self.top, values=MAPS, textvariable=self.palette,
                           width=11, state="readonly")
        self.palette_box = box
        box.pack(side="left", padx=6)
        box.bind("<<ComboboxSelected>>", lambda event: self.refresh())

    def plot(self, ax, x, y, cmap):
        if x in ds.NUM and y in ds.NUM:
            if x != y:
                return super().plot(ax, x, y, cmap)
            _, _, bars = ax.hist(ds.df[x], bins=10)
            for i, bar in enumerate(bars):
                bar.set_color(cmap(.22 + .075*i))
            ax.set(xlabel=ds.LABEL[x], ylabel="Число записей")
            return "Гистограмма"
        key = x if x in ds.CAT else y
        groups = categories(key)
        counts = groups.value_counts()
        n = len(counts)
        colors = [cmap(.25 + .68*i/max(n-1, 1)) for i in range(n)]
        if x == y:
            wedges, _ = ax.pie(counts, colors=colors)
            labels = [f"{k} - {v}" for k, v in counts.iloc[:17].items()]
            ax.legend(wedges[:17], labels, loc="center left", bbox_to_anchor=(1, .5),
                      fontsize=8, title="Первые 17 по частоте" if n>17 else ds.LABEL[x])
            return "Круговая диаграмма · " + ds.LABEL[x]
        # Подробное условие к рисунку 5 распространяется и на разные категории.
        if x in ds.CAT:
            bars = ax.bar(range(n), counts, color=colors)
            if n <= 17:
                ax.bar_label(bars, padding=2, fontsize=8)
                ax.set_ylim(0, counts.max() * 1.12)
            step = max(1, (n+16)//17)
            ax.set_xticks(range(0, n, step), counts.index[::step],
                          rotation=40 if n>5 else 0, ha="right" if n>5 else "center")
            ax.set(xlabel=ds.LABEL[x], ylabel="Число записей")
            return "Столбчатая диаграмма"
        grouped = ds.df[x].groupby(groups)
        boxes = ax.boxplot([grouped.get_group(k) for k in counts.index],
                           orientation="horizontal", patch_artist=True,
                           medianprops={"color": INK}, flierprops={"markersize": 2})
        for box, color in zip(boxes["boxes"], colors):
            box.set_facecolor(color)
        step = max(1, (n+16)//17)
        ax.set_yticks(range(1, n+1, step), counts.index[::step])
        ax.set(xlabel=ds.LABEL[x], ylabel=ds.LABEL[y])
        return "Коробочная диаграмма"


if __name__ == "__main__":
    run(Visual)
