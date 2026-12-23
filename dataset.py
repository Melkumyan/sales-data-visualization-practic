"""Вариант 12. Загрузка без вывода при импорте."""
from io import StringIO
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "dataset.csv"
if not SOURCE.is_file():
    raise SystemExit("Положите dataset.csv из каталога 12м рядом с dataset.py.")
df = pd.read_csv(SOURCE, index_col=0, parse_dates=["order_date"])
df.index.name = "Индекс"
NUM = ["order_quantity", "sales", "discount", "discount_value"]
CAT = ["order_status", "customer", "product_category", "product_sub_category"]
LABEL = {
    "order_status": "Статус", "customer": "Покупатель", "order_date": "Дата",
    "order_quantity": "Количество", "sales": "Продажи", "discount": "Скидка",
    "discount_value": "Сумма скидки", "product_category": "Категория",
    "product_sub_category": "Подкатегория",
}


def report():
    buf = StringIO()
    print(df.shape, file=buf)
    df.info(buf=buf, show_counts=True)
    print("Пропуски", df.isna().sum().to_string(), sep="\n", file=buf)
    print("Поле\tСреднее\tМедиана\tСтандартное отклонение", file=buf)
    for key in NUM:
        s = df[key]
        print(f"{key}\t{s.mean():.2f}\t{s.median():.2f}\t{s.std():.2f}", file=buf)
    for key in CAT:
        print(key, df[key].value_counts().to_string(), sep="\n", file=buf)
    dates = df.order_date
    print("Диапазон дат", dates.min().date(), dates.max().date(), file=buf)
    return buf.getvalue()


def main():
    result = report()
    (ROOT / "report.txt").write_text(result, encoding="utf-8")
    print(result, end="")


if __name__ == "__main__":
    main()
