"""Контрольный прогон. Запускать из папки проекта."""
import os
from datetime import datetime
from unittest.mock import patch
from itertools import product
from matplotlib.figure import Figure
from matplotlib import colormaps
from data_visual import categories
import sys
import subprocess
import tempfile
from pathlib import Path
from PIL import ImageGrab, Image
from data_draw import Draw, tk
from data_visual import Visual, MAPS
from data_scatter import Scatter, ds

if not __debug__:
    raise SystemExit("Запустите тест без -O")
out = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
os.chdir(ds.ROOT)
if out:
    out.mkdir(exist_ok=True)


def capture(name):
    root.update()
    if out:
        import ctypes
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        ImageGrab.grab(window=hwnd).save(out / (name+".png"))


assert not subprocess.check_output([sys.executable, "-c", "import dataset,datatest"])
result = subprocess.check_output([sys.executable,"dataset.py"], env=dict(os.environ, PYTHONIOENCODING="utf8"))
assert result.decode().splitlines() == Path("report.txt").read_text(encoding="utf8").splitlines()
assert subprocess.check_output([sys.executable, "datatest.py"],
                               env=dict(os.environ, PYTHONIOENCODING="utf8")) == result
assert ds.df.shape == (2750,9) and not ds.df.isna().any().any()
assert ds.df.order_status.value_counts().tolist() == [2455,293,2]
assert ds.df.index.is_unique and ds.df.duplicated().sum() == 0
assert ds.df[ds.CAT].nunique().tolist() == [3, 746, 3, 17]
assert ds.df.order_date.min().date().isoformat() == "2009-01-01"
assert ds.df.order_date.max().date().isoformat() == "2012-12-30"
assert (ds.df.sales*ds.df.discount-ds.df.discount_value).abs().max() <= .500001
assert ds.df.groupby("product_category").sales.median().to_dict() == {
    "Furniture": 2726000, "Office Supplies": 415470, "Technology": 2261612}
text = result.decode()
assert all(name in text for name in ds.df.customer.unique())
finished = ds.df.loc[ds.df.order_status == "Order Finished"]
summary = finished.groupby("product_category").sales.agg(["size", "median", "sum"])
assert summary.loc["Furniture"].tolist() == [507, 2678048, 2920419720]
assert summary.loc["Office Supplies"].tolist() == [1378, 407980, 2099392420]
assert summary.loc["Technology"].tolist() == [570, 2285935, 3278987554]
assert ds.df.sales.idxmax() == 3083 and ds.df.sales.max() == 178122100
assert (ds.df.sales > 10_000_000).sum() == 248
print("Данные, импорт и текстовый отчёт проверены")
root = tk.Tk()
root.geometry("+10+10")
if not out:
    root.geometry("+10000+10000")
report = tk.Text(root, width=82, height=33, font=("Consolas",10))
report.insert("1.0","\n".join(ds.report().splitlines()[:32]).expandtabs(17))
report.pack()
capture("report")
report.destroy()
s = Scatter(root)
assert s.axes == ds.NUM[:2]
assert len(s.buttons) == 8
for x, y in product(ds.NUM, repeat=2):
    ax = Figure().subplots()
    s.plot(ax, x, y, colormaps["YlOrRd"])
    coords = ax.collections[0].get_offsets()
    assert (coords == ds.df[[x, y]].to_numpy()).all()
print("Все 16 пар базового окна проверены по координатам")
capture("scatter")
s.buttons[1,ds.NUM[0]].invoke()
assert s.axes[0]==s.axes[1]
capture("same")
for child in root.winfo_children():
    child.destroy()
v = Visual(root)
assert len(set(MAPS))==29 and v.palette.get()=="YlOrRd"
for x,y,kind,name in [
    ("order_status","customer","Столбчатая","bar"),
    ("product_category","product_category","Круговая","pie"),
    ("order_quantity","order_quantity","Гистограмма","hist"),
    ("sales","product_category","Коробочная","box"),
    ("sales","discount_value","Точечная","pair")]:
    v.buttons[0, x].invoke()
    v.buttons[1, y].invoke()
    assert v.kind.startswith(kind)
    capture(name)
    print(v.kind)
for palette in MAPS:
    v.palette_box.set(palette)
    v.palette_box.event_generate("<<ComboboxSelected>>")
    root.update()
    assert v.palette.get() == palette
capture("winter")
assert len(v.buttons)==16
if os.environ.get("FULL_CHECK") == "1":
    for x,y in product(v.fields, repeat=2):
        fig = Figure()
        ax = fig.subplots()
        kind = v.plot(ax, x, y, colormaps["YlOrRd"])
        if x == y and x in ds.NUM:
            assert len(ax.patches)==10 and sum(b.get_height() for b in ax.patches)==len(ds.df)
        elif x == y:
            assert len(ax.patches)==ds.df[x].nunique()
            assert abs(sum(b.theta2-b.theta1 for b in ax.patches)-360)<.1
        elif x in ds.CAT:
            assert [b.get_height() for b in ax.patches]==categories(x).value_counts().tolist()
        elif y in ds.CAT:
            assert len(ax.patches)==ds.df[y].nunique()
        else:
            assert (ax.collections[0].get_offsets()==ds.df[[x,y]].to_numpy()).all()
        fig.clear()
    print("Все 64 пары расширенного окна проверены по объектам диаграмм")
for child in root.winfo_children():
    child.destroy()
a = Draw(root)
a.choose(0,"product_category")
a.choose(1,"sales")
orig = a.image.tobytes()
root.update()
assert a.canvas["cursor"] == ""
a.pen.invoke()
assert a.canvas["cursor"] == "pencil" and a.pen["relief"] == "sunken"
a.pen.invoke()
assert not a.active
a.pen.invoke()
assert a.active and a.width.get()==8 and a.color=="#122955"
root.update()
def event(key,x,y):
    a.canvas.event_generate(key,x=x,y=y)
    root.update()

# Для синтетических событий клавиатуры Tk нужен фокус на тестовом холсте.
a.canvas.focus_force()

root.update()
event("<ButtonPress-1>",124,92)
assert a.image.getpixel((120,88)) == (18,41,85)
assert a.image.getpixel((127,95)) == (18,41,85)
event("<B1-Motion>",220,92)
a.canvas.event_generate("<KeyPress>", keycode=90, state=4)
root.update()
assert a.image.tobytes()!=orig
event("<ButtonRelease-1>",220,92)
capture("draw")
with tempfile.TemporaryDirectory() as tmp:
    ds.ROOT=Path(tmp)
    with patch("data_scatter.datetime") as clock:
        clock.now.return_value = datetime(2026,12,23,9,5,2)
        file = a.save()
        second = a.save()
        assert file.name == "graph09_05_02.png" == second.name and file != second
        for path in (file,second):
            with Image.open(path) as png:
                assert png.tobytes()==a.image.tobytes()
a.canvas.event_generate("<KeyPress>", keycode=90, state=4)
root.update()
assert orig==a.image.tobytes()
capture("undo")
with patch("data_draw.askcolor",return_value=((225,35,60),"#e1233c")):
    a.swatch.invoke()
a.width.set(12)
event("<ButtonPress-1>",100,100)
event("<ButtonRelease-1>",100,100)
assert a.image.getpixel((105,105))==(225,35,60)
first = a.image.tobytes()
event("<ButtonPress-1>",300,100)
event("<ButtonRelease-1>",300,100)
for _ in range(2):
    a.canvas.event_generate("<KeyPress>", keycode=90, state=4)
    root.update()
    assert a.image.tobytes()==first
event("<ButtonPress-3>",15,15)
event("<ButtonPress-1>",130,130)
event("<ButtonRelease-1>",130,130)
assert a.image.tobytes()==first
assert not a.active
a.mode(True)
a.choose(0,"sales")
assert not a.active
root.destroy()
print("Проверены палитры, рисование, отмена, PNG и выход из режима")
