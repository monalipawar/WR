"""
OrbitRecords — Cosmic-themed World Records Explorer
Standalone Streamlit app. Part of the App Universe.

Data: curated static dataset of notable current/notable world records
across categories (human body, sports, nature, tech, space, structures).
No external API required — dataset lives in this file and can be edited
directly in RECORDS below. Favorites persist locally via JSON.
"""

import streamlit as st
import json
import os
from datetime import datetime

# ----------------------------- CONFIG ---------------------------------

st.set_page_config(
    page_title="OrbitRecords",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded",
)

FAVORITES_FILE = "orbit_records_favorites.json"

THEMES = {
    "Nebula Purple": {"primary": "#a78bfa", "secondary": "#f472b6", "accent": "#818cf8"},
    "Aurora Green":  {"primary": "#34d399", "secondary": "#a3e635", "accent": "#22d3ee"},
    "Solar Flare":   {"primary": "#fb923c", "secondary": "#f87171", "accent": "#fbbf24"},
    "Deep Space":    {"primary": "#60a5fa", "secondary": "#818cf8", "accent": "#38bdf8"},
    "Rose Comet":    {"primary": "#fb7185", "secondary": "#f472b6", "accent": "#e879f9"},
}

# ----------------------------- DATA -------------------------------------
# Each record: category, title, holder, value, location/context, year, notes

RECORDS = [
    # Human Body
    {"category": "Human Body", "title": "Tallest Man Ever Recorded", "holder": "Robert Wadlow (USA)",
     "value": "8 ft 11.1 in (272 cm)", "context": "Measured 1940", "year": 1940,
     "notes": "Still the tallest verified human in history."},
    {"category": "Human Body", "title": "Shortest Man (Living, Verified)", "holder": "Afshin Esmaeil Ghaderzadeh (Iran)",
     "value": "25.4 in (64.5 cm)", "context": "Guinness World Records", "year": 2021,
     "notes": "Category updates periodically as new claims are verified."},
    {"category": "Human Body", "title": "Longest Fingernails (Ever, Female)", "holder": "Lee Redmond (USA)",
     "value": "28 ft 4.5 in total (all nails)", "context": "Grown over 30 years", "year": 2008,
     "notes": "Nails were lost in a 2009 car accident."},
    {"category": "Human Body", "title": "Longest Hair (Living)", "holder": "Xie Qiuping (China)",
     "value": "18 ft 5.54 in (5.627 m)", "context": "Measured 2004", "year": 2004,
     "notes": "Growing since 1973."},
    {"category": "Human Body", "title": "Most Tattooed Person", "holder": "Gregory Paul McLaren (Australia)",
     "value": "100% of skin (incl. eyeballs, gums, tongue)", "context": "Guinness verified", "year": 2020,
     "notes": "Category includes internal/uncommon surfaces."},

    # Athletics / Sports
    {"category": "Sports", "title": "Men's 100m Sprint", "holder": "Usain Bolt (Jamaica)",
     "value": "9.58 seconds", "context": "Berlin World Championships", "year": 2009,
     "notes": "Longest-standing modern sprint record."},
    {"category": "Sports", "title": "Women's 100m Sprint", "holder": "Florence Griffith-Joyner (USA)",
     "value": "10.49 seconds", "context": "US Olympic Trials, Indianapolis", "year": 1988,
     "notes": "One of track's most enduring records."},
    {"category": "Sports", "title": "Men's Marathon", "holder": "Kelvin Kiptum (Kenya)",
     "value": "2:00:35", "context": "Chicago Marathon", "year": 2023,
     "notes": "First sub-2:01 in a record-eligible race."},
    {"category": "Sports", "title": "Women's Marathon", "holder": "Ruth Chepngetich (Kenya)",
     "value": "2:09:56", "context": "Chicago Marathon", "year": 2024,
     "notes": "First woman under 2:10."},
    {"category": "Sports", "title": "Men's High Jump", "holder": "Javier Sotomayor (Cuba)",
     "value": "2.45 m (8 ft 0.25 in)", "context": "Salamanca, Spain", "year": 1993,
     "notes": "Longest-standing record in athletics."},
    {"category": "Sports", "title": "Men's Weightlifting Total (109kg+)", "holder": "Lasha Talakhadze (Georgia)",
     "value": "489 kg total (225 snatch + 264 clean & jerk)", "context": "Tokyo Olympics", "year": 2021,
     "notes": "Snatch + clean & jerk combined."},
    {"category": "Sports", "title": "Most Olympic Gold Medals", "holder": "Michael Phelps (USA)",
     "value": "23 gold medals", "context": "Swimming, 2004–2016", "year": 2016,
     "notes": "28 total Olympic medals overall."},

    # Nature
    {"category": "Nature", "title": "Tallest Tree", "holder": "Hyperion (Coast Redwood)",
     "value": "380.3 ft (115.92 m)", "context": "Redwood National Park, California", "year": 2006,
     "notes": "Exact location kept confidential to protect the tree."},
    {"category": "Nature", "title": "Largest Land Animal", "holder": "African Bush Elephant",
     "value": "Up to 24,000 lb (10,900 kg)", "context": "Sub-Saharan Africa", "year": None,
     "notes": "Males typically largest of the species."},
    {"category": "Nature", "title": "Largest Animal Ever", "holder": "Blue Whale",
     "value": "Up to 200 tons, 98 ft (30 m)", "context": "Global oceans", "year": None,
     "notes": "Largest animal known to have existed, living or extinct."},
    {"category": "Nature", "title": "Fastest Land Animal", "holder": "Cheetah",
     "value": "Up to 70 mph (113 km/h)", "context": "Sub-Saharan Africa", "year": None,
     "notes": "Can only sustain top speed for ~20-30 seconds."},
    {"category": "Nature", "title": "Deepest Point in the Ocean", "holder": "Challenger Deep, Mariana Trench",
     "value": "35,876 ft (10,935 m)", "context": "Western Pacific Ocean", "year": 2021,
     "notes": "Deepest confirmed measurement to date."},
    {"category": "Nature", "title": "Highest Recorded Temperature", "holder": "Furnace Creek, Death Valley, USA",
     "value": "134°F (56.7°C)", "context": "Death Valley, California", "year": 1913,
     "notes": "Still recognized by WMO as the official record."},
    {"category": "Nature", "title": "Lowest Recorded Temperature", "holder": "Vostok Station, Antarctica",
     "value": "-128.6°F (-89.2°C)", "context": "Antarctic Plateau", "year": 1983,
     "notes": "Coldest naturally occurring temperature ever measured on Earth's surface."},

    # Structures / Engineering
    {"category": "Structures", "title": "Tallest Building", "holder": "Burj Khalifa",
     "value": "2,717 ft (828 m)", "context": "Dubai, UAE", "year": 2010,
     "notes": "Held the record since completion."},
    {"category": "Structures", "title": "Longest Bridge (Overall)", "holder": "Danyang–Kunshan Grand Bridge",
     "value": "102.4 miles (164.8 km)", "context": "Jiangsu, China", "year": 2011,
     "notes": "Part of the Beijing–Shanghai High-Speed Railway."},
    {"category": "Structures", "title": "Largest Dam", "holder": "Three Gorges Dam",
     "value": "22,500 MW capacity", "context": "Yangtze River, China", "year": 2012,
     "notes": "World's largest power station by installed capacity."},
    {"category": "Structures", "title": "Longest Road Tunnel", "holder": "Laerdal Tunnel",
     "value": "15.2 miles (24.5 km)", "context": "Norway", "year": 2000,
     "notes": "Features mood-lighting caverns to reduce driver fatigue."},

    # Technology / Space
    {"category": "Technology", "title": "Fastest Supercomputer", "holder": "El Capitan (HPE Cray)",
     "value": "~1.742 exaflops (Linpack)", "context": "Lawrence Livermore National Lab, USA", "year": 2024,
     "notes": "First to exceed 1.7 exaflops sustained; TOP500 rankings update biannually."},
    {"category": "Technology", "title": "Fastest Internet Speed (Lab)", "holder": "Aston University research team",
     "value": "301 Tbit/s over a single fiber", "context": "UK/Japan collaboration", "year": 2024,
     "notes": "Achieved using an extended optical wavelength band."},
    {"category": "Space", "title": "Farthest Human-Made Object from Earth", "holder": "Voyager 1",
     "value": "~15.5 billion miles (25 billion km) and increasing", "context": "Interstellar space", "year": None,
     "notes": "Launched in 1977, still transmitting data."},
    {"category": "Space", "title": "Fastest Human-Made Object", "holder": "Parker Solar Probe",
     "value": "~394,736 mph (635,266 km/h)", "context": "Close solar approach", "year": 2024,
     "notes": "Speed record broken repeatedly as it nears the Sun."},
    {"category": "Space", "title": "Longest Single Human Spaceflight", "holder": "Valeri Polyakov (Russia)",
     "value": "437.7 days", "context": "Mir Space Station", "year": 1995,
     "notes": "Still the longest continuous stay in space by an individual."},

    # Food / Odd Records
    {"category": "Food & Culture", "title": "Largest Pizza Ever Made", "holder": "NIPfood (Italy)",
     "value": "13,570.23 sq ft (1,261.65 m²)", "context": "Rome, Italy", "year": 2012,
     "notes": "Made without a pan; gluten-free."},
    {"category": "Food & Culture", "title": "Spiciest Chili Pepper", "holder": "Pepper X",
     "value": "2,693,000 Scoville Heat Units", "context": "Bred by Ed Currie, USA", "year": 2023,
     "notes": "Surpassed the Carolina Reaper as the hottest verified pepper."},
    {"category": "Food & Culture", "title": "Largest Gathering of People Dressed as Superheroes", "holder": "Team Rubicon UK",
     "value": "1,608 people", "context": "Liverpool, UK", "year": 2018,
     "notes": "Guinness World Records category."},
]

CATEGORIES = sorted(set(r["category"] for r in RECORDS))

# ----------------------------- STATE -------------------------------------

def load_favorites():
    if os.path.exists(FAVORITES_FILE):
        try:
            with open(FAVORITES_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_favorites(favs):
    with open(FAVORITES_FILE, "w") as f:
        json.dump(favs, f)

if "favorites" not in st.session_state:
    st.session_state.favorites = load_favorites()
if "theme" not in st.session_state:
    st.session_state.theme = "Nebula Purple"

# ----------------------------- STYLES -------------------------------------

t = THEMES[st.session_state.theme]

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Outfit', sans-serif;
}}

.stApp {{
    background: radial-gradient(ellipse at top, #1a1333 0%, #0a0715 50%, #050308 100%);
    background-attachment: fixed;
}}

.stApp::before {{
    content: "";
    position: fixed;
    top: 0; left: 0; width: 100%; height: 100%;
    background-image:
        radial-gradient(2px 2px at 20% 30%, white, transparent),
        radial-gradient(2px 2px at 60% 70%, white, transparent),
        radial-gradient(1px 1px at 80% 10%, white, transparent),
        radial-gradient(1px 1px at 40% 90%, white, transparent),
        radial-gradient(1px 1px at 90% 50%, white, transparent);
    background-size: 300px 300px;
    opacity: 0.4;
    pointer-events: none;
    z-index: 0;
}}

h1, h2, h3 {{
    color: white !important;
    font-weight: 700 !important;
}}

.hero {{
    text-align: center;
    padding: 1.5rem 0 1rem 0;
}}

.hero h1 {{
    font-size: 2.6rem;
    background: linear-gradient(135deg, {t['primary']}, {t['secondary']});
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.2rem;
}}

.hero p {{
    color: rgba(255,255,255,0.6);
    font-size: 1rem;
}}

.glass-card {{
    background: rgba(255,255,255,0.05);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 18px;
    padding: 1.3rem 1.5rem;
    margin-bottom: 1rem;
    transition: all 0.25s ease;
    position: relative;
}}

.glass-card:hover {{
    border-color: {t['primary']}88;
    transform: translateY(-3px);
    box-shadow: 0 8px 24px rgba(0,0,0,0.4);
}}

.record-title {{
    font-size: 1.15rem;
    font-weight: 700;
    color: white;
    margin-bottom: 0.3rem;
}}

.record-value {{
    font-size: 1.4rem;
    font-weight: 800;
    background: linear-gradient(135deg, {t['primary']}, {t['accent']});
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0.2rem 0;
}}

.record-holder {{
    color: {t['secondary']};
    font-weight: 600;
    font-size: 0.95rem;
}}

.record-context {{
    color: rgba(255,255,255,0.55);
    font-size: 0.85rem;
    margin-top: 0.3rem;
}}

.record-notes {{
    color: rgba(255,255,255,0.4);
    font-size: 0.8rem;
    font-style: italic;
    margin-top: 0.5rem;
    border-top: 1px solid rgba(255,255,255,0.08);
    padding-top: 0.5rem;
}}

.pill {{
    display: inline-block;
    background: {t['primary']}22;
    color: {t['primary']};
    border: 1px solid {t['primary']}55;
    border-radius: 999px;
    padding: 0.15rem 0.7rem;
    font-size: 0.72rem;
    font-weight: 600;
    margin-bottom: 0.5rem;
}}

section[data-testid="stSidebar"] {{
    background: rgba(10,7,21,0.9);
    backdrop-filter: blur(10px);
}}

div[data-testid="stMetricValue"] {{
    color: {t['primary']} !important;
}}

.stTextInput input, .stSelectbox div[data-baseweb="select"] {{
    background: rgba(255,255,255,0.06) !important;
    color: white !important;
    border-radius: 10px !important;
}}
</style>
""", unsafe_allow_html=True)

# ----------------------------- SIDEBAR -------------------------------------

with st.sidebar:
    st.markdown("### 🎨 Theme")
    st.session_state.theme = st.selectbox("Color theme", list(THEMES.keys()),
                                           index=list(THEMES.keys()).index(st.session_state.theme))

    st.markdown("---")
    st.markdown("### 🔍 Filter Records")
    search = st.text_input("Search records", placeholder="e.g. tallest, fastest, ocean...")
    selected_categories = st.multiselect("Categories", CATEGORIES, default=[])

    st.markdown("---")
    st.markdown(f"### ⭐ Favorites ({len(st.session_state.favorites)})")
    show_favs_only = st.checkbox("Show favorites only")

    st.markdown("---")
    st.markdown(f"**{len(RECORDS)}** records across **{len(CATEGORIES)}** categories")
    st.caption("Curated dataset — updated periodically. Some records (e.g. supercomputers, sprint times) change as new achievements are verified.")

# ----------------------------- HERO -------------------------------------

st.markdown("""
<div class="hero">
<h1>🏆 OrbitRecords</h1>
<p>Explore the extremes of our world — fastest, tallest, deepest, rarest.</p>
</div>
""", unsafe_allow_html=True)

# ----------------------------- FILTER LOGIC -------------------------------------

filtered = RECORDS
if search:
    s = search.lower()
    filtered = [r for r in filtered if s in r["title"].lower() or s in r["holder"].lower()
                or s in r["value"].lower() or s in r["context"].lower() or s in r["category"].lower()]
if selected_categories:
    filtered = [r for r in filtered if r["category"] in selected_categories]
if show_favs_only:
    filtered = [r for r in filtered if r["title"] in st.session_state.favorites]

# Quick stats row
col1, col2, col3 = st.columns(3)
col1.metric("Records shown", len(filtered))
col2.metric("Categories", len(CATEGORIES) if not selected_categories else len(selected_categories))
col3.metric("Your favorites", len(st.session_state.favorites))

st.markdown("---")

if not filtered:
    st.info("No records match your filters. Try clearing search or category selections.")
else:
    # group by category for display
    grouped = {}
    for r in filtered:
        grouped.setdefault(r["category"], []).append(r)

    for cat in sorted(grouped.keys()):
        st.markdown(f"## {cat}")
        cols = st.columns(2)
        for i, r in enumerate(grouped[cat]):
            with cols[i % 2]:
                is_fav = r["title"] in st.session_state.favorites
                year_str = f" · {r['year']}" if r["year"] else ""
                st.markdown(f"""
                <div class="glass-card">
                    <span class="pill">{r['category']}</span>
                    <div class="record-title">{r['title']}</div>
                    <div class="record-value">{r['value']}</div>
                    <div class="record-holder">{r['holder']}</div>
                    <div class="record-context">{r['context']}{year_str}</div>
                    <div class="record-notes">{r['notes']}</div>
                </div>
                """, unsafe_allow_html=True)
                fav_label = "💔 Remove favorite" if is_fav else "🤍 Add favorite"
                if st.button(fav_label, key=f"fav_{r['title']}"):
                    if is_fav:
                        st.session_state.favorites.remove(r["title"])
                    else:
                        st.session_state.favorites.append(r["title"])
                    save_favorites(st.session_state.favorites)
                    st.rerun()

st.markdown("---")
st.caption("OrbitRecords · Part of the App Universe · Dataset compiled from Guinness World Records, WMO, TOP500, and other public sources. Some categories evolve — verify time-sensitive records independently.")
