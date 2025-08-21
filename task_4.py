from pathlib import Path
import sys
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 140

TARGET_BRANDS = ["bmw", "ford", "chrysler", "volkswagen"]

def load_mpg() -> pd.DataFrame:

    local_cm = Path("Cars_Multi.csv")
    if local_cm.exists():
        df = pd.read_csv(local_cm)
        return df

    try:
        df = sns.load_dataset("mpg")
        return df
    except Exception as e:
        raise FileNotFoundError(
            "Не найден Cars_Multi.csv и не удалось загрузить seaborn 'mpg'. "
            "Положи Cars_Multi.csv рядом со скриптом или укажи путь аргументом: "
            "python task_4.py /path/to/Cars_Multi.csv"
        ) from e

def prepare(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    name_col = None
    if "name" in df.columns:
        name_col = "name"
    elif "car_name" in df.columns:
        name_col = "car_name"
    else:
        raise KeyError("В датасете нет ни 'name', ни 'car_name' — неоткуда взять бренд.")

    df["brand"] = (
        df[name_col].astype(str)
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.split()
        .str[0]
        .str.lower()
    )

    alias = {
        "vw": "volkswagen",
        "vokswagen": "volkswagen",
        "volks.": "volkswagen",
        "mercedes-benz": "mercedes",
    }
    df["brand"] = df["brand"].replace(alias)

    sub = df[df["brand"].isin(TARGET_BRANDS)].copy()

    if sub.empty:
        present = df["brand"].value_counts().head(20)
        raise ValueError(
            "После фильтра по брендам датасет пуст. "
            f"Проверь, есть ли нужные бренды. Топ брендов в файле:\n{present}"
        )

    for col in ["horsepower", "acceleration", "cylinders"]:
        if col not in sub.columns:
            raise KeyError(f"В датасете нет столбца '{col}'.")
    sub["horsepower"] = pd.to_numeric(sub["horsepower"].replace("?", pd.NA), errors="coerce")
    sub["acceleration"] = pd.to_numeric(sub["acceleration"], errors="coerce")
    sub["cylinders"] = pd.to_numeric(sub["cylinders"], errors="coerce")

    # 5) Чистим пропуски
    sub = sub.dropna(subset=["horsepower", "acceleration", "cylinders"]).copy()
    sub["cylinders"] = sub["cylinders"].astype(int)

    return sub

def pairplot_matrix(sub: pd.DataFrame) -> None:
    vars_ = ["horsepower", "acceleration", "cylinders"]
    g = sns.pairplot(
        sub,
        vars=vars_,
        hue="brand",
        diag_kind="hist",
        plot_kws={"alpha": 0.7, "s": 40, "edgecolor": "none"},
        height=2.2,
    )
    g.fig.suptitle(
        "Сравнение horsepower, acceleration, cylinders — BMW / Ford / Chrysler / Volkswagen",
        y=1.03,
        fontsize=12,
    )
    g.add_legend(title="Бренд")
    plt.show()

def summary_table(sub: pd.DataFrame) -> pd.DataFrame:
    return (
        sub.groupby("brand")[["horsepower", "acceleration", "cylinders"]]
        .agg(["count", "min", "median", "mean", "max"])
        .round(2)
    )

def main():
    if len(sys.argv) > 1:
        csv_path = Path(sys.argv[1])
        if csv_path.exists():
            df = pd.read_csv(csv_path)
        else:
            raise FileNotFoundError(f"Не найден файл: {csv_path}")
    else:
        df = load_mpg()

    print("Общая информация о датасете:")
    print(df.info())
    print(df.head(3))

    sub = prepare(df)

    print("\nСводка по выбранным брендам (count/min/median/mean/max):")
    print(summary_table(sub))

    pairplot_matrix(sub)

if __name__ == "__main__":
    main()