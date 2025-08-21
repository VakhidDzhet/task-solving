from pathlib import Path
import sys
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 140

TARGET_BRANDS = ["bmw", "ford", "chrysler", "volkswagen"]
ALIASES = {"vw": "volkswagen", "vokswagen": "volkswagen", "volks.": "volkswagen"}

def load_cars_df() -> pd.DataFrame:
    user_arg = None
    if len(sys.argv) > 1:
        user_arg = Path(sys.argv[1]).expanduser().resolve()

    candidates = []

    if user_arg:
        if user_arg.is_dir():
            candidates += [user_arg / "Cars_Multi.csv", user_arg / "mpg.csv"]
        else:
            candidates += [user_arg]

    candidates += [Path("Cars_Multi.csv"), Path("mpg.csv")]

    for p in candidates:
        if p.exists() and p.is_file():
            print(f"[info] Читаю CSV: {p}")
            return pd.read_csv(p)

    try:
        print("[info] Пытаюсь загрузить seaborn.load_dataset('mpg')")
        return sns.load_dataset("mpg")
    except Exception as e:
        raise FileNotFoundError(
            "Не найден CSV и не удалось скачать 'mpg'. "
            "Укажите путь к Cars_Multi.csv/mpg.csv или положите файл рядом со скриптом."
        ) from e

def prepare(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    name_col = "name" if "name" in df.columns else ("car_name" if "car_name" in df.columns else None)
    if not name_col:
        raise KeyError("Нет столбца 'name' или 'car_name' — неоткуда извлечь бренд.")

    df["brand"] = (
        df[name_col].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
        .str.split().str[0].str.lower().replace(ALIASES)
    )

    # Приведём ключевые колонки к числам (horsepower иногда содержит '?')
    must_have = ["horsepower", "acceleration", "cylinders", "mpg"]
    for col in must_have:
        if col not in df.columns:
            raise KeyError(f"В датасете нет столбца '{col}'.")
    df["horsepower"]   = pd.to_numeric(df["horsepower"].replace("?", pd.NA), errors="coerce")
    df["acceleration"] = pd.to_numeric(df["acceleration"], errors="coerce")
    df["cylinders"]    = pd.to_numeric(df["cylinders"], errors="coerce")
    df["mpg"]          = pd.to_numeric(df["mpg"], errors="coerce")

    sub = df[df["brand"].isin(TARGET_BRANDS)].dropna(subset=must_have).copy()
    if sub.empty:
        top = df["brand"].value_counts().head(15)
        raise ValueError(f"После фильтра датасет пуст. Проверь имена брендов. Топ в файле:\n{top}")

    sub["cylinders"] = sub["cylinders"].astype(int)

    return sub

def show_info(df: pd.DataFrame, sub: pd.DataFrame):
    print("=== Полная таблица (фрагмент) ===")
    print(df.info())
    print(df.head(3))

    print("\n=== Описание числовых колонок ===")
    num = df.select_dtypes(include="number")
    print(num.describe())

    print("\n=== Кол-во моделей по выбранным брендам ===")
    print(sub["brand"].value_counts())

def plot_boxplots_axes(sub: pd.DataFrame):
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    ax11, ax12, ax21, ax22 = axes.ravel()

    plots = [
        ("horsepower", "Лошадиные силы (horsepower)", ax11),
        ("acceleration", "Ускорение (acceleration)", ax12),
        ("cylinders", "Число цилиндров (cylinders)", ax21),
        ("mpg", "Мили на галлон (mpg)", ax22),
    ]

    for col, title, ax in plots:
        sns.boxplot(data=sub, x="brand", y=col, ax=ax)
        ax.set_title(title)
        ax.set_xlabel("Бренд")
        ax.set_ylabel(title.split(" (")[0])

    fig.suptitle("MPG — Boxplot по брендам (интерфейс Axes)", y=0.98, fontsize=12)
    fig.tight_layout()
    plt.show()

def plot_boxplots_pyplot(sub: pd.DataFrame):
    plt.figure(figsize=(12, 8))

    plt.subplot(2, 2, 1)
    sns.boxplot(data=sub, x="brand", y="horsepower")
    plt.title("Лошадиные силы (horsepower)")
    plt.xlabel("Бренд")
    plt.ylabel("Лошадиные силы")

    plt.subplot(2, 2, 2)
    sns.boxplot(data=sub, x="brand", y="acceleration")
    plt.title("Ускорение (acceleration)")
    plt.xlabel("Бренд")
    plt.ylabel("Ускорение")

    plt.subplot(2, 2, 3)
    sns.boxplot(data=sub, x="brand", y="cylinders")
    plt.title("Число цилиндров (cylinders)")
    plt.xlabel("Бренд")
    plt.ylabel("Цилиндры")

    plt.subplot(2, 2, 4)
    sns.boxplot(data=sub, x="brand", y="mpg")
    plt.title("Мили на галлон (mpg)")
    plt.xlabel("Бренд")
    plt.ylabel("MPG")

    plt.suptitle("MPG — Boxplot по брендам (интерфейс Pyplot)", y=0.98, fontsize=12)
    plt.tight_layout()
    plt.show()

def main():
    df = load_cars_df()
    sub = prepare(df)
    show_info(df, sub)

    plot_boxplots_axes(sub)

    plot_boxplots_pyplot(sub)

if __name__ == "__main__":
    main()