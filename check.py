"""Контрольный прогон. Запускать из папки проекта."""
import os
import sys
import subprocess
import tempfile
from pathlib import Path
from PIL import ImageGrab, Image
from data_draw import Draw, tk
from data_visual import Visual, MAPS
from data_scatter import Scatter, ds

out = Path(sys.argv[1]) if len(sys.argv)>1 else None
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
assert ds.df.shape == (2750,9) and not ds.df.isna().any().any()
assert ds.df.order_status.value_counts().tolist() == [2455,293,2]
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
    v.axes = [x,y]
    v.refresh()
    assert v.kind.startswith(kind)
    capture(name)
    print(v.kind)
for palette in MAPS:
    v.palette.set(palette)
    v.refresh()
capture("winter")
for child in root.winfo_children():
    child.destroy()
a = Draw(root)
a.choose(0,"product_category")
a.choose(1,"sales")
orig = a.image.tobytes()
a.pen.invoke()
assert a.active and a.width.get()==8 and a.color=="#122955"
root.update()
def event(key,x,y):
    a.canvas.event_generate(key,x=x,y=y)
    root.update()
event("<ButtonPress-1>",124,66)
event("<B1-Motion>",220,66)
a.undo(None)
assert a.image.tobytes()!=orig
event("<ButtonRelease-1>",220,66)
capture("draw")
with tempfile.TemporaryDirectory() as tmp:
    ds.ROOT=Path(tmp)
    file=a.save()
    assert Image.open(file).tobytes()==a.image.tobytes()
a.undo(None)
assert orig==a.image.tobytes()
capture("undo")
event("<ButtonPress-3>",15,15)
assert not a.active
a.mode(True)
a.choose(0,"sales")
assert not a.active
root.destroy()
print("Проверены палитры, рисование, отмена, PNG и выход из режима")

