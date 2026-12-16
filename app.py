import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ----------------------------------------------------------------------------
# Page setup
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="GameScope | Video Game Reviews",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = "video_game_reviews_cleaned.csv"
QUALITY_ORDER = ["Poor", "Average", "Good", "Excellent"]
GRAPHICS_ORDER = ["Low", "Medium", "High", "Ultra"]
QUAL_MAP = {"Poor": 1, "Average": 2, "Good": 3, "Excellent": 4}
GFX_MAP = {"Low": 1, "Medium": 2, "High": 3, "Ultra": 4}

EXTRA_COLORS = ["#F59E0B", "#10B981", "#6366F1", "#F43F5E", "#84CC16", "#06B6D4", "#A855F7"]
PALETTES = {
    "Neon Purple": {"a": "#7C3AED", "b": "#EC4899", "c": "#22D3EE"},
    "Ocean": {"a": "#0EA5E9", "b": "#6366F1", "c": "#14B8A6"},
    "Sunset": {"a": "#F97316", "b": "#E11D48", "c": "#FACC15"},
    "Emerald": {"a": "#10B981", "b": "#0EA5E9", "c": "#A3E635"},
}


# ----------------------------------------------------------------------------
# Data loading
# ----------------------------------------------------------------------------
@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    parts = df["User Review Text"].str.extract(r"^(\w+) game, but (.*?)\.?$")
    df["Review Sentiment"] = parts[0]
    df["Review Remark"] = parts[1]
    df["Graphics Score"] = df["Graphics Quality"].map(GFX_MAP)
    df["Soundtrack Score"] = df["Soundtrack Quality"].map(QUAL_MAP)
    df["Story Score"] = df["Story Quality"].map(QUAL_MAP)
    df["Is Multiplayer"] = (df["Multiplayer"] == "Yes").astype(int)
    df["Is Online"] = (df["Game Mode"] == "Online").astype(int)
    return df


try:
    df = load_data(DATA_PATH)
except FileNotFoundError:
    st.error(
        f"`{DATA_PATH}` nahi mili. CSV ko `app.py` ke saath same folder me rakho "
        "ya file ke top par `DATA_PATH` change karo."
    )
    st.stop()

# ----------------------------------------------------------------------------
# Session-state defaults (also used by the "Reset filters" button)
# ----------------------------------------------------------------------------
ALL_PLATFORMS = sorted(df["Platform"].unique())
ALL_GENRES = sorted(df["Genre"].unique())
ALL_AGES = sorted(df["Age Group Targeted"].unique())
YEAR_MIN, YEAR_MAX = int(df["Release Year"].min()), int(df["Release Year"].max())
PRICE_MIN, PRICE_MAX = float(df["Price"].min()), float(df["Price"].max())

FILTER_DEFAULTS = {
    "f_platform": ALL_PLATFORMS,
    "f_genre": ALL_GENRES,
    "f_age": ALL_AGES,
    "f_year": (YEAR_MIN, YEAR_MAX),
    "f_price": (PRICE_MIN, PRICE_MAX),
    "f_multi": "All",
    "f_mode": "All",
    "f_device": "All",
}
for k, v in FILTER_DEFAULTS.items():
    st.session_state.setdefault(k, v)
st.session_state.setdefault("dark_mode", True)
st.session_state.setdefault("accent", "Neon Purple")


def reset_filters():
    for k, v in FILTER_DEFAULTS.items():
        st.session_state[k] = v


# ----------------------------------------------------------------------------
# Sidebar: appearance + filters
# ----------------------------------------------------------------------------
st.sidebar.markdown("## 🎮 GameScope")
st.sidebar.markdown("### 🎨 Appearance")
dark = st.sidebar.toggle("🌙 Dark mode", key="dark_mode")
accent_name = st.sidebar.selectbox("Accent theme", list(PALETTES), key="accent")

P = PALETTES[accent_name]
SEQ = [P["a"], P["b"], P["c"]] + EXTRA_COLORS
SCALE = [P["c"], P["a"], P["b"]]

st.sidebar.markdown("### 🔎 Filters")
st.sidebar.multiselect("Platform", ALL_PLATFORMS, key="f_platform")
st.sidebar.multiselect("Genre", ALL_GENRES, key="f_genre")
st.sidebar.multiselect("Age group", ALL_AGES, key="f_age")
st.sidebar.slider("Release year", YEAR_MIN, YEAR_MAX, key="f_year")
st.sidebar.slider("Price ($)", PRICE_MIN, PRICE_MAX, step=0.5, key="f_price")
st.sidebar.radio("Multiplayer", ["All", "Yes", "No"], horizontal=True, key="f_multi")
st.sidebar.radio("Game mode", ["All", "Online", "Offline"], horizontal=True, key="f_mode")
st.sidebar.radio("Special device", ["All", "Yes", "No"], horizontal=True, key="f_device")
st.sidebar.button("↺ Reset filters", on_click=reset_filters)

# ----------------------------------------------------------------------------
# Theme colours + custom CSS
# ----------------------------------------------------------------------------
if dark:
    T = {
        "bg": "linear-gradient(135deg, #0A0E1F 0%, #141A38 55%, #1B1340 100%)",
        "side": "#0F1430", "card": "rgba(255,255,255,0.06)", "border": "rgba(255,255,255,0.10)",
        "text": "#E8EAF6", "muted": "#9AA3C7", "input": "#1A2145", "shadow": "rgba(0,0,0,0.45)",
    }
else:
    T = {
        "bg": "linear-gradient(135deg, #F6F8FF 0%, #EEF1FF 55%, #FBF0FF 100%)",
        "side": "#FFFFFF", "card": "#FFFFFF", "border": "rgba(20,30,80,0.10)",
        "text": "#1F2540", "muted": "#5F6788", "input": "#F1F4FF", "shadow": "rgba(40,50,120,0.15)",
    }

CSS = """
<style>
.stApp { background: __BG__; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] { background: __SIDE__; border-right: 1px solid __BORDER__; }
.stApp, .stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
[data-testid="stMarkdownContainer"] *, [data-testid="stSidebar"] * { color: __TEXT__; }
.stApp [data-testid="stCaptionContainer"] * { color: __MUTED__; }
.block-container { padding-top: 1.6rem; max-width: 1400px; }

/* hero */
.hero { padding: 28px 32px; border-radius: 22px; margin-bottom: 18px;
  background: linear-gradient(120deg, __A__, __B__ 60%, __C__);
  box-shadow: 0 14px 40px -12px __A__; animation: fadeUp .7s ease both; }
.hero h1, .hero p, .hero span { color: #fff !important; margin: 0; }
.hero h1 { font-size: 2.3rem; font-weight: 800; letter-spacing: -0.5px; }
.hero p { opacity: .92; margin-top: 6px; font-size: 1.02rem; }
.chip { display:inline-block; padding: 4px 12px; margin: 12px 8px 0 0; border-radius: 999px;
  background: rgba(255,255,255,.22); backdrop-filter: blur(6px); font-size: .82rem; }

/* KPI cards */
.kpi { background: __CARD__; border: 1px solid __BORDER__; border-radius: 18px;
  padding: 16px 18px; box-shadow: 0 8px 24px -14px __SHADOW__;
  transition: transform .25s ease, box-shadow .25s ease; animation: fadeUp .6s ease both;
  border-top: 3px solid __A__; }
.kpi:hover { transform: translateY(-5px); box-shadow: 0 18px 34px -14px __A__; }
.kpi-icon { font-size: 1.5rem; }
.kpi .kpi-label { color: __MUTED__; font-size: .8rem; text-transform: uppercase;
  letter-spacing: .08em; margin-top: 4px; }
.kpi .kpi-value { font-size: 1.75rem; font-weight: 800; line-height: 1.2; }
.kpi .kpi-delta { font-size: .8rem; font-weight: 600; margin-top: 2px; }
.kpi .kpi-delta.up { color: #22C55E; } .kpi .kpi-delta.down { color: #F43F5E; }
.kpi .kpi-delta.flat { color: __MUTED__; }

/* tabs */
button[data-baseweb="tab"] { border-radius: 12px 12px 0 0; padding: 10px 16px; }
button[data-baseweb="tab"] p { font-weight: 600; }
button[data-baseweb="tab"][aria-selected="true"] { background: __CARD__; }
div[data-baseweb="tab-highlight"] { background: linear-gradient(90deg, __A__, __B__); height: 3px; }

/* inputs */
div[data-baseweb="select"] > div, div[data-baseweb="input"] > div,
.stTextInput input { background: __INPUT__ !important; border-color: __BORDER__ !important; }
div[data-baseweb="select"] *, .stTextInput input { color: __TEXT__ !important; }
div[data-baseweb="popover"] ul, div[data-baseweb="popover"] li {
  background: __INPUT__ !important; color: __TEXT__ !important; }
span[data-baseweb="tag"] { background: linear-gradient(120deg, __A__, __B__) !important; }
span[data-baseweb="tag"] * { color: #fff !important; }

/* buttons */
.stButton button, .stDownloadButton button { border-radius: 12px; border: none;
  background: linear-gradient(120deg, __A__, __B__); font-weight: 600; transition: all .2s ease; }
.stButton button *, .stDownloadButton button * { color: #fff !important; }
.stButton button:hover, .stDownloadButton button:hover { transform: translateY(-2px);
  box-shadow: 0 10px 22px -10px __A__; filter: brightness(1.08); }

/* chart panels */
[data-testid="stPlotlyChart"] { background: __CARD__; border: 1px solid __BORDER__;
  border-radius: 18px; padding: 8px; box-shadow: 0 8px 24px -16px __SHADOW__; }
.stAlert { border-radius: 14px; }
__DFFIX__

@keyframes fadeUp { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
</style>
"""
# The dataframe grid is drawn on a canvas; invert it in dark mode so it matches.
if dark:
    DF_FIX = ('[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; '
              "filter: invert(0.92) hue-rotate(180deg); }")
else:
    DF_FIX = ('[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; '
              "border: 1px solid " + T["border"] + "; }")
css = CSS.replace("__DFFIX__", DF_FIX)
for token, val in {
    "__BG__": T["bg"], "__SIDE__": T["side"], "__CARD__": T["card"], "__BORDER__": T["border"],
    "__TEXT__": T["text"], "__MUTED__": T["muted"], "__INPUT__": T["input"],
    "__SHADOW__": T["shadow"], "__A__": P["a"], "__B__": P["b"], "__C__": P["c"],
}.items():
    css = css.replace(token, val)
st.markdown(css, unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def style(fig, height=None):
    fig.update_layout(
        template="plotly_dark" if dark else "plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=T["text"], family="Inter, Segoe UI, sans-serif"),
        colorway=SEQ,
        margin=dict(l=14, r=14, t=56, b=14),
        title_font=dict(size=17),
        hoverlabel=dict(bgcolor=T["input"], font_color=T["text"], bordercolor=P["a"]),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    if height:
        fig.update_layout(height=height)
    return fig


def plot(fig, key, height=None, **kwargs):
    return st.plotly_chart(
        style(fig, height), key=key, config={"displaylogo": False}, **kwargs
    )


def show_df(data, **kwargs):
    try:
        st.dataframe(data, width="stretch", hide_index=True, **kwargs)
    except TypeError:  # older Streamlit versions
        st.dataframe(data, use_container_width=True, hide_index=True, **kwargs)


def kpi(icon, label, value, delta=None, fmt="{:+.2f}"):
    delta_html = ""
    if delta is not None:
        cls = "up" if delta > 0.005 else "down" if delta < -0.005 else "flat"
        arrow = "▲" if cls == "up" else "▼" if cls == "down" else "■"
        delta_html = f'<div class="kpi-delta {cls}">{arrow} {fmt.format(delta)} vs all data</div>'
    return (
        f'<div class="kpi"><div class="kpi-icon">{icon}</div>'
        f'<div class="kpi-label">{label}</div><div class="kpi-value">{value}</div>'
        f"{delta_html}</div>"
    )


# ----------------------------------------------------------------------------
# Apply filters
# ----------------------------------------------------------------------------
ss = st.session_state
mask = (
    df["Platform"].isin(ss.f_platform)
    & df["Genre"].isin(ss.f_genre)
    & df["Age Group Targeted"].isin(ss.f_age)
    & df["Release Year"].between(*ss.f_year)
    & df["Price"].between(*ss.f_price)
)
if ss.f_multi != "All":
    mask &= df["Multiplayer"] == ss.f_multi
if ss.f_mode != "All":
    mask &= df["Game Mode"] == ss.f_mode
if ss.f_device != "All":
    mask &= df["Requires Special Device"] == ss.f_device
fdf = df[mask]

active_filters = sum(
    tuple(ss[k]) != tuple(v) if isinstance(v, (list, tuple)) else ss[k] != v
    for k, v in FILTER_DEFAULTS.items()
)

# ----------------------------------------------------------------------------
# Hero
# ----------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="hero">
      <h1>🎮 GameScope</h1>
      <p>Interactive explorer for {len(df):,} video game reviews across
         {df['Game Title'].nunique()} games, {df['Platform'].nunique()} platforms
         and {df['Genre'].nunique()} genres.</p>
      <span class="chip">📊 {len(fdf):,} reviews in view</span>
      <span class="chip">🎚️ {active_filters} filter{'s' if active_filters != 1 else ''} active</span>
      <span class="chip">{'🌙 Dark' if dark else '☀️ Light'} · {accent_name}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

if fdf.empty:
    st.warning("In filters se koi review match nahi hua. Filters ko wide karo ya Reset dabao.")
    st.stop()

# ----------------------------------------------------------------------------
# KPI row
# ----------------------------------------------------------------------------
cols = st.columns(5)
cards = [
    kpi("📝", "Reviews", f"{len(fdf):,}"),
    kpi("⭐", "Avg rating", f"{fdf['User Rating'].mean():.1f}",
        fdf["User Rating"].mean() - df["User Rating"].mean()),
    kpi("💰", "Avg price", f"${fdf['Price'].mean():.2f}",
        fdf["Price"].mean() - df["Price"].mean(), "{:+.2f}$"),
    kpi("⏱️", "Avg length", f"{fdf['Game Length (Hours)'].mean():.1f} h",
        fdf["Game Length (Hours)"].mean() - df["Game Length (Hours)"].mean(), "{:+.1f} h"),
    kpi("🕹️", "Unique games", f"{fdf['Game Title'].nunique()}"),
]
for c, html in zip(cols, cards):
    c.markdown(html, unsafe_allow_html=True)

st.write("")

# ----------------------------------------------------------------------------
# Tabs
# ----------------------------------------------------------------------------
(tab_overview, tab_ratings, tab_quality, tab_games,
 tab_compare, tab_reviews, tab_data) = st.tabs(
    ["🏠 Overview", "📈 Ratings & Price", "🎬 Quality", "🏆 Games",
     "⚔️ Compare", "💬 Reviews", "🗂️ Data"]
)

# ---- Overview ---------------------------------------------------------------
with tab_overview:
    st.caption("💡 Tip: platform bar par click karo, neeche uski detail khul jayegi.")
    c1, c2 = st.columns(2)

    with c1:
        plat = fdf.groupby("Platform", as_index=False)["User Rating"].mean()
        plat = plat.sort_values("User Rating", ascending=False)
        fig = px.bar(plat, x="Platform", y="User Rating", color="Platform",
                     title="Average rating by platform (click a bar)", text_auto=".2f")
        fig.update_layout(showlegend=False)
        fig.update_traces(marker_line_width=0, textposition="outside")
        fig.update_yaxes(range=[plat["User Rating"].min() * 0.9, plat["User Rating"].max() * 1.04])
        event = plot(fig, "plat_chart", on_select="rerun", selection_mode="points")

    with c2:
        sun = (fdf.groupby(["Platform", "Genre"])
               .agg(reviews=("User Rating", "size"), avg_rating=("User Rating", "mean"))
               .reset_index())
        fig = px.sunburst(sun, path=["Platform", "Genre"], values="reviews",
                          color="avg_rating", color_continuous_scale=SCALE,
                          title="Platform → Genre (colour = avg rating)")
        plot(fig, "sunburst")

    # click-to-drill-down
    selected = None
    try:
        pts = event.selection.points
        if pts:
            selected = pts[0].get("x")
    except Exception:
        selected = None

    if selected and selected in fdf["Platform"].values:
        sub = fdf[fdf["Platform"] == selected]
        st.markdown(f"### 🔍 Drilldown: {selected}")
        d1, d2, d3, d4 = st.columns(4)
        d1.markdown(kpi("📝", "Reviews", f"{len(sub):,}"), unsafe_allow_html=True)
        d2.markdown(kpi("⭐", "Avg rating", f"{sub['User Rating'].mean():.1f}",
                        sub["User Rating"].mean() - fdf["User Rating"].mean()),
                    unsafe_allow_html=True)
        d3.markdown(kpi("💰", "Avg price", f"${sub['Price'].mean():.2f}"), unsafe_allow_html=True)
        best = sub.groupby("Game Title")["User Rating"].mean().idxmax()
        d4.markdown(kpi("🏅", "Best game", best), unsafe_allow_html=True)
        st.write("")
        g = sub.groupby("Genre", as_index=False)["User Rating"].mean().sort_values("User Rating")
        fig = px.bar(g, x="User Rating", y="Genre", orientation="h", color="User Rating",
                     color_continuous_scale=SCALE, title=f"{selected}: rating by genre")
        fig.update_xaxes(range=[g["User Rating"].min() * 0.9, g["User Rating"].max() * 1.03])
        plot(fig, "drill_genre")

    c3, c4 = st.columns(2)
    with c3:
        year = (fdf.groupby("Release Year", as_index=False)
                .agg(avg_rating=("User Rating", "mean"), reviews=("User Rating", "size")))
        fig = px.area(year, x="Release Year", y="avg_rating", markers=True,
                      title="Average rating by release year",
                      labels={"avg_rating": "Avg. rating"})
        fig.update_traces(line_color=P["a"])
        fig.update_yaxes(range=[year["avg_rating"].min() * 0.95, year["avg_rating"].max() * 1.03])
        plot(fig, "year_area")
    with c4:
        age = fdf["Age Group Targeted"].value_counts().reset_index()
        age.columns = ["Age Group", "Reviews"]
        fig = px.pie(age, names="Age Group", values="Reviews", hole=0.55,
                     title="Reviews by targeted age group")
        fig.update_traces(textinfo="percent+label", pull=[0.03] * len(age))
        plot(fig, "age_pie")

# ---- Ratings & Price --------------------------------------------------------
with tab_ratings:
    st.markdown("#### ▶️ Animated: genres over the years")
    gy = (fdf.groupby(["Release Year", "Genre"])
          .agg(avg_rating=("User Rating", "mean"), avg_price=("Price", "mean"),
               reviews=("User Rating", "size"))
          .reset_index().sort_values("Release Year"))
    fig = px.scatter(
        gy, x="avg_price", y="avg_rating", size="reviews", color="Genre",
        animation_frame="Release Year", animation_group="Genre", size_max=45,
        hover_name="Genre", title="Avg price vs avg rating per genre (press ▶ Play)",
        labels={"avg_price": "Avg. price ($)", "avg_rating": "Avg. rating"},
        range_x=[gy["avg_price"].min() - 1, gy["avg_price"].max() + 1],
        range_y=[gy["avg_rating"].min() - 0.5, gy["avg_rating"].max() + 0.5],
    )
    plot(fig, "anim_scatter", height=520)

    c1, c2 = st.columns(2)
    with c1:
        fig = px.histogram(fdf, x="User Rating", nbins=40, marginal="box",
                           title="Distribution of user ratings", color_discrete_sequence=[P["a"]])
        plot(fig, "hist_rating")
    with c2:
        fig = px.histogram(fdf, x="Price", nbins=40, marginal="violin",
                           title="Distribution of prices", color_discrete_sequence=[P["b"]])
        plot(fig, "hist_price")

    st.markdown("#### 🎛️ Explore two numeric columns")
    num_cols = ["User Rating", "Price", "Game Length (Hours)", "Release Year",
                "Min Number of Players"]
    cc1, cc2, cc3 = st.columns(3)
    xcol = cc1.selectbox("X axis", num_cols, index=1)
    ycol = cc2.selectbox("Y axis", num_cols, index=0)
    ccol = cc3.selectbox("Colour by", ["Platform", "Genre", "Age Group Targeted",
                                       "Multiplayer", "Game Mode"])
    sample = fdf.sample(min(4000, len(fdf)), random_state=42)
    fig = px.scatter(sample, x=xcol, y=ycol, color=ccol, opacity=0.55,
                     marginal_x="histogram", marginal_y="histogram",
                     title=f"{ycol} vs {xcol} (sample of up to 4,000)")
    plot(fig, "custom_scatter", height=560)

    st.markdown("#### 📦 Rating spread by group")
    group_by = st.selectbox("Group by", ["Platform", "Genre", "Age Group Targeted",
                                         "Multiplayer", "Game Mode", "Requires Special Device"])
    fig = px.violin(fdf, x=group_by, y="User Rating", color=group_by, box=True, points=False)
    fig.update_layout(showlegend=False)
    plot(fig, "violin")

    corr = fdf[["User Rating", "Price", "Release Year", "Game Length (Hours)",
                "Min Number of Players", "Graphics Score", "Soundtrack Score",
                "Story Score"]].corr()
    fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                    title="Correlation matrix")
    plot(fig, "corr", height=520)

# ---- Quality ----------------------------------------------------------------
with tab_quality:
    c1, c2, c3 = st.columns(3)
    for col, box, order in [("Graphics Quality", c1, GRAPHICS_ORDER),
                            ("Soundtrack Quality", c2, QUALITY_ORDER),
                            ("Story Quality", c3, QUALITY_ORDER)]:
        with box:
            q = fdf.groupby(col, as_index=False)["User Rating"].mean()
            fig = px.bar(q, x=col, y="User Rating", color=col, text_auto=".2f",
                         category_orders={col: order}, title=f"Rating by {col.lower()}")
            fig.update_layout(showlegend=False)
            fig.update_yaxes(range=[q["User Rating"].min() * 0.9, q["User Rating"].max() * 1.04])
            plot(fig, f"q_{col}")

    heat = (fdf.pivot_table(index="Story Quality", columns="Graphics Quality",
                            values="User Rating", aggfunc="mean")
            .reindex(index=QUALITY_ORDER, columns=GRAPHICS_ORDER))
    fig = px.imshow(heat, text_auto=".1f", color_continuous_scale=SCALE, aspect="auto",
                    title="Avg rating: story vs graphics quality")
    plot(fig, "heat")

    psample = fdf.sample(min(5000, len(fdf)), random_state=1)
    pairs = [("Graphics Quality", GRAPHICS_ORDER), ("Soundtrack Quality", QUALITY_ORDER),
             ("Story Quality", QUALITY_ORDER)]
    colorscale = [[i / (len(SCALE) - 1), c] for i, c in enumerate(SCALE)]
    fig = go.Figure(go.Parcats(
        dimensions=[dict(label=c, values=psample[c], categoryorder="array", categoryarray=o)
                    for c, o in pairs],
        line=dict(color=psample["User Rating"], colorscale=colorscale, showscale=True,
                  colorbar=dict(title="Rating")),
        labelfont=dict(color=T["text"]), tickfont=dict(color=T["text"]),
    ))
    fig.update_layout(title="How quality factors flow together (colour = rating)")
    plot(fig, "parcats", height=480)

# ---- Games ------------------------------------------------------------------
with tab_games:
    games = (fdf.groupby("Game Title")
             .agg(avg_rating=("User Rating", "mean"), reviews=("User Rating", "size"),
                  avg_price=("Price", "mean"), avg_length=("Game Length (Hours)", "mean"))
             .reset_index())

    fig = px.treemap(games, path=["Game Title"], values="reviews", color="avg_rating",
                     color_continuous_scale=SCALE,
                     title="All games: size = reviews, colour = avg rating")
    plot(fig, "treemap", height=460)

    top_n = st.slider("Kitne games dikhane hain?", 5, 20, 10)
    c1, c2 = st.columns(2)
    with c1:
        top = games.nlargest(top_n, "avg_rating").sort_values("avg_rating")
        fig = px.bar(top, x="avg_rating", y="Game Title", orientation="h", color="avg_rating",
                     color_continuous_scale=SCALE, title=f"🏆 Top {top_n} games",
                     labels={"avg_rating": "Avg. rating"})
        fig.update_xaxes(range=[top["avg_rating"].min() * 0.95, top["avg_rating"].max() * 1.01])
        plot(fig, "top_games")
    with c2:
        bot = games.nsmallest(top_n, "avg_rating").sort_values("avg_rating", ascending=False)
        fig = px.bar(bot, x="avg_rating", y="Game Title", orientation="h", color="avg_rating",
                     color_continuous_scale=SCALE[::-1], title=f"📉 Bottom {top_n} games",
                     labels={"avg_rating": "Avg. rating"})
        fig.update_xaxes(range=[bot["avg_rating"].min() * 0.95, bot["avg_rating"].max() * 1.01])
        plot(fig, "bottom_games")

    fig = px.scatter(games, x="avg_price", y="avg_rating", size="reviews", color="avg_length",
                     hover_name="Game Title", color_continuous_scale=SCALE, size_max=34,
                     title="Game bubbles: price vs rating (size = reviews, colour = length)",
                     labels={"avg_price": "Avg. price ($)", "avg_rating": "Avg. rating",
                             "avg_length": "Avg. hours"})
    plot(fig, "bubbles", height=480)

    c3, c4 = st.columns(2)
    with c3:
        dev = fdf.groupby("Developer", as_index=False)["User Rating"].mean()
        dev = dev.sort_values("User Rating", ascending=False)
        fig = px.bar(dev, x="Developer", y="User Rating", color="Developer",
                     title="Rating by developer", text_auto=".2f")
        fig.update_layout(showlegend=False)
        fig.update_yaxes(range=[dev["User Rating"].min() * 0.9, dev["User Rating"].max() * 1.04])
        plot(fig, "dev")
    with c4:
        pub = fdf.groupby("Publisher", as_index=False)["User Rating"].mean()
        pub = pub.sort_values("User Rating", ascending=False)
        fig = px.bar(pub, x="Publisher", y="User Rating", color="Publisher",
                     title="Rating by publisher", text_auto=".2f")
        fig.update_layout(showlegend=False)
        fig.update_yaxes(range=[pub["User Rating"].min() * 0.9, pub["User Rating"].max() * 1.04])
        plot(fig, "pub")

    st.markdown("#### 📋 Leaderboard")
    show_df(games.sort_values("avg_rating", ascending=False).rename(columns={
        "avg_rating": "Avg. rating", "reviews": "Reviews",
        "avg_price": "Avg. price", "avg_length": "Avg. length (h)"}))

# ---- Compare ----------------------------------------------------------------
with tab_compare:
    st.markdown("#### ⚔️ Games ko aamne-saamne compare karo")
    available = sorted(fdf["Game Title"].unique())
    defaults = (fdf.groupby("Game Title")["User Rating"].mean()
                .nlargest(3).index.tolist())
    chosen = st.multiselect("Games chuno (2 se 5)", available, default=defaults, max_selections=5)

    metrics = {
        "Rating": "User Rating", "Price": "Price", "Length": "Game Length (Hours)",
        "Multiplayer %": "Is Multiplayer", "Online %": "Is Online",
        "Graphics": "Graphics Score", "Soundtrack": "Soundtrack Score", "Story": "Story Score",
    }
    full = df.groupby("Game Title")[list(metrics.values())].mean()
    norm = (full - full.min()) / (full.max() - full.min())
    cur = fdf.groupby("Game Title")[list(metrics.values())].mean()

    if len(chosen) < 2:
        st.info("Comparison ke liye kam az kam 2 games select karo.")
    else:
        fig = go.Figure()
        labels = list(metrics)
        for i, g in enumerate(chosen):
            vals = [norm.loc[g, m] for m in metrics.values()]
            fig.add_trace(go.Scatterpolar(r=vals + vals[:1], theta=labels + labels[:1],
                                          fill="toself", name=g,
                                          line=dict(color=SEQ[i % len(SEQ)]), opacity=0.65))
        fig.update_layout(title="Radar (each metric scaled 0–1 across all games)",
                          polar=dict(bgcolor="rgba(0,0,0,0)",
                                     radialaxis=dict(range=[0, 1], showticklabels=False)))
        plot(fig, "radar", height=520)

        table = cur.loc[chosen].rename(columns={v: k for k, v in metrics.items()}).round(2)
        table["Multiplayer %"] = (table["Multiplayer %"] * 100).round(0)
        table["Online %"] = (table["Online %"] * 100).round(0)
        show_df(table.reset_index())

# ---- Reviews ----------------------------------------------------------------
with tab_reviews:
    c1, c2 = st.columns(2)
    with c1:
        sent = fdf.groupby("Review Sentiment", as_index=False)["User Rating"].mean()
        sent = sent.sort_values("User Rating", ascending=False)
        fig = px.bar(sent, x="Review Sentiment", y="User Rating", color="Review Sentiment",
                     text_auto=".2f", title="Avg rating by review opening word")
        fig.update_layout(showlegend=False)
        fig.update_yaxes(range=[sent["User Rating"].min() * 0.9, sent["User Rating"].max() * 1.04])
        plot(fig, "sent")
    with c2:
        mix = (fdf.groupby(["Review Sentiment", "Review Remark"]).size()
               .reset_index(name="Reviews"))
        fig = px.bar(mix, x="Review Sentiment", y="Reviews", color="Review Remark",
                     barmode="stack", title="Review remarks within each sentiment")
        plot(fig, "remark")

    st.markdown("#### 🔎 Browse reviews")
    f1, f2 = st.columns([2, 1])
    search = f1.text_input("Review text me search karo", placeholder="e.g. bugs, graphics, gameplay")
    min_rating = f2.slider("Minimum rating", float(df["User Rating"].min()),
                           float(df["User Rating"].max()), float(df["User Rating"].min()))
    view = fdf[["Game Title", "Platform", "Genre", "User Rating", "User Review Text"]]
    view = view[view["User Rating"] >= min_rating]
    if search:
        view = view[view["User Review Text"].str.contains(search, case=False, na=False)]
    st.caption(f"{len(view):,} reviews match · showing top 500 by rating")
    show_df(view.sort_values("User Rating", ascending=False).head(500))

# ---- Data -------------------------------------------------------------------
with tab_data:
    shown_cols = st.multiselect("Columns", list(fdf.columns), default=list(df.columns[:18]))
    show_df(fdf[shown_cols] if shown_cols else fdf)
    st.download_button("⬇️ Download filtered data (CSV)",
                       data=fdf.to_csv(index=False).encode("utf-8"),
                       file_name="filtered_video_game_reviews.csv", mime="text/csv")