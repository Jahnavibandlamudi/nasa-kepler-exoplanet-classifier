"""Interactive observatory for saved Kepler classifier results."""
from __future__ import annotations

import html
import json
import math
import random
from pathlib import Path

import pandas as pd
import streamlit as st

ARTIFACTS = Path(__file__).resolve().parent / "artifacts"
st.set_page_config(page_title="Kepler Observatory", page_icon="🪐", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');
html, body, .stApp {font-family:'DM Sans', sans-serif}
h1,h2,h3,h4 {font-family:'Space Grotesk', sans-serif !important; letter-spacing:-.035em}
.stApp {background:radial-gradient(ellipse at 80% 0%,#172641 0%,transparent 39%),
 radial-gradient(ellipse at 0% 80%,#101b32 0%,transparent 40%),#090f1d;color:#e9efff}
[data-testid="stSidebar"] {background:#0c1424;border-right:1px solid #23324b}
[data-testid="stHeader"] {background:transparent}
.block-container {max-width:1450px;padding-top:2rem;padding-bottom:3rem}
.brand {font:700 1.3rem 'Space Grotesk',sans-serif;letter-spacing:-.04em;color:#f2f5ff}
.brand-icon {color:#73e8d2;font-size:1.6rem;margin-right:.35rem}
.eyebrow {font-size:.68rem;font-weight:700;text-transform:uppercase;letter-spacing:.19em;color:#7de4d0}
.muted {color:#a1b1cc;font-size:.87rem;line-height:1.55}
.hero {position:relative;overflow:hidden;border:1px solid #304562;border-radius:24px;
 background:radial-gradient(ellipse at 80% 48%,#243759 0%,transparent 53%),linear-gradient(115deg,#14233b,#111b31 55%,#11192b);
 min-height:215px;padding:30px 34px;display:flex;align-items:center;margin:0 0 22px}
.hero-copy {position:relative;z-index:1;max-width:65%}
.hero h1 {font:700 clamp(2rem,4vw,3.6rem) 'Space Grotesk',sans-serif !important;
 line-height:1.02;margin:.55rem 0 .65rem;color:#f5f7ff;letter-spacing:-.065em}
.hero p {margin:0;color:#b4c4de;font-size:1rem;line-height:1.5}
.hero-art {position:absolute;right:0;top:0;width:39%;height:100%;opacity:.96}
.stat-grid {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:0 0 22px}
.stat {border:1px solid #293953;border-radius:17px;padding:17px 18px;background:linear-gradient(145deg,#152139,#101a2b);min-width:0}
.stat-label {font-size:.7rem;letter-spacing:.11em;text-transform:uppercase;color:#9aafcc;font-weight:700}
.stat-value {font:700 clamp(1.65rem,2.8vw,2.55rem) 'Space Grotesk',sans-serif;letter-spacing:-.06em;line-height:1.2;color:#f2f5ff}
.stat-note {font-size:.75rem;color:#a9bad2}
.stat-line {height:3px;border-radius:5px;margin-top:13px;background:#26354e;overflow:hidden}
.stat-line i {display:block;height:100%;border-radius:5px}
.pill {display:inline-block;border:1px solid #36675e;background:#14382f;color:#8ae7cc;border-radius:99px;padding:4px 10px;font-size:.72rem;font-weight:700}
.detail {border:1px solid #314563;border-radius:16px;padding:17px 20px;background:linear-gradient(120deg,#17263f,#111b2e);margin:8px 0}
.detail-name {font:700 1.6rem 'Space Grotesk',sans-serif;color:#f2f5ff}
.detail-score {font:700 2rem 'Space Grotesk',sans-serif;color:#7de4d0}
[data-testid="stVerticalBlockBorderWrapper"] {border-color:#293953 !important;border-radius:18px}
[data-testid="stDataFrame"] {border:1px solid #293953;border-radius:12px;overflow:hidden}
@media(max-width:800px) {
 .stat-grid {grid-template-columns:repeat(2,minmax(0,1fr))}
 .hero {padding:22px;min-height:180px}
 .hero-copy {max-width:75%}
 .hero-art {width:31%;opacity:.65}
}
</style>
""", unsafe_allow_html=True)


def hero_art() -> str:
    """Draw a decorative orbital illustration with a repeatable star field."""
    rng = random.Random(42)
    stars = "".join(
        f'<circle cx="{rng.randrange(380)}" cy="{rng.randrange(220)}" r="{rng.uniform(.5, 1.5):.1f}" fill="#c0d8ff" opacity="{rng.uniform(.25,.8):.2f}"/>'
        for _ in range(55)
    )
    return f"""<svg class="hero-art" viewBox="0 0 380 220" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <defs>
       <radialGradient id="planet" cx=".3" cy=".25"><stop stop-color="#bdfdf0"/><stop offset=".38" stop-color="#5bdac3"/><stop offset="1" stop-color="#247e91"/></radialGradient>
       <radialGradient id="halo"><stop stop-color="#56d9c0" stop-opacity=".30"/><stop offset="1" stop-color="#56d9c0" stop-opacity="0"/></radialGradient>
      </defs>
      {stars}<circle cx="205" cy="110" r="85" fill="url(#halo)"/>
      <g fill="none" stroke="#7897cf" stroke-width="1" opacity=".65" transform="rotate(-22 205 110)">
        <ellipse cx="205" cy="110" rx="78" ry="29"/><ellipse cx="205" cy="110" rx="110" ry="43"/>
        <ellipse cx="205" cy="110" rx="145" ry="59" stroke-dasharray="3 5"/>
      </g>
      <circle cx="205" cy="110" r="27" fill="url(#planet)"/>
      <circle cx="117" cy="124" r="5" fill="#a9b3ff"/><circle cx="293" cy="75" r="4" fill="#a5f4e3"/>
      <path d="M325 140h13m-6.5-6.5v13" stroke="#b6d7ff" stroke-width="1.4"/>
    </svg>"""


def hero(title: str, description: str, kicker: str) -> None:
    """Render a page introduction with the observatory illustration."""
    st.markdown(f'<div class="hero"><div class="hero-copy"><div class="eyebrow">{html.escape(kicker)}</div>'
                f'<h1>{html.escape(title)}</h1><p>{html.escape(description)}</p></div>{hero_art()}</div>',
                unsafe_allow_html=True)


def stats(items: list[tuple[str, str, str, float, str]]) -> None:
    """Render responsive metric cards with accent bars."""
    cards = []
    for label, value, note, amount, color in items:
        cards.append(f'<div class="stat"><div class="stat-label">{html.escape(label)}</div>'
                     f'<div class="stat-value">{html.escape(value)}</div><div class="stat-note">{html.escape(note)}</div>'
                     f'<div class="stat-line"><i style="width:{max(0,min(100,amount*100)):.1f}%;background:{color}"></i></div></div>')
    st.markdown('<div class="stat-grid">' + "".join(cards) + '</div>', unsafe_allow_html=True)


def chart(data: pd.DataFrame, spec: dict, height: int = 320) -> None:
    """Render a responsive Vega-Lite chart with a consistent dark palette."""
    base = {
        "height": height, "background": "transparent",
        "config": {
            "view": {"stroke": None},
            "axis": {"labelColor": "#a9bad2", "titleColor": "#b8c9e3", "gridColor": "#26364f",
                     "domainColor": "#405472", "tickColor": "#405472", "labelFontSize": 11},
            "legend": {"labelColor": "#b8c9e3", "titleColor": "#b8c9e3"},
        },
    }
    st.vega_lite_chart(data, {**base, **spec}, use_container_width=True)


def constellation(data: pd.DataFrame, selected_name: str | None = None) -> None:
    """Plot a conceptual score map with decorative angles."""
    if data.empty:
        st.info("No candidates match these filters.")
        return
    points = data.copy()
    angle = ((points["kepid"].astype(float) * 0.61803398875) % 1) * (2 * math.pi)
    radius = 0.16 + (1 - points["probability_confirmed"]) * 0.82
    points["x"] = radius * angle.map(math.cos)
    points["y"] = radius * angle.map(math.sin)
    points["score_band"] = pd.cut(points.probability_confirmed, [-0.01, .8, .95, 1.01], right=False,
                                  labels=["Below 80%", "80–<95%", "95%+"]).astype(str)
    rings = [{"ring": r, "step": t, "x": r * math.cos(t * math.pi / 90), "y": r * math.sin(t * math.pi / 90)}
             for r in (.16, .33, .53, .74, .98) for t in range(181)]
    xy = {"x": {"field": "x", "type": "quantitative", "axis": None, "scale": {"domain": [-1.1, 1.1]}},
          "y": {"field": "y", "type": "quantitative", "axis": None, "scale": {"domain": [-1.1, 1.1]}}}
    layers = [
            {"data": {"values": rings}, "mark": {"type": "line", "color": "#425574", "opacity": .6,
                                                "strokeDash": [3, 4]},
             "encoding": {**xy, "detail": {"field": "ring", "type": "nominal"},
                          "order": {"field": "step", "type": "quantitative"}}},
            {"mark": {"type": "circle", "opacity": .8, "size": 44},
             "encoding": {**xy, "color": {"field": "score_band", "type": "nominal", "title": "Score",
                 "scale": {"domain": ["Below 80%", "80–<95%", "95%+"],
                           "range": ["#6c91da", "#ac9dff", "#75e4ce"]}},
                 "tooltip": [{"field": "kepoi_name", "title": "KOI"}, {"field": "kepid", "title": "Kepler ID"},
                             {"field": "probability_confirmed", "title": "Model score", "format": ".1%"}]}}
        ]
    spec = {"layer": layers}
    if selected_name is not None:
        layers.append({"transform": [{"filter": {"field": "kepoi_name", "equal": selected_name}}],
                       "mark": {"type": "point", "shape": "circle", "filled": False,
                                "stroke": "#ffffff", "strokeWidth": 2.5, "size": 160},
                       "encoding": xy})
    chart(points, spec, height=360)
    action = " The selected candidate is outlined." if selected_name is not None else ""
    st.caption("Conceptual map · Higher scores sit closer to the center. Angles are decorative and do not represent sky positions. Hover for details." + action)


with st.sidebar:
    st.markdown('<div class="brand"><span class="brand-icon">◉</span> Kepler Observatory</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted">Exoplanet intelligence console</div>', unsafe_allow_html=True)
    st.divider()
    page = st.radio("Navigation", ["Overview", "Candidate atlas", "Model laboratory"], label_visibility="collapsed")
    st.divider()
    st.markdown('<div class="eyebrow">Data source</div><div class="muted">NASA Exoplanet Archive<br>Kepler KOI cumulative table</div>',
                unsafe_allow_html=True)
    date_file = ARTIFACTS.parent / "data/raw/koi_cumulative.date"
    if date_file.exists():
        st.caption("Snapshot UTC · " + date_file.read_text(encoding="utf-8")[:10])

required = ["metrics.json", "candidate_predictions.csv", "feature_importances.csv"]
if not all((ARTIFACTS / name).exists() for name in required):
    st.info("Run python main.py to generate the observatory data.")
    st.stop()

try:
    metrics = json.loads((ARTIFACTS / "metrics.json").read_text(encoding="utf-8"))
    predictions = pd.read_csv(ARTIFACTS / "candidate_predictions.csv")
    importances = pd.read_csv(ARTIFACTS / "feature_importances.csv")
    models = metrics["models"]
    rf = models["random_forest"]
    lr = models["logistic_regression"]
except (OSError, ValueError, KeyError) as exc:
    st.error(f"Could not read saved results. Run the pipeline again. {exc}")
    st.stop()

if page == "Overview":
    hero("Kepler Observatory", "Explore the signals, model performance and candidate rankings from the Kepler catalog.",
         "Mission dashboard · KOI")
    stats([
        ("Random forest F1", f'{rf["f1"]:.1%}', "Held-out stars", rf["f1"], "#75e4ce"),
        ("Precision", f'{rf["precision"]:.1%}', "Confirmed class", rf["precision"], "#8ea9ff"),
        ("Recall", f'{rf["recall"]:.1%}', "Confirmed class", rf["recall"], "#ac9dff"),
        ("Candidates", f"{len(predictions):,}", "Available for scoring", 1, "#f3bd77"),
    ])
    left, right = st.columns([1.25, 1], gap="large")
    with left:
        with st.container(border=True):
            st.subheader("Candidate constellation")
            constellation(predictions)
    with right:
        with st.container(border=True):
            st.subheader("Model comparison")
            metric = st.segmented_control("Metric", ["F1", "Precision", "Recall"], default="F1")
            key = (metric or "F1").lower()
            comparison = pd.DataFrame([{"model": label, "value": models[name][key]} for name, label in
                                      [("logistic_regression", "Logistic regression"), ("random_forest", "Random forest")]])
            chart(comparison, {"mark": {"type": "bar", "cornerRadiusEnd": 5, "height": 34},
                "encoding": {"y": {"field": "model", "type": "nominal", "title": None},
                             "x": {"field": "value", "type": "quantitative", "title": key.upper(),
                                   "scale": {"domain": [0, 1]}, "axis": {"format": ".0%"}},
                             "color": {"field": "model", "type": "nominal", "legend": None,
                                       "scale": {"range": ["#8ea9ff", "#75e4ce"]}},
                             "tooltip": [{"field": "model"}, {"field": "value", "format": ".1%"}]}}, 180)
            st.caption(f'{metrics["test_rows"]:,} held-out rows · {metrics["train_rows"]:,} training rows')
            st.markdown("**Leading candidates**")
            st.dataframe(predictions.head(5), hide_index=True, use_container_width=True,
                         column_config={"probability_confirmed": st.column_config.ProgressColumn("Score", min_value=0, max_value=1, format="%.3f")})
    st.caption("Scores are uncalibrated model estimates. Candidate status requires independent confirmation.")

elif page == "Candidate atlas":
    hero("Candidate atlas", "Filter the catalog and inspect individual KOIs ranked by the random forest.", "Catalog explorer")
    a, b, c = st.columns([2, 2, 1])
    with a:
        search = st.text_input("Search KOI or Kepler ID", placeholder="e.g. K01145 or 8313667")
    with b:
        minimum = st.slider("Minimum model score", 0.0, 1.0, 0.8, 0.01, format="%.2f")
    with c:
        order = st.selectbox("Sort by", ["Highest score", "Lowest score", "KOI name"])
    mask = (predictions.kepoi_name.astype(str).str.contains(search.strip(), case=False, regex=False) |
            predictions.kepid.astype(str).str.contains(search.strip(), case=False, regex=False))
    filtered = predictions[mask & (predictions.probability_confirmed >= minimum)].copy()
    filtered = filtered.sort_values("kepoi_name" if order == "KOI name" else "probability_confirmed",
                                    ascending=order != "Highest score", ignore_index=True)
    st.markdown(f'<div class="eyebrow">{len(filtered):,} matching candidates</div>', unsafe_allow_html=True)
    if filtered.empty:
        st.info("No matches. Try a lower minimum score or a different search.")
    else:
        with st.container(border=True):
            st.subheader("Inspect a candidate")
            names = filtered.kepoi_name.tolist()
            scores = dict(zip(filtered.kepoi_name, filtered.probability_confirmed))
            if st.session_state.get("atlas_choice") not in names:
                st.session_state["atlas_choice"] = names[0]
            choice = st.selectbox("Choose a KOI", names, key="atlas_choice",
                                  format_func=lambda name: f"{name} · {scores[name]:.1%}")
            row = filtered[filtered.kepoi_name == choice].iloc[0]
            st.markdown(f'<div class="detail"><span class="pill">Candidate</span>'
                        f'<div class="detail-name">{html.escape(str(row.kepoi_name))}</div>'
                        f'<div class="muted">Kepler ID {int(row.kepid)}</div>'
                        f'<div class="detail-score">{row.probability_confirmed:.1%}</div>'
                        '<div class="muted">Estimated confirmed-class score</div></div>', unsafe_allow_html=True)
        left, right = st.columns(2, gap="large")
        with left:
            with st.container(border=True):
                st.subheader("Filtered constellation")
                constellation(filtered, choice)
        with right:
            with st.container(border=True):
                st.subheader("Score distribution")
                chart(filtered, {"mark": {"type": "bar", "color": "#8ea9ff", "cornerRadiusEnd": 3},
                    "encoding": {"x": {"field": "probability_confirmed", "type": "quantitative",
                                       "bin": {"step": .05, "extent": [0, 1]}, "title": "Model score",
                                       "axis": {"format": ".0%"}},
                                 "y": {"aggregate": "count", "type": "quantitative", "title": "Candidates"},
                                 "tooltip": [{"aggregate": "count", "title": "Candidates"}]}})
        st.subheader("Ranked catalog")
        st.dataframe(filtered, hide_index=True, use_container_width=True,
                     column_config={"kepid": "Kepler ID", "kepoi_name": "KOI",
                        "probability_confirmed": st.column_config.ProgressColumn("Score", min_value=0, max_value=1, format="%.3f")})
        st.download_button("Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"),
                           file_name="filtered_candidates.csv", mime="text/csv")

else:
    hero("Model laboratory", "Examine held-out performance, learning curves and the features driving the forest.", "Experiment analysis")
    model_label = st.segmented_control("Inspect model", ["Random forest", "Logistic regression"], default="Random forest")
    name = "logistic_regression" if model_label == "Logistic regression" else "random_forest"
    m = models[name]
    stats([(label, f"{m[key]:.1%}", "Held-out stars", m[key], color) for label, key, color in
           [("Precision", "precision", "#75e4ce"), ("Recall", "recall", "#8ea9ff"), ("F1", "f1", "#ac9dff")]]
          + [("Test rows", f'{metrics["test_rows"]:,}', "Grouped by star", 1, "#f3bd77")])
    left, right = st.columns(2, gap="large")
    with left:
        with st.container(border=True):
            st.subheader("Confusion matrix")
            cm = pd.DataFrame([{"actual": actual, "predicted": predicted, "count": m["confusion_matrix"][i][j]}
                               for i, actual in enumerate(["False positive", "Confirmed"])
                               for j, predicted in enumerate(["False positive", "Confirmed"])])
            enc = {"x": {"field": "predicted", "type": "nominal", "title": "Predicted label"},
                   "y": {"field": "actual", "type": "nominal", "title": "True label"}}
            chart(cm, {"layer": [
                {"mark": {"type": "rect", "cornerRadius": 7}, "encoding": {**enc,
                    "color": {"field": "count", "type": "quantitative", "scale": {"range": ["#23344e", "#489f9e"]}},
                    "tooltip": [{"field": "actual"}, {"field": "predicted"}, {"field": "count"}]}},
                {"mark": {"type": "text", "fontSize": 20, "fontWeight": "bold", "color": "#f1f5ff"},
                 "encoding": {**enc, "text": {"field": "count"}}}]}, 250)
    with right:
        with st.container(border=True):
            st.subheader("Learning curve")
            curve = pd.DataFrame(metrics["learning_curve"])
            chart(curve, {"mark": {"type": "line", "point": {"filled": True, "size": 85},
                                  "color": "#75e4ce", "strokeWidth": 3},
                "encoding": {"x": {"field": "fraction", "type": "quantitative", "title": "Training stars",
                                   "axis": {"format": ".0%"}},
                             "y": {"field": "f1", "type": "quantitative", "title": "Held-out F1",
                                   "scale": {"domain": [0, 1]}, "axis": {"format": ".0%"}},
                             "tooltip": [{"field": "fraction", "format": ".0%"}, {"field": "stars"},
                                         {"field": "f1", "format": ".3f"}]}}, 250)
            st.caption("Random forest · Nested training-star subsets")
    with st.container(border=True):
        st.subheader("Random forest feature importance")
        chart(importances, {"mark": {"type": "bar", "cornerRadiusEnd": 4, "color": "#8ea9ff"},
            "encoding": {"y": {"field": "feature", "type": "nominal", "sort": "-x", "title": None},
                         "x": {"field": "importance", "type": "quantitative", "title": "Impurity importance",
                               "axis": {"format": ".0%"}},
                         "tooltip": [{"field": "feature"}, {"field": "importance", "format": ".1%"}]}}, 300)
        st.caption("Impurity-based importance can favor continuous or correlated features.")
