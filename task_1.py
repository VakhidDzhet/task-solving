import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime

plt.rcParams['font.family'] = 'DejaVu Sans'

def gorokh_prepare(path: str) -> list[dict]:
    df = pd.read_csv(path)
    df = df.rename(columns={
        'Месяц': 'month',
        'Квартал': 'quarter',
        'Год': 'year',
        'РФ, средняя цена': 'price',
    })
    df['year'] = df['year'].astype(int)
    df['month'] = df['month'].astype(int)
    df['price_date'] = df[['year', 'month']].apply(lambda row: datetime(int(row['year']), int(row['month']), 1), axis=1)
    df = df[['month', 'quarter', 'year', 'price_date', 'price']].sort_values('price_date')
    return df.to_dict(orient='records')

gorokh_path = 'goroh.csv'
records = gorokh_prepare(gorokh_path)

df = pd.DataFrame(records)

fig, ax = plt.subplots(figsize=(12, 5), dpi=140)
ax.plot(df['price_date'], df['price'], linewidth=1.6, label='Цена (РФ, средняя)')

years = sorted(df['year'].unique())
for y in years:
    start = datetime(y, 7, 1)
    end   = datetime(y, 10, 1)
    ax.axvspan(start, end, alpha=0.10, color='gold', label='III квартал' if y == years[0] else None)

    mins = df.loc[df.groupby(['year', 'quarter'])['price'].idxmin()].copy()
    maxs = df.loc[df.groupby(['year', 'quarter'])['price'].idxmax()].copy()

    ax.scatter(mins['price_date'], mins['price'], c='blue', s=28, zorder=3, label='Мин. в квартале')
    ax.scatter(maxs['price_date'], maxs['price'], c='red', s=28, zorder=3, label='Макс. в квартале')

    for _, r in mins.iterrows():
        ax.annotate(f"{int(r['price'])}", (r['price_date'], r['price']),
                    xytext=(0, -10), textcoords='offset points',
                    ha='center', fontsize=8, color='blue')

    for _, r in maxs.iterrows():
        ax.annotate(f"{int(r['price'])}", (r['price_date'], r['price']),
                    xytext=(0, 10), textcoords='offset points',
                    ha='center', fontsize=8, color='red')

ax.set_title('Средняя цена на горох в РФ (2012–2023)')
ax.set_xlabel('Дата')
ax.set_ylabel('Цена')  # при желании укажи единицы измерения

ax.grid(True, alpha=0.25)
ax.legend(ncols=2, frameon=False)

# формат делений по времени: годовые подписи
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
fig.autofmt_xdate()

plt.tight_layout()
plt.show()