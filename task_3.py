import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

def gorokh_prepare_df(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, encoding='utf-8-sig').rename(columns={
        'Месяц': 'month',
        'Квартал': 'quarter',
        'Год': 'year',
        'РФ, средняя цена': 'price',
        'Центральный ФО': 'центральный',
        'Северо-Западный ФО': 'северо-западный',
        'Южный ФО': 'южный',
        'Северо-Кавказский ФО': 'северо-кавказский',
        'Приволжский ФО': 'приволжский',
        'Уральский ФО': 'уральский',
        'Сибирский ФО': 'сибирский',
        'Дальневосточный ФО': 'дальневосточный',
    })

    df['year']  = pd.to_numeric(df['year'],  errors='coerce')
    df['month'] = pd.to_numeric(df['month'], errors='coerce')
    df = df.dropna(subset=['year', 'month']).copy()

    df['year']  = df['year'].astype(int)
    df['month'] = df['month'].astype(int)
    bad_months = ~df['month'].between(1, 12)
    if bad_months.any():
        raise ValueError(f"Найдены некорректные значения месяца: {df.loc[bad_months, 'month'].unique()}")

    df['price_date'] = pd.to_datetime(
        {'year': df['year'], 'month': df['month'], 'day': 1},
        errors='coerce'
    )
    df = df.dropna(subset=['price_date']).sort_values('price_date').reset_index(drop=True)

    num_cols = [c for c in df.columns if c not in ('year','month','quarter','price_date')]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors='coerce')

    return df

path = 'goroh.csv'
df = gorokh_prepare_df(path)

all_districts = [
    'центральный', 'северо-западный', 'южный', 'северо-кавказский',
    'приволжский', 'уральский', 'сибирский', 'дальневосточный'
]
district_cols = [c for c in all_districts if c in df.columns]

if not district_cols:
    raise ValueError("В файле не найдены столбцы округов. Проверьте названия колонок.")

diffs = df[district_cols].diff()

data_for_boxplot = [diffs[col].dropna().values for col in district_cols]
labels = [col.title() for col in district_cols]  # подписи снизу

fig, ax = plt.subplots(figsize=(12, 6), dpi=140)
bp = ax.boxplot(data_for_boxplot, labels=labels, showmeans=True)

ax.set_title('Изменение цены на горох месяц к месяцу по федеральным округам (boxplot)')
ax.set_xlabel('Федеральный округ')
ax.set_ylabel('Δ цена за месяц (абсолютное изменение)')
ax.grid(True, axis='y', alpha=0.3)

from matplotlib.lines import Line2D
proxy = [Line2D([0],[0])]
ax.legend(proxy, ['Распределение месячных изменений (Δ)'], frameon=False, loc='upper right')

plt.setp(ax.get_xticklabels(), rotation=15, ha='right')

plt.tight_layout()
plt.show()