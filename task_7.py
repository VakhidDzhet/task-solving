from pathlib import Path
import sys
import pandas as pd
import seaborn as sns
import plotly.express as px
from dash import Dash, html, dcc, Output, Input

APP_TITLE = "Penguins — Boxplot по видам с фильтрами (Dash)"

def load_penguins() -> pd.DataFrame:
    if len(sys.argv) > 1:
        p = Path(sys.argv[1]).expanduser().resolve()
        if p.exists() and p.is_file():
            print(f"[info] Читаю файл из аргумента: {p}")
            return pd.read_csv(p)

    cwd_csv = Path.cwd() / "penguins.csv"
    if cwd_csv.exists():
        print(f"[info] Читаю локальный файл из CWD: {cwd_csv}")
        return pd.read_csv(cwd_csv)

    here_csv = Path(__file__).with_name("penguins.csv")
    if here_csv.exists():
        print(f"[info] Читаю локальный файл рядом со скриптом: {here_csv}")
        return pd.read_csv(here_csv)

    try:
        return sns.load_dataset("penguins")
    except Exception as e:
        print("[info] seaborn.load_dataset('penguins') не сработал:", repr(e))
        raise FileNotFoundError(
            "Не найден penguins.csv и нет доступа к интернет-датасету.\n"
            "Передай путь к CSV параметром:  python task_7.py /путь/к/penguins.csv"
        )

df = load_penguins()
df = df.dropna(subset=["species", "sex", "body_mass_g"]).copy()
df["species"] = df["species"].astype(str)
df["sex"] = df["sex"].astype(str)

sex_options = sorted(df["sex"].unique().tolist())
mass_min, mass_max = int(df["body_mass_g"].min()), int(df["body_mass_g"].max())

app = Dash(__name__)
app.title = APP_TITLE

app.layout = html.Div(
    style={"maxWidth": "900px", "margin": "0 auto", "fontFamily": "system-ui, sans-serif"},
    children=[
        html.H3(APP_TITLE),
        html.P("Цвет и группы — species. Фильтры: пол (multi) и минимальная масса (slider)."),

        html.Div(
            style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "14px"},
            children=[
                html.Div([
                    html.Label("Пол (sex): можно выбрать несколько"),
                    dcc.Dropdown(
                        id="sex-dropdown",
                        options=[{"label": s, "value": s} for s in sex_options],
                        value=sex_options,   # оба пола по умолчанию
                        multi=True,
                        clearable=False,
                    ),
                ]),
                html.Div([
                    html.Label(f"Минимальная масса, г (от {mass_min} до {mass_max})"),
                    dcc.Slider(
                        id="mass-slider",
                        min=mass_min, max=mass_max, step=50,
                        value=mass_min,
                        tooltip={"placement": "bottom", "always_visible": True},
                    ),
                ]),
            ],
        ),

        dcc.Graph(id="graph", style={"height": "520px", "marginTop": "10px"}),
        html.Div(id="status", style={"color": "#666", "fontSize": "12px", "marginTop": "6px"}),
    ],
)

@app.callback(
    Output("graph", "figure"),
    Output("status", "children"),
    Input("sex-dropdown", "value"),
    Input("mass-slider", "value"),
)
def update_boxplot(selected_sexes, min_mass):
    if not selected_sexes:
        selected_sexes = sex_options
    if isinstance(selected_sexes, str):
        selected_sexes = [selected_sexes]

    mask = df["sex"].isin(selected_sexes) & (df["body_mass_g"] >= int(min_mass))
    dff = df.loc[mask]

    if dff.empty:
        return px.box(title="Нет данных для выбранных условий"), "Отобрано записей: 0"

    fig = px.box(
        dff,
        x="species",
        y="body_mass_g",
        color="species",
        points="outliers",
        labels={"species": "Вид", "body_mass_g": "Масса, г"},
        title=f"Масса ≥ {int(min_mass)} г • sex = {', '.join(selected_sexes)}",
    )
    fig.update_layout(legend_title_text="Species", boxmode="group")
    return fig, f"Отобрано записей: {len(dff)}"

if __name__ == "__main__":
    # если порт занят — меняем на 8051
    app.run(host="127.0.0.1", port=8050, debug=True)