# 🎮 GameScope: Video Game Reviews Dashboard

An interactive [Streamlit](https://streamlit.io) dashboard for exploring ~47,800 video game reviews. It has light and dark modes, four accent themes, click-to-drilldown charts, animated visuals and a game comparison tool.

## Features

- **Light / Dark mode** toggle with four accent themes: Neon Purple, Ocean, Sunset and Emerald
- **Sidebar filters** for platform, genre, age group, release year, price, multiplayer, game mode and special device, plus a one-click reset
- **Live KPI cards** (reviews, average rating, price, game length, unique games) showing the difference from the full dataset
- **Click-to-drilldown:** click a platform bar on the Overview tab to see that platform's details
- **Animated chart** of genres (price vs rating) playing through release years
- **Rich visuals:** sunburst, treemap, bubble chart, violin plots, correlation heatmap and parallel-categories flow
- **Compare tab:** pick 2–5 games and compare them on a radar chart
- **Custom explorer:** choose your own X axis, Y axis and colour grouping
- **Review browser** with text search and a minimum-rating slider
- **Data tab** with column picker and CSV download of the filtered data

## Tabs

| Tab | What's inside |
| --- | --- |
| 🏠 Overview | Rating by platform (clickable), platform → genre sunburst, rating by release year, age-group split |
| 📈 Ratings & Price | Animated genre chart, rating and price distributions, custom scatter explorer, violin plots, correlation matrix |
| 🎬 Quality | Rating vs graphics / soundtrack / story quality, story × graphics heatmap, quality flow diagram |
| 🏆 Games | Treemap, top and bottom games, price-vs-rating bubbles, developer and publisher ratings, leaderboard |
| ⚔️ Compare | Radar chart and comparison table for selected games |
| 💬 Reviews | Sentiment and remark breakdown, searchable review table |
| 🗂️ Data | Filtered data table and CSV download |

## Project structure

```
video_game_dashboard/
├── app.py                          # The dashboard
├── video_game_reviews_cleaned.csv  # Dataset
├── requirements.txt                # Python dependencies
├── README.md
└── .streamlit/
    └── config.toml                 # Forces Streamlit's base theme to light (see below)
```

## Requirements

- Python 3.9 or newer
- `streamlit >= 1.35` (needed for click-to-select on charts)
- `pandas`
- `plotly`

## Getting started

1. **Open the project folder in VS Code** (File → Open Folder).

2. **Create and activate a virtual environment** (recommended):

   ```bash
   python -m venv .venv

   # Windows
   .venv\Scripts\activate

   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app** from the project folder:

   ```bash
   streamlit run app.py
   ```

   It opens at <http://localhost:8501>.

> **Important:** run the command from inside the project folder so that Streamlit finds both the CSV and the `.streamlit/config.toml` file.

## Dataset

`video_game_reviews_cleaned.csv` has 47,774 rows and 18 columns:

| Column | Type | Description |
| --- | --- | --- |
| Game Title | text | 40 different games |
| User Rating | number | Rating from about 10 to 50 |
| Age Group Targeted | text | Kids, Teens, Adults, All Ages |
| Price | number | Price in dollars (about 20 to 60) |
| Platform | text | PC, PlayStation, Xbox, Nintendo Switch, Mobile |
| Requires Special Device | Yes/No | Whether extra hardware is needed |
| Developer | text | 10 developers |
| Publisher | text | 9 publishers |
| Release Year | number | 2010 to 2023 |
| Genre | text | 10 genres |
| Multiplayer | Yes/No | Whether the game has multiplayer |
| Game Length (Hours) | number | 5 to 60 hours |
| Graphics Quality | text | Low, Medium, High, Ultra |
| Soundtrack Quality | text | Poor, Average, Good, Excellent |
| Story Quality | text | Poor, Average, Good, Excellent |
| User Review Text | text | Short review sentence |
| Game Mode | text | Online or Offline |
| Min Number of Players | number | 1 to 10 |

The app adds a few helper columns at load time: review sentiment and remark (split from the review text), numeric scores for graphics, soundtrack and story quality, and 0/1 flags for multiplayer and online mode. These are used for the radar chart and correlation matrix.

## Customising

- **Different CSV:** change `DATA_PATH` at the top of `app.py`. The column names must match the table above.
- **Colour themes:** edit the `PALETTES` dictionary in `app.py`. Each theme needs three hex colours (`a`, `b`, `c`).
- **Light/dark colours:** edit the `T` dictionaries in the "Theme colours + custom CSS" section.
- **Default mode:** the app starts in dark mode. To start in light mode, change `st.session_state.setdefault("dark_mode", True)` to `False`.

## How the light/dark mode works

Streamlit's built-in theme can't be switched from inside the app, so GameScope does it itself:

- `.streamlit/config.toml` fixes Streamlit's base theme to **light**, so your operating system's dark setting doesn't interfere.
- The app injects custom CSS (backgrounds, cards, inputs, tabs, buttons) based on the 🌙 toggle in the sidebar.
- Every Plotly chart gets a matching light or dark template and a transparent background.
- In dark mode, data tables are colour-inverted with CSS because their grid is drawn on a canvas.

Use the sidebar toggle rather than Streamlit's own Settings → Theme option.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `video_game_reviews_cleaned.csv nahi mili` / file not found | Run `streamlit run app.py` from the project folder, or fix `DATA_PATH` |
| Clicking a bar does nothing | Upgrade Streamlit: `pip install -U streamlit` (needs 1.35 or newer) |
| Theme looks wrong or a mix of light and dark | Make sure `.streamlit/config.toml` is next to `app.py`, then restart the app |
| `.streamlit` folder not visible | It is a hidden folder. In VS Code it shows in the Explorer; in Finder or File Explorer enable "show hidden files" |
| Charts feel slow | Narrow the filters. The scatter plots already sample at most 4,000–5,000 rows |

## Notes

- Ratings in this dataset only range from about 10 to 50, and averages across platforms and genres are very close together. Many bar charts zoom their axis so small differences are visible, so read the numbers on the bars, not just their height.
- The data looks evenly distributed across categories, so differences between groups are small.

## Tech stack

[Streamlit](https://streamlit.io) · [Plotly](https://plotly.com/python/) · [pandas](https://pandas.pydata.org)
