import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

plt.rcParams['font.family'] = 'DejaVu Sans'

def gorokh_prepare_df(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, encoding='utf-8-sig')
    df = df.rename(columns={
        'Месяц': 'month',
        'Квартал': 'quarter',
        'Год': 'year',
        'РФ, средняя цена': 'price',
    })
    df['year'] = pd.to_numeric(df['year'], errors='coerce').astype('Int64')
    df['month'] = pd.to_numeric(df['month'], errors='coerce').astype('Int64')
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    df = df.dropna(subset=['year', 'month', 'price']).copy()
    df['year'] = df['year'].astype(int)
    df['month'] = df['month'].astype(int)

    df['price_date'] = df.apply(lambda r: datetime(r['year'], r['month'], 1), axis=1)
    df = df[['year','month','quarter','price_date','price']].sort_values('price_date').reset_index(drop=True)
    return df

path = 'goroh.csv'
df = gorokh_prepare_df(path)

first_row = df.iloc[0]
last_row  = df.iloc[-1]

labels = [
    first_row['price_date'].strftime('%b %Y'),
    last_row['price_date'].strftime('%b %Y'),
]
values = [float(first_row['price']), float(last_row['price'])]
delta = values[1] - values[0]

fig, ax = plt.subplots(figsize=(8, 5), dpi=140)
bars = ax.bar(labels, values, label='РФ, средняя цена')

for rect, val in zip(bars, values):
    ax.annotate(f'{val:.0f}',
                xy=(rect.get_x() + rect.get_width()/2, rect.get_height()),
                xytext=(0, 4), textcoords='offset points',
                ha='center', va='bottom', fontsize=9)

ax.set_ylim(0, max(values) * 1.18)
ax.text(0.5, max(values) * 1.12, f'Δ = {delta:.0f}',
        ha='center', va='bottom', fontsize=10)

ax.set_title('Изменение средней цены на горох в РФ: первый vs последний месяц')
ax.set_xlabel('Месяц')
ax.set_ylabel('Цена')
ax.legend()
ax.grid(True, axis='y', alpha=0.25)

plt.tight_layout()
plt.show()