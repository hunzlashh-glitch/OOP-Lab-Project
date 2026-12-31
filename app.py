"""
PUBG ARENA — Esports Tournament Management
Run from the project root:
    python -m streamlit run app.py

This app keeps the existing console entry point (src/main.py) untouched.
Data is stored in the project's data/ directory as JSON.
"""



import hashlib
import hmac
import html
import json
import secrets
import sys
from datetime import date, datetime, time
from pathlib import Path

import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# PROJECT SETUP AND OPTIONAL OOP INTEGRATION
# ---------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DATA = ROOT / "data"
DATA.mkdir(parents=True, exist_ok=True)

for folder in (ROOT, SRC):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

try:
    from src.player import Player
    from src.team import Team
    from src.pubg_tournament import PUBGTournament
    try:
        from src.registration import Registration
    except ImportError:
        Registration = None
except Exception:
    try:
        from player import Player
        from team import Team
        from pubg_tournament import PUBGTournament
        from registration import Registration
    except Exception:
        Player = Team = PUBGTournament = Registration = None

def set_native_theme():
    for key, value in {"base": "light", "primaryColor": "#53787D", "backgroundColor": "#EEE7DA",
                       "secondaryBackgroundColor": "#FBF8F2", "textColor": "#1F3336"}.items():
        st._config.set_option(f"theme.{key}", value)


set_native_theme()
st.set_page_config(
    page_title="PUBG ARENA | Esports Command Center",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------------

PLACEMENT_POINTS = {
    1: 10,
    2: 6,
    3: 5,
    4: 4,
    5: 3,
    6: 2,
    7: 1,
    8: 1,
}
KILL_POINT_VALUE = 1

PLAYER_AVATARS = [
    ("🪖", "Desert Raider"), ("🎯", "Sharpshooter"),
    ("🦅", "War Eagle"), ("🐺", "Night Wolf"),
    ("☠️", "Skull Ops"), ("🔥", "Firestorm"),
    ("👑", "Royal Ace"), ("🤖", "Cyber Soldier"),
    ("🥷", "Shadow Ninja"),
]
TEAM_LOGOS = [
    ("🦅", "Eagle Force"), ("🐺", "Wolf Pack"),
    ("🔥", "Inferno"), ("☠️", "Skull Unit"),
    ("👑", "Royal Squad"), ("🐉", "Dragon Core"),
    ("🦂", "Scorpion"), ("⚡", "Thunder"),
    ("🦈", "Shark Unit"), ("🛡️", "Iron Guard"),
    ("🎯", "Deadshot"), ("🐍", "Viper"),
    ("🦁", "Lion Heart"), ("🌪️", "Storm"),
    ("👹", "Demon Crew"), ("🚀", "Sky Raiders"),
]

DEFAULTS = {
    "players.json": [],
    "teams.json": [],
    "tournament.json": [],
    "tournament_details.json": {},
    "matches.json": [],
    "schedules.json": [],
    "brackets.json": [],
    "winners.json": [],
    "player_statistics.json": [],
    "tournament_history.json": [],
    "organizers.json": [],
    "team_requests.json": [],
}

# Keep the legacy organizer account available on first run.
if not (DATA / "organizers.json").exists():
    DEFAULTS["organizers.json"] = [{
        "username": "organizer01",
        "name": "Main Organizer",
        "email": "organizer01@pubgarena.local",
        "password": "org7866",
        "active": True,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }]

for filename, default_value in DEFAULTS.items():
    target = DATA / filename
    if not target.exists():
        target.write_text(
            json.dumps(default_value, indent=4, ensure_ascii=False),
            encoding="utf-8",
        )


def read_json(filename, fallback=None):
    if fallback is None:
        fallback = DEFAULTS.get(filename, [])
    target = DATA / filename
    try:
        if not target.exists():
            return fallback
        value = json.loads(target.read_text(encoding="utf-8"))
        return fallback if value is None else value
    except (OSError, json.JSONDecodeError):
        return fallback


def write_json(filename, value):
    target = DATA / filename
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".tmp")
    temporary.write_text(
        json.dumps(value, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )
    temporary.replace(target)


def rows(value):
    return value if isinstance(value, list) else []


def clean(value):
    return html.escape(str(value if value is not None else ""))


def player_by_ign(ign, player_rows=None):
    target = str(ign).casefold()
    player_rows = rows(read_json("players.json")) if player_rows is None else player_rows
    return next(
        (item for item in player_rows
         if str(item.get("user_ingame_name", "")).casefold() == target),
        None,
    )


def team_by_id(team_id, team_rows=None):
    team_rows = rows(read_json("teams.json")) if team_rows is None else team_rows
    return next((item for item in team_rows if str(item.get("team_id")) == str(team_id)), None)


def team_by_name(name, team_rows=None):
    team_rows = rows(read_json("teams.json")) if team_rows is None else team_rows
    return next((item for item in team_rows
                 if str(item.get("team_name", "")).casefold() == str(name).casefold()), None)


def player_team(ign, team_rows=None):
    team_rows = rows(read_json("teams.json")) if team_rows is None else team_rows
    target = str(ign).casefold()
    return next(
        (team for team in team_rows
         if any(str(member).casefold() == target for member in rows(team.get("players")))),
        None,
    )


def player_object(record):
    if Player is None:
        return None
    return Player(
        record.get("user_ingame_name", ""),
        record.get("name", ""),
        record.get("email", ""),
        record.get("password", ""),
        record.get("game_name", "PUBG Mobile"),
        str(record.get("game_id", "")),
    )


def make_team_object(record, player_rows):
    if Team is None:
        return None
    captain_record = player_by_ign(record.get("captain", ""), player_rows)
    if not captain_record:
        return None
    team = Team(
        record.get("team_id", ""),
        record.get("team_name", "Unnamed Team"),
        player_object(captain_record),
    )
    for ign in rows(record.get("players")):
        if str(ign).casefold() == str(record.get("captain", "")).casefold():
            continue
        member = player_by_ign(ign, player_rows)
        if member:
            team.add_player(player_object(member))
    return team


def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 240000
    ).hex()
    return f"pbkdf2${salt}${digest}"


def verify_password(stored, supplied):
    stored = str(stored or "")
    if stored.startswith("pbkdf2$"):
        try:
            _, salt, expected = stored.split("$", 2)
            actual = hashlib.pbkdf2_hmac(
                "sha256", supplied.encode("utf-8"), salt.encode("utf-8"), 240000
            ).hex()
            return hmac.compare_digest(expected, actual)
        except ValueError:
            return False
    # Backward compatibility with the project's existing plain-text JSON passwords.
    return hmac.compare_digest(stored, str(supplied))


def new_id(prefix, existing):
    numbers = []
    for item in existing:
        raw = str(item.get("team_id", item.get("match_id", "")))
        if raw.startswith(prefix):
            try:
                numbers.append(int(raw[len(prefix):]))
            except ValueError:
                pass
    return f"{prefix}{max(numbers, default=0) + 1:03d}"


def get_tournament():
    value = read_json("tournament_details.json", {})
    return value if isinstance(value, dict) else {}


def registered_teams():
    return rows(read_json("tournament.json"))


def get_current_team_rows():
    all_teams = rows(read_json("teams.json"))
    registered = registered_teams()
    registered_ids = {str(t.get("team_id")) for t in registered}
    return [t for t in all_teams if str(t.get("team_id")) in registered_ids]


def placement_points(position):
    try:
        return PLACEMENT_POINTS.get(int(position), 0)
    except (TypeError, ValueError):
        return 0


def current_match_results(match):
    result = match.get("team_results", {})
    return result if isinstance(result, dict) else {}


def aggregate_tournament(tournament_id=None):
    """Rebuild standings from saved match results; no double-counting on edits."""
    teams = rows(read_json("teams.json"))
    if tournament_id:
        registered_ids = {str(t.get("team_id")) for t in rows(read_json("tournament.json"))}
        teams = [t for t in teams if str(t.get("team_id")) in registered_ids]
    players = rows(read_json("players.json"))
    schedules = rows(read_json("schedules.json"))
    team_totals = {}
    player_totals = {}

    for team in teams:
        tid = str(team.get("team_id"))
        team_totals[tid] = {
            "team_id": tid,
            "team_name": team.get("team_name", "Unnamed Team"),
            "logo": team.get("logo", "🛡️"),
            "matches": 0,
            "wins": 0,
            "kills": 0,
            "kill_points": 0,
            "placement_points": 0,
            "points": 0,
            "best_position": None,
        }

    for player in players:
        ign = player.get("user_ingame_name", "")
        player_totals[str(ign).casefold()] = {
            "player_id": ign,
            "player_name": player.get("name", ign),
            "game_id": player.get("game_id", ""),
            "team_name": (player_team(ign, teams) or {}).get("team_name", "Unassigned"),
            "matches": 0,
            "kills": 0,
            "damage": 0.0,
            "best_kills": 0,
            "points": 0,
        }

    for match in schedules:
        if tournament_id and str(match.get("tournament_id")) != str(tournament_id):
            continue
        # Only completed matches count towards official standings.
        if match.get("status") != "Completed":
            continue

        team_results = current_match_results(match)
        player_performances = match.get("player_performances", {})
        if not isinstance(player_performances, dict):
            player_performances = {}

        match_kills_by_team = {}
        for ign, performance in player_performances.items():
            if not isinstance(performance, dict):
                continue
            player = player_totals.get(str(ign).casefold())
            if player is None:
                player = {
                    "player_id": ign, "player_name": ign, "game_id": "",
                    "team_name": "Unassigned", "matches": 0, "kills": 0,
                    "damage": 0.0, "best_kills": 0, "points": 0,
                }
                player_totals[str(ign).casefold()] = player
            kills = max(0, int(performance.get("kills", 0) or 0))
            damage = max(0.0, float(performance.get("damage", 0) or 0))
            player["matches"] += 1
            player["kills"] += kills
            player["damage"] += damage
            player["best_kills"] = max(player["best_kills"], kills)
            player["points"] += kills * KILL_POINT_VALUE
            team_id = str(performance.get("team_id", ""))
            match_kills_by_team[team_id] = match_kills_by_team.get(team_id, 0) + kills

        for team_id, result in team_results.items():
            team = team_totals.get(str(team_id))
            if team is None:
                continue
            position = int(result.get("position", 0) or 0)
            kills = int(result.get("total_kills", match_kills_by_team.get(str(team_id), 0)) or 0)
            place_pts = placement_points(position)
            kill_pts = kills * KILL_POINT_VALUE
            team["matches"] += 1
            team["kills"] += kills
            team["kill_points"] += kill_pts
            team["placement_points"] += place_pts
            team["points"] += kill_pts + place_pts
            if position == 1:
                team["wins"] += 1
            if position:
                team["best_position"] = (
                    position if team["best_position"] is None
                    else min(team["best_position"], position)
                )

    team_rows = sorted(
        team_totals.values(),
        key=lambda item: (
            -item["points"], -item["wins"], -item["kills"],
            item["best_position"] or 999, item["team_name"].casefold(),
        ),
    )
    player_rows = sorted(
        player_totals.values(),
        key=lambda item: (-item["kills"], -item["damage"], item["player_name"].casefold()),
    )
    return team_rows, player_rows


def save_match_result(match_id, status, positions, performances, teams_in_match):
    schedules = rows(read_json("schedules.json"))
    match = next((item for item in schedules if item.get("match_id") == match_id), None)
    if not match:
        return False, "Match not found."

    team_results = {}
    for team in teams_in_match:
        tid = str(team.get("team_id"))
        position = int(positions.get(tid, 0))
        team_kills = sum(
            int(perf.get("kills", 0))
            for perf in performances.values()
            if str(perf.get("team_id")) == tid
        )
        team_results[tid] = {
            "team_name": team.get("team_name", ""),
            "position": position,
            "placement_points": placement_points(position),
            "total_kills": team_kills,
            "kill_points": team_kills * KILL_POINT_VALUE,
            "total_points": placement_points(position) + team_kills * KILL_POINT_VALUE,
        }

    match["status"] = status
    match["team_results"] = team_results
    match["player_performances"] = performances
    match["scores"] = {
        result["team_name"]: result["total_points"]
        for result in team_results.values()
    }
    match["winner"] = next(
        (result["team_name"] for result in team_results.values()
         if result["position"] == 1),
        None,
    )
    match["result_updated_at"] = datetime.now().isoformat(timespec="seconds")
    write_json("schedules.json", schedules)
    # Keep legacy match records in sync for compatibility with the original project.
    legacy_matches = rows(read_json("matches.json"))
    legacy = next((item for item in legacy_matches if item.get("match_id") == match_id), None)
    if legacy is None:
        legacy_matches.append({
            "match_id": match_id, "tournament_id": match.get("tournament_id"),
            "status": status, "scores": match["scores"],
            "team_results": team_results,
        })
    else:
        legacy.update(status=status, scores=match["scores"], team_results=team_results)
    write_json("matches.json", legacy_matches)
    return True, "Match results and all player/team statistics have been updated."


# ---------------------------------------------------------------------------
# SESSION STATE, THEME AND ACCESS CONTROL
# --------------------------------------------------------------------------------------

STATE_DEFAULTS = {
    "logged_in": False,
    "role": "",
    "account": "",
    "page": "Dashboard",
}
for key, value in STATE_DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


def theme_tokens(theme_name=None):
    return {"bg": "#EEE7DA", "surface": "#FBF8F2", "surface2": "#E3DCCD", "text": "#1F3336",
            "muted": "#47666A", "border": "#CFC6B3", "accent": "#53787D", "accent2": "#70B991",
            "input": "#FBF8F2", "hero": "#3F5F63"}


C = theme_tokens()


def inject_theme():
    st.markdown(f"""
    <style>
    :root {{ color-scheme: {'light'}; }}
    html, body, [data-testid="stAppViewContainer"], .stApp {{
        background: {C['bg']} !important; color: {C['text']} !important;
    }}
    [data-testid="stHeader"] {{ background: transparent !important; }}
    [data-testid="stSidebar"] {{
        background: {C['surface']} !important;
        border-right: 1px solid {C['border']} !important;
    }}
    [data-testid="stSidebar"] * {{ color: {C['text']} !important; }}

    /* Modern sidebar navigation */
    [data-testid="stSidebar"] [data-testid="stRadio"] > label {{
        display: none !important;
    }}
    [data-testid="stSidebar"] [data-testid="stRadio"] > div {{
        gap: 7px !important;
    }}
    [data-testid="stSidebar"] [data-testid="stRadio"] label {{
        display: flex !important;
        align-items: center !important;
        padding: 10px 13px !important;
        margin: 2px 0 !important;
        border: 1px solid transparent !important;
        border-radius: 11px !important;
        background: transparent !important;
        transition: all .18s ease-in-out !important;
        cursor: pointer !important;
        min-height: 42px !important;
    }}
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {{
        background: {C['surface2']} !important;
        border-color: {C['border']} !important;
        transform: translateX(2px);
    }}
    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {{
        background: linear-gradient(105deg, rgba(245,166,35,.20), rgba(249,115,114,.10)) !important;
        border: 1px solid {C['accent']} !important;
        box-shadow: inset 3px 0 0 {C['accent']} !important;
        font-weight: 800 !important;
    }}
    /* Sidebar navigation uses buttons, not radio controls. */
    [data-testid="stSidebar"] [data-testid="stButton"] button {{
        width: 100% !important;
        justify-content: flex-start !important;
        text-align: left !important;
        padding: 9px 13px !important;
        margin: 2px 0 !important;
        border-radius: 11px !important;
        background: {C['surface2']} !important;
        color: {C['text']} !important;
        border: 1px solid {C['border']} !important;
    }}
    [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {{
        background: linear-gradient(105deg, rgba(245,166,35,.24), rgba(249,115,114,.14)) !important;
        color: {C['text']} !important;
        border: 1px solid {C['accent']} !important;
        box-shadow: inset 3px 0 0 {C['accent']} !important;
    }}
    [data-testid="stSidebar"] [data-testid="stButton"] button {{
        border-radius: 11px !important;
        min-height: 42px !important;
        font-weight: 750 !important;
    }}
    .sidebar-section-label {{
        color: {C['muted']} !important;
        font-size: 10px !important;
        font-weight: 900 !important;
        letter-spacing: 1.8px !important;
        margin: 15px 0 8px 4px !important;
    }}
    .sidebar-brand {{
        padding: 12px 12px 15px 12px;
        border-radius: 16px;
        background: linear-gradient(130deg, rgba(245,166,35,.15), rgba(249,115,114,.10));
        border: 1px solid {C['border']};
        margin-bottom: 12px;
    }}
    .block-container {{ max-width: 1580px; padding-top: 1.5rem; padding-bottom: 3rem; }}
    h1,h2,h3,h4,h5,h6,p,span,label,li,div,small {{
        color: inherit;
    }}
    .stMarkdown, .stText, [data-testid="stCaptionContainer"] {{
        color: {C['text']} !important;
    }}
    [data-testid="stCaptionContainer"] p, .stCaption {{
        color: {C['muted']} !important;
    }}
    input, textarea, [data-baseweb="select"] > div, [data-baseweb="input"] > div {{
        background: {C['input']} !important;
        color: {C['text']} !important;
        border-color: {C['border']} !important;
    }}
    input::placeholder, textarea::placeholder {{ color: {C['muted']} !important; opacity: 1 !important; }}
    [data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"] {{
        background: {C['surface']} !important; color: {C['text']} !important;
    }}
    [role="option"], [role="listbox"] * {{ color: {C['text']} !important; }}
    div[data-testid="stMetric"] {{
        background: {C['surface']} !important; border: 1px solid {C['border']} !important;
        padding: 15px 17px; border-radius: 16px;
    }}
    [data-testid="stMetricLabel"] *, [data-testid="stMetricValue"] *,
    [data-testid="stMetricDelta"] * {{ color: {C['text']} !important; }}
    [data-testid="stDataFrame"], [data-testid="stTable"] {{
        border: 1px solid {C['border']} !important; border-radius: 12px; overflow: hidden;
    }}
    [data-testid="stDataFrame"] * {{ color: {C['text']} !important; }}
    [data-testid="stDataFrame"] canvas {{ filter: none !important; }}
    [data-baseweb="select"] *, [data-baseweb="input"] *,
    [data-testid="stSelectbox"] *, [data-testid="stMultiSelect"] *,
    [data-testid="stNumberInput"] *, [data-testid="stTextInput"] *,
    [data-testid="stTextArea"] *, [data-testid="stDateInput"] *,
    [data-testid="stTimeInput"] *, [data-testid="stRadio"] *,
    [data-testid="stCheckbox"] *, [data-testid="stSlider"] *,
    [data-testid="stTabs"] button, [data-testid="stExpander"] summary {{
        color: {C['text']} !important;
    }}
    [data-testid="stAlert"] *, [data-testid="stNotification"] * {{ color: inherit; }}
    a {{ color: {C['accent']} !important; }}
    [data-testid="stVegaLiteChart"] svg text {{ fill: {C['text']} !important; }}
    [data-testid="stVegaLiteChart"] svg {{ background: transparent !important; }}
    div.stButton > button, div.stFormSubmitButton > button {{
        border-radius: 11px !important; font-weight: 750 !important;
        border: 1px solid {C['border']} !important; min-height: 2.55rem;
    }}
    div.stButton > button[kind="primary"], div.stFormSubmitButton > button[kind="primary"] {{
        background: linear-gradient(110deg, {C['accent']}, {C['accent2']}) !important;
        color: #111827 !important; border: 0 !important;
    }}
    [data-testid="stExpander"] {{
        background: {C['surface']} !important; border: 1px solid {C['border']} !important;
        border-radius: 14px !important;
    }}
    hr {{ border-color: {C['border']} !important; }}
    .arena-hero {{
        background:
          radial-gradient(circle at 78% 20%, rgba(249,115,22,.28), transparent 26%),
          radial-gradient(circle at 15% 100%, rgba(59,130,246,.22), transparent 35%),
          linear-gradient(115deg, #0B1220 0%, #18263B 58%, #3A202A 100%);
        border: 1px solid #475569; border-radius: 24px; padding: 32px 36px;
        min-height: 230px; margin-bottom: 22px; position: relative; overflow: hidden;
    }}
    .arena-hero:after {{
        content: "⚔"; position: absolute; right: 5%; top: -30px;
        font-size: 210px; opacity: .10; transform: rotate(-12deg); color: #FBBF24;
    }}
    .eyebrow {{ color: #FBBF24 !important; font-size: 11px; letter-spacing: 3px; font-weight: 900; }}
    .hero-heading {{ color: #FFFFFF !important; font-size: clamp(28px,4vw,46px);
        font-weight: 950; line-height: 1.05; margin: 12px 0; }}
    .hero-sub {{ color: #E2E8F0 !important; font-size: 14px; max-width: 720px; }}
    .hero-foot {{ color: #FCD34D !important; font-size: 11px; letter-spacing: 2px;
        font-weight: 850; margin-top: 22px; }}
    .section-tag {{ color: {C['accent']} !important; letter-spacing: 2px;
        font-size: 10px; font-weight: 900; }}
    .arena-card {{
        background: {C['surface']}; border: 1px solid {C['border']};
        border-radius: 17px; padding: 18px; margin-bottom: 10px;
    }}
    .arena-muted {{ color: {C['muted']} !important; }}
    .logo-orb {{
        display:inline-flex; align-items:center; justify-content:center;
        width:54px;height:54px;border-radius:16px;font-size:30px;
        background:linear-gradient(145deg,#25344B,#111827);
        border:1px solid #64748B; box-shadow:0 8px 20px rgba(0,0,0,.22);
    }}
    .rank-chip {{ display:inline-block; border-radius:999px; padding:4px 10px;
        background:rgba(245,158,11,.15); color:#FBBF24 !important;
        font-size:11px; font-weight:900; }}
    .tiny-label {{ color: {C['muted']} !important; font-size:10px;
        letter-spacing:1.2px; font-weight:850; }}
    .big-number {{ color: {C['accent']} !important; font-size:28px; font-weight:950; }}
    .login-panel {{ background:{C['surface']}; border:1px solid {C['border']};
        padding:24px; border-radius:20px; }}
    .stProgress > div > div > div > div {{ background: {C['accent']} !important; }}
    </style>
    """, unsafe_allow_html=True)


inject_theme()


def page_header(tag, title, subtitle):
    st.markdown(
        f"<div class='section-tag'>{clean(tag)}</div>"
        f"<h1 style='margin:4px 0 2px'>{clean(title)}</h1>"
        f"<p style='color:{C['muted']} !important;margin-top:0'>{clean(subtitle)}</p>",
        unsafe_allow_html=True,
    )
    st.divider()


def hero(title, subtitle, tag="PUBG MOBILE • ESPORTS COMMAND CENTER"):
    st.markdown(
        f"""<div class="arena-hero">
        <div class="eyebrow">{clean(tag)}</div>
        <div class="hero-heading">{clean(title)}</div>
        <div class="hero-sub">{clean(subtitle)}</div>
        <div class="hero-foot">COMPETE&nbsp;&nbsp; • &nbsp;&nbsp;TRACK&nbsp;&nbsp; • &nbsp;&nbsp;DOMINATE</div>
        </div>""",
        unsafe_allow_html=True,
    )


def metric_row(items):
    cols = st.columns(len(items))
    for col, item in zip(cols, items):
        label, value = item[0], item[1]
        help_text = item[2] if len(item) > 2 else None
        with col:
            st.metric(label, value, help=help_text)


def current_user():
    role = st.session_state.role
    account = st.session_state.account.casefold()
    if role == "Player":
        return next((p for p in rows(read_json("players.json"))
                     if str(p.get("email", "")).casefold() == account
                     or str(p.get("user_ingame_name", "")).casefold() == account), None)
    if role == "Organizer":
        return next((o for o in rows(read_json("organizers.json"))
                     if str(o.get("username", "")).casefold() == account
                     or str(o.get("email", "")).casefold() == account), None)
    return {"username": "admin0577", "name": "Administrator", "role": "Admin"}


def login_screen():
    left, right = st.columns([1.15, 0.85], gap="large", vertical_alignment="center")
    with left:
        st.markdown("""
        <div class="arena-hero" style="min-height:440px;display:flex;flex-direction:column;justify-content:center">
          <div class="eyebrow">BATTLE ROYALE • TOURNAMENT OPERATIONS</div>
          <div class="hero-heading">DROP IN.<br>RISE UP.<br>CLAIM THE CHICKEN.</div>
          <div class="hero-sub">A complete command center for PUBG teams, players, tournaments, match scoring and competitive standings.</div>
          <div class="hero-foot">SQUAD UP&nbsp; • &nbsp;SURVIVE&nbsp; • &nbsp;WIN</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("**🏆 PUBG ARENA**  ·  Tournament management, player analytics and team rankings.")
        st.caption("Custom esports artwork and selectable gaming emblems. Not affiliated with or endorsed by PUBG/KRAFTON.")
    with right:
        st.markdown("## Enter the Battleground")
        st.caption("Sign in to manage your squad, tournaments and match progress.")
        login_tab, signup_tab = st.tabs(["🔐 Sign in", "🎮 Player sign up"])
        with login_tab:
            with st.form("login_form"):
                account = st.text_input("Username or email")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("ENTER ARENA  →", type="primary", use_container_width=True)
            if submitted:
                account_value = account.strip()
                role = None
                if account_value.casefold() == "admin0577" and password == "AWAN7866":
                    role = "Admin"
                    account_value = "admin0577"
                else:
                    organizer = next(
                        (o for o in rows(read_json("organizers.json"))
                         if (str(o.get("username", "")).casefold() == account_value.casefold()
                             or str(o.get("email", "")).casefold() == account_value.casefold())
                         and o.get("active", True)
                         and verify_password(o.get("password"), password)),
                        None,
                    )
                    player = next(
                        (p for p in rows(read_json("players.json"))
                         if str(p.get("email", "")).casefold() == account_value.casefold()
                         and p.get("active", True) is not False
                         and verify_password(p.get("password"), password)),
                        None,
                    )
                    if organizer:
                        role = "Organizer"
                        account_value = organizer.get("username", account_value)
                    elif player:
                        role = "Player"
                        account_value = player.get("email", account_value)
                if role:
                    st.session_state.logged_in = True
                    st.session_state.role = role
                    st.session_state.account = account_value
                    st.session_state.page = "Dashboard"
                    st.rerun()
                else:
                    st.error("Incorrect username or password, or the account is inactive.")
        with signup_tab:
            with st.form("player_signup_form", clear_on_submit=True):
                name = st.text_input("Full name")
                email = st.text_input("Email")
                ign = st.text_input("PUBG in-game name")
                game_id = st.text_input("PUBG Game ID")
                avatar_labels = [f"{emoji}  {label}" for emoji, label in PLAYER_AVATARS]
                avatar_choice = st.selectbox("Choose your player avatar", avatar_labels)
                new_password = st.text_input("Password", type="password")
                confirm = st.text_input("Confirm password", type="password")
                create = st.form_submit_button("CREATE PLAYER ACCOUNT", type="primary", use_container_width=True)
            if create:
                player_rows = rows(read_json("players.json"))
                if not all([name.strip(), email.strip(), ign.strip(), game_id.strip(), new_password]):
                    st.error("Please complete all required fields.")
                elif "@" not in email or "." not in email.rsplit("@", 1)[-1]:
                    st.error("Please enter a valid email address.")
                elif len(new_password) < 6:
                    st.error("Password must be at least 6 characters long.")
                elif new_password != confirm:
                    st.error("Passwords do not match.")
                elif any(
                    str(p.get("email", "")).casefold() == email.strip().casefold()
                    or str(p.get("user_ingame_name", "")).casefold() == ign.strip().casefold()
                    or str(p.get("game_id", "")) == game_id.strip()
                    for p in player_rows
                ):
                    st.error("This email, in-game name, or PUBG ID is already registered.")
                else:
                    avatar = avatar_labels.index(avatar_choice)
                    emoji, avatar_name = PLAYER_AVATARS[avatar]
                    record = {
                        "user_ingame_name": ign.strip(), "name": name.strip(),
                        "email": email.strip(), "password": hash_password(new_password),
                        "game_name": "PUBG Mobile", "game_id": game_id.strip(),
                        "avatar": emoji, "avatar_name": avatar_name, "active": True,
                        "created_at": datetime.now().isoformat(timespec="seconds"),
                    }
                    player_rows.append(record)
                    write_json("players.json", player_rows)
                    st.success("Account created successfully. You can now sign in.")



# ---------------------------------------------------------------------------
# NEW DESIGN LAYER (replaces the look of the functions above)
# ---------------------------------------------------------------------------

PALETTE = dict(bg="#EEE7DA", surface="#FBF8F2", line="#CFC6B3", text="#1F3336", muted="#47666A")
FLARE, CRATE = "#FCCE77", "#70B991"


def esc(value):
    return html.escape(str(value))


def apply():
    c = PALETTE
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;700&family=Teko:wght@500;600&display=swap');
html body, html body .stApp, html body [data-testid="stAppViewContainer"] {{background:{c['bg']} !important;color:{c['text']} !important;font-family:'Barlow',sans-serif}}
html body .stApp h1, html body .stApp h2, html body .stApp h3, html body .hero-heading {{font-family:'Teko',sans-serif !important;font-weight:600 !important;letter-spacing:.3px;line-height:1.05}}
html body .stApp h1 {{font-size:3rem}}
html body [data-testid="stSidebar"] {{background:{c['surface']} !important;border-right:1px solid {c['line']} !important}}
html body .sidebar-brand {{background:{CRATE};border:0;border-radius:4px;color:#fff !important}}
html body .sidebar-brand * {{color:#fff !important}}
html body .sidebar-section-label, html body .section-tag {{display:none}}
html body [data-testid="stSidebar"] [data-testid="stButton"] button {{background:transparent !important;border:0 !important;border-left:3px solid transparent !important;border-radius:0 !important;box-shadow:none !important;transition:border-color .2s,padding .2s}}
html body [data-testid="stSidebar"] [data-testid="stButton"] button:hover {{border-left-color:{c['muted']} !important;padding-left:20px !important}}
html body [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {{border-left-color:{FLARE} !important;background:{c['bg']} !important}}
html body .stApp button[kind="primary"], html body .stApp button[kind="primaryFormSubmit"] {{background:{FLARE} !important;color:#1B1A10 !important;border:0 !important;border-radius:4px !important}}
html body .stApp button[kind="primary"] *, html body .stApp button[kind="primaryFormSubmit"] * {{color:#1B1A10 !important}}
html body .stApp button:active {{transform:scale(.97)}}
html body .stApp button:focus-visible {{outline:2px solid {FLARE} !important;outline-offset:2px}}
html body div[data-testid="stMetric"] {{background:{c['surface']} !important;border:0 !important;border-top:3px solid {c['line']} !important;border-radius:0 0 6px 6px}}
html body [data-testid="stMetricValue"] {{font-family:'Teko',sans-serif;font-size:2.6rem}}
html body .arena-card, html body .login-panel, html body [data-testid="stExpander"] {{background:{c['surface']} !important;border-color:{c['line']} !important;border-radius:6px !important}}
html body .logo-orb {{background:{c['bg']};border:2px solid {FLARE};border-radius:50%;box-shadow:none}}
html body .rank-chip {{border-radius:3px}}
html body .arena-hero {{position:relative;overflow:hidden;background:{c['surface']};border:0;border-radius:8px;padding:36px;min-height:230px;margin-bottom:22px}}
html body .arena-hero::after {{content:none}}
html body .hero-heading {{font-size:clamp(32px,3.6vw,48px);color:{c['text']} !important;position:relative;z-index:1;margin:0 0 10px;max-width:70%}}
html body .hero-sub {{color:{c['muted']} !important;position:relative;z-index:1;max-width:58%}}
html body .eyebrow, html body .hero-foot {{display:none}}
.zone {{position:absolute;right:-60px;top:50%;width:340px;height:340px;margin-top:-170px}}
.zone i {{position:absolute;inset:0;border-radius:50%;border:2px solid #70B991;animation:shrink 6s linear 3 both;opacity:0}}
.zone i:nth-child(2) {{animation-delay:2s}} .zone i:nth-child(3) {{animation-delay:4s}}
.zone b {{position:absolute;left:50%;top:50%;width:18px;height:18px;margin:-9px;background:{CRATE};border-top:6px solid {FLARE};animation:drop 3s ease-in-out 4}}
@keyframes shrink {{0% {{transform:scale(1);opacity:0}} 15% {{opacity:.9}} 100% {{transform:scale(.08);opacity:.2}}}}
@keyframes drop {{50% {{transform:translateY(-10px) rotate(6deg)}}}}
.race {{display:grid;grid-template-columns:minmax(80px,160px) 1fr 56px;gap:12px;align-items:center;margin:9px 0}}
.race div {{height:14px;background:{c['line']}}}
.race span {{display:block;height:100%;background:{c['muted']};transform-origin:left;animation:grow .9s ease-out both}}
.race.first span {{background:{FLARE}}}
.race em {{font:600 1.5rem 'Teko',sans-serif;text-align:right;font-style:normal}}
@keyframes grow {{from {{transform:scaleX(0)}}}}
@media (max-width:700px) {{.zone {{opacity:.3}} html body .hero-heading, html body .hero-sub {{max-width:100%}}}}
@media (prefers-reduced-motion:reduce) {{.zone i,.zone b,.race span {{animation:none !important}} .zone i {{opacity:.3}}}}
html body .stApp button[kind^="primary"], html body .stApp button[kind^="primary"] p {{color:#1B1A10 !important}}
html body [data-testid="stSidebar"] button[kind="primary"], html body [data-testid="stSidebar"] button[kind="primary"] p {{color:{c['text']} !important}}
html body [data-testid="stSidebar"] {{background:#3F5F63 !important}}
html body [data-testid="stSidebar"] * {{color:#EEE7DA !important}}
html body [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {{background:#FCCE77 !important}}
html body [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] * {{color:#1F3336 !important}}
html body .sidebar-brand {{background:#70B991 !important}}
html body [data-testid="stSidebar"] .sidebar-brand * {{color:#1F3336 !important}}
html body [data-testid="stSidebar"] .rank-chip {{background:#EEE7DA;color:#1F3336 !important}}
html body .rank-chip {{background:#FCCE77;color:#1F3336 !important}}
html body .arena-hero {{background:#3F5F63 !important}}
html body .arena-hero .hero-heading, html body .arena-hero .hero-sub {{color:#EEE7DA !important}}
html body div[data-testid="stMetric"] {{border-top:0 !important}}
.zone i:nth-child(2) {{border-color:#FCCE77}}
.race span {{background:#70B991}}
</style>""", unsafe_allow_html=True)


def hero(title, subtitle, tag=""):
    st.markdown(
        f'<div class="arena-hero"><div class="zone"><i></i><i></i><i></i><b></b></div>'
        f'<div class="hero-heading">{esc(title)}</div><div class="hero-sub">{esc(subtitle)}</div></div>',
        unsafe_allow_html=True)


def page_header(tag, title, subtitle):
    st.title(title)
    st.caption(subtitle)
    st.divider()


def metric_row(items):
    for col, item in zip(st.columns(len(items)), items):
        col.metric(item[0].capitalize(), item[1], help=item[2] if len(item) > 2 else None)


def race_bars(data, **_):
    """Animated leaderboard, used in place of st.bar_chart."""
    series = data.iloc[:, 0].sort_values(ascending=False)
    top = max(series.max(), 1)
    st.markdown("".join(
        f'<div class="race{" first" if i == 0 and value > 0 else ""}"><b>{esc(name)}</b>'
        f'<div><span style="width:{100 * value / top:.0f}%"></span></div><em>{value:,.0f}</em></div>'
        for i, (name, value) in enumerate(series.items())), unsafe_allow_html=True)


apply()
if not st.session_state.get("themed"):  # rerun once so the theme loads
    st.session_state.themed = True
    st.rerun()


# ---------------------------------------------------------------------------
# AUTH GATE
# ---------------------------------------------------------------------------

if not st.session_state.logged_in:
    login_screen()
    st.stop()

role = st.session_state.role
account = st.session_state.account
user_record = current_user()
is_admin = role == "Admin"
is_organizer = role == "Organizer"
is_player = role == "Player"
can_operate = is_admin or is_organizer
player_record = user_record if is_player else None
all_players = rows(read_json("players.json"))
all_teams = rows(read_json("teams.json"))
registered = registered_teams()
tournament = get_tournament()
tournament_id = tournament.get("tournament_id", "")
current_team_rows = get_current_team_rows()
all_schedules = rows(read_json("schedules.json"))
team_standings, player_standings = aggregate_tournament(tournament_id or None)


# ---------------------------------------------------------------------------
# SIDEBAR NAVIGATION AND ROLE-SCOPED ACCESS
# ---------------------------------------------------------------------------

NAVIGATION = {
    "Admin": [
        "Dashboard", "Organizers", "Players", "Teams", "Tournament",
        "Matches & Scoring", "Standings", "Brackets", "Statistics", "History",
    ],
    "Organizer": [
        "Dashboard", "Players", "Teams", "Tournament",
        "Matches & Scoring", "Standings", "Brackets", "Statistics", "History",
    ],
    "Player": [
        "Dashboard", "My Profile", "Find a Team", "Tournament",
        "Standings", "My Statistics", "History",
    ],
}
menu = NAVIGATION.get(role, ["Dashboard"])
if st.session_state.page not in menu:
    st.session_state.page = "Dashboard"

with st.sidebar:
    st.markdown(
        "<div class='sidebar-brand'><div style='font-size:23px;font-weight:950;'>🏆 PUBG ARENA</div>"
        "<div class='tiny-label'>ESPORTS COMMAND CENTER</div></div>",
        unsafe_allow_html=True,
    )
    avatar = player_record.get("avatar", "🎮") if player_record else ("👑" if is_admin else "🎖️")
    display_name = (
        player_record.get("name", "Player") if player_record
        else user_record.get("name", "Administrator")
    )
    st.markdown(f"### {avatar} {clean(display_name)}")
    st.markdown(
        f"<span class='rank-chip'>{clean(role.upper())} ACCESS</span>",
        unsafe_allow_html=True,
    )
    st.caption(account)
    if st.button("↪  Sign Out", use_container_width=True):
        for key, value in STATE_DEFAULTS.items():
            st.session_state[key] = value
        st.rerun()

    st.markdown("<div class='sidebar-section-label'>WORKSPACE</div>", unsafe_allow_html=True)
    for nav_index, nav_item in enumerate(menu):
        if st.button(
            nav_item,
            key=f"nav_button_{role}_{nav_index}",
            use_container_width=True,
            type="primary" if st.session_state.page == nav_item else "secondary",
        ):
            st.session_state.page = nav_item
            st.rerun()

    st.divider()
    st.caption("PUBG ARENA  •  v3.1")


page = st.session_state.page


# ---------------------------------------------------------------------------
# HISTORY PERSISTENCE HELPER
# ---------------------------------------------------------------------------

def save_history_snapshot(tournament_data, team_data, champion=None):
    if not tournament_data:
        return
    history = rows(read_json("tournament_history.json"))
    tid = tournament_data.get("tournament_id")
    record = next((x for x in history if str(x.get("tournament_id")) == str(tid)), None)
    team_names = [x.get("team_name") for x in team_data]
    if record is None:
        record = {"tournament_id": tid}
        history.append(record)
    record.update({
        "tournament_name": tournament_data.get("name", "PUBG Tournament"),
        "game": "PUBG",
        "registered_teams": team_names,
        "total_teams": len(team_names),
        "winner": champion or record.get("winner"),
        "status": "Completed" if champion else "Ongoing",
        "updated_at": datetime.now().isoformat(timespec="seconds"),
    })
    write_json("tournament_history.json", history)



# ---------------------------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------------------------

if page == "Dashboard":
    if is_player:
        my_ign = player_record.get("user_ingame_name", "") if player_record else ""
        my_team = player_team(my_ign, all_teams)
        my_stat = next(
            (item for item in player_standings
             if str(item.get("player_id", "")).casefold() == my_ign.casefold()),
            {},
        )
        hero(f"Welcome, {display_name}", "Your squad, tournament progress and personal battle statistics.", "PLAYER PROFILE • BATTLE RECORD")
        metric_row([
            ("MY TEAM", (my_team or {}).get("team_name", "Unassigned"), "Squad membership"),
            ("MATCHES PLAYED", my_stat.get("matches", 0), "Completed matches"),
            ("TOTAL KILLS", my_stat.get("kills", 0), "Career tournament kills"),
            ("TOTAL DAMAGE", f"{my_stat.get('damage', 0):,.0f}", "Recorded damage"),
        ])
        st.write("")
        left, right = st.columns([1.3, 1])
        with left:
            st.subheader("🏆 Tournament standings")
            if team_standings:
                st.dataframe(pd.DataFrame([
                    {"Rank": i, "Team": t["team_name"], "Kills": t["kills"],
                     "Placement Pts": t["placement_points"], "Total Pts": t["points"]}
                    for i, t in enumerate(team_standings, 1)
                ]), use_container_width=True, hide_index=True)
            else:
                st.info("No completed match results are available yet.")
        with right:
            st.subheader("🎯 Your performance")
            st.metric("Average kills / match", round(my_stat.get("kills", 0) / max(my_stat.get("matches", 0), 1), 2))
            st.metric("Best kills in one match", my_stat.get("best_kills", 0))
            if my_team:
                st.markdown(f"**{my_team.get('logo', '🛡️')} {my_team.get('team_name')}**")
                st.caption("Captain: " + str(my_team.get("captain", "—")))
    else:
        hero(
            f"Welcome to the Arena, {display_name}",
            "Control your tournaments, squads, match operations and competitive analytics from one place.",
            f"{role.upper()} CONTROL CENTER",
        )
        total_completed = sum(
            1 for match in all_schedules
            if str(match.get("tournament_id")) == str(tournament_id)
            and match.get("status") == "Completed"
        )
        metric_row([
            ("REGISTERED PLAYERS", len(all_players), "Player accounts"),
            ("ACTIVE TEAMS", len(all_teams), "Created squads"),
            ("TOURNAMENT TEAMS", len(registered), "Registered for event"),
            ("COMPLETED MATCHES", total_completed, "Scored matches"),
        ])
        st.write("")
        left, right = st.columns([1.25, 1], gap="large")
        with left:
            with st.container(border=True):
                st.markdown("#### 📊 Tournament points")
                st.caption("Team performance ranked by total tournament points")
                if team_standings:
                    chart = pd.DataFrame([
                        {"Team": t["team_name"], "Points": t["points"]}
                        for t in team_standings
                    ]).set_index("Team")
                    race_bars(chart, use_container_width=True)
                    leader = team_standings[0]
                    st.caption(f"Current leader: {leader['team_name']} · {leader['points']} points")
                else:
                    st.info("The standings chart will appear here once match results are recorded.")
        with right:
            with st.container(border=True):
                st.markdown("#### 🏆 Current tournament")
                if tournament:
                    st.markdown(f"### {clean(tournament.get('name', 'PUBG Tournament'))}")
                    st.caption(
                        f"Tournament ID: {clean(tournament_id)} · "
                        f"{clean(tournament.get('tournament_format', '—'))}"
                    )
                    prize_pool = int(tournament.get("prize_pool", 0) or 0)
                    max_teams = max(1, int(tournament.get("max_teams", 1) or 1))
                    registered_count = len(registered)
                    st.metric("Prize pool", f"Rs. {prize_pool:,}")
                    st.progress(min(registered_count / max_teams, 1.0))
                    st.caption(f"{registered_count} of {max_teams} team slots filled")
                    status = tournament.get("status", "Active")
                    st.markdown(f"**Tournament status:** {clean(status)}")
                else:
                    st.info("The Admin has not created a tournament yet.")
        st.subheader("⚡ Recent matches")
        recent = [
            m for m in all_schedules
            if not tournament_id or str(m.get("tournament_id")) == str(tournament_id)
        ][-5:]
        if recent:
            for match in reversed(recent):
                st.markdown(
                    f"<div class='arena-card'><b>⚔️ {clean(match.get('match_id'))}</b> · "
                    f"{clean(match.get('status'))}<br><span class='arena-muted'>"
                    f"{clean(match.get('match_date'))} · {clean(match.get('match_time'))}</span></div>",
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No match scheduled yet.")


# ---------------------------------------------------------------------------
# ORGANIZER MANAGEMENT — ADMIN ONLY
# ---------------------------------------------------------------------------

elif page == "Organizers":
    page_header("ACCESS CONTROL", "Organizer Management", "Admin can create, activate, deactivate and manage multiple organizers.")
    if not is_admin:
        st.error("This section is available to Admins only.")
        st.stop()

    with st.expander("➕ Create new organizer", expanded=True):
        with st.form("create_organizer_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                org_name = st.text_input("Organizer full name")
                org_username = st.text_input("Organizer username")
                org_email = st.text_input("Organizer email")
            with c2:
                org_password = st.text_input("Temporary password", type="password")
                org_confirm = st.text_input("Confirm password", type="password")
            submit_org = st.form_submit_button("CREATE ORGANIZER", type="primary")
        if submit_org:
            organizers = rows(read_json("organizers.json"))
            if not all([org_name.strip(), org_username.strip(), org_email.strip(), org_password]):
                st.error("Please complete all required fields.")
            elif len(org_password) < 6:
                st.error("Password must be at least 6 characters long.")
            elif org_password != org_confirm:
                st.error("Passwords do not match.")
            elif any(
                str(o.get("username", "")).casefold() == org_username.strip().casefold()
                or str(o.get("email", "")).casefold() == org_email.strip().casefold()
                for o in organizers
            ):
                st.error("This organizer username or email is already in use.")
            else:
                organizers.append({
                    "username": org_username.strip(),
                    "name": org_name.strip(),
                    "email": org_email.strip(),
                    "password": hash_password(org_password),
                    "active": True,
                    "created_at": datetime.now().isoformat(timespec="seconds"),
                })
                write_json("organizers.json", organizers)
                st.success("Organizer account created successfully.")
                st.rerun()

    organizers = rows(read_json("organizers.json"))
    st.subheader("Organizer accounts")
    if organizers:
        st.dataframe(pd.DataFrame([
            {"Name": o.get("name"), "Username": o.get("username"),
             "Email": o.get("email"), "Status": "Active" if o.get("active", True) else "Inactive",
             "Created": o.get("created_at", "—")}
            for o in organizers
        ]), use_container_width=True, hide_index=True)
        for org in organizers:
            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(f"**🎖️ {clean(org.get('name'))}**")
                    st.caption(f"{clean(org.get('username'))} · {clean(org.get('email'))}")
                with col2:
                    st.write("Active" if org.get("active", True) else "Inactive")
                with col3:
                    if st.button(
                        "Deactivate" if org.get("active", True) else "Activate",
                        key=f"toggle_org_{org.get('username')}",
                    ):
                        fresh = rows(read_json("organizers.json"))
                        target = next((x for x in fresh if x.get("username") == org.get("username")), None)
                        if target:
                            target["active"] = not target.get("active", True)
                            write_json("organizers.json", fresh)
                            st.rerun()
    else:
        st.info("No organizers have been added yet.")


# ---------------------------------------------------------------------------
# PLAYER MANAGEMENT
# ---------------------------------------------------------------------------

elif page == "Players":
    page_header("ROSTER CONTROL", "Player Management", "Review player accounts, PUBG IDs, avatars and squad memberships.")
    if not can_operate:
        st.error("Access denied.")
        st.stop()

    search = st.text_input("🔎 Search players", placeholder="Name, email, in-game name or PUBG ID")
    filtered = [
        p for p in all_players
        if search.casefold() in " ".join(
            str(p.get(k, "")) for k in ("name", "email", "user_ingame_name", "game_id")
        ).casefold()
    ]
    metric_row([
        ("TOTAL PLAYERS", len(all_players), "Registered accounts"),
        ("ACTIVE", sum(1 for p in all_players if p.get("active", True)), "Can sign in"),
        ("IN A TEAM", sum(1 for p in all_players if player_team(p.get("user_ingame_name", ""), all_teams)), "Squad members"),
    ])
    if is_admin:
        with st.expander("➕ Add player account"):
            with st.form("admin_player_create"):
                c1, c2 = st.columns(2)
                with c1:
                    p_name = st.text_input("Full name")
                    p_email = st.text_input("Email")
                    p_ign = st.text_input("PUBG in-game name")
                with c2:
                    p_id = st.text_input("PUBG Game ID")
                    p_pass = st.text_input("Temporary password", type="password")
                    avatar_label = st.selectbox("Player avatar", [f"{e} {n}" for e, n in PLAYER_AVATARS])
                save_player = st.form_submit_button("SAVE PLAYER", type="primary")
            if save_player:
                if not all([p_name.strip(), p_email.strip(), p_ign.strip(), p_id.strip(), p_pass]):
                    st.error("Please complete all required fields.")
                elif any(str(p.get("email", "")).casefold() == p_email.strip().casefold()
                         or str(p.get("user_ingame_name", "")).casefold() == p_ign.strip().casefold()
                         for p in all_players):
                    st.error("This email address or in-game name already exists.")
                else:
                    avatar_index = [f"{e} {n}" for e, n in PLAYER_AVATARS].index(avatar_label)
                    emoji, avatar_name = PLAYER_AVATARS[avatar_index]
                    all_players.append({
                        "user_ingame_name": p_ign.strip(), "name": p_name.strip(),
                        "email": p_email.strip(), "password": hash_password(p_pass),
                        "game_name": "PUBG Mobile", "game_id": p_id.strip(),
                        "avatar": emoji, "avatar_name": avatar_name, "active": True,
                    })
                    write_json("players.json", all_players)
                    st.success("Player added successfully.")
                    st.rerun()

    if filtered:
        st.dataframe(pd.DataFrame([
            {"Avatar": p.get("avatar", "🎮"), "Player": p.get("name"),
             "In-game name": p.get("user_ingame_name"), "Email": p.get("email"),
             "PUBG ID": p.get("game_id"), "Team": (player_team(p.get("user_ingame_name", ""), all_teams) or {}).get("team_name", "Unassigned"),
             "Status": "Active" if p.get("active", True) else "Inactive"}
            for p in filtered
        ]), use_container_width=True, hide_index=True)
    else:
        st.info("No players found.")

    if is_admin:
        st.subheader("Player account controls")
        for p in filtered:
            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.write(f"{p.get('avatar', '🎮')} **{p.get('name')}** · {p.get('user_ingame_name')}")
                with col2:
                    st.caption("Active" if p.get("active", True) else "Inactive")
                with col3:
                    if st.button("Toggle status", key=f"player_active_{p.get('user_ingame_name')}"):
                        fresh = rows(read_json("players.json"))
                        target = player_by_ign(p.get("user_ingame_name"), fresh)
                        if target:
                            target["active"] = not target.get("active", True)
                            write_json("players.json", fresh)
                            st.rerun()


# ---------------------------------------------------------------------------
# TEAM MANAGEMENT AND PLAYER JOIN REQUESTS
# ---------------------------------------------------------------------------

elif page in ("Teams", "Find a Team"):
    page_header("SQUAD HQ", "Find a Team" if is_player else "Team Management",
                "Build your four-player squad, choose an emblem and manage membership.")
    if is_player:
        ign = player_record.get("user_ingame_name", "")
        own_team = player_team(ign, all_teams)
        if own_team:
            st.markdown(
                f"<div class='arena-card'><span class='logo-orb'>{clean(own_team.get('logo','🛡️'))}</span>"
                f"<h2>{clean(own_team.get('team_name'))}</h2>"
                f"<p class='arena-muted'>Captain: {clean(own_team.get('captain'))}</p></div>",
                unsafe_allow_html=True,
            )
            st.subheader("Your squad roster")
            cols = st.columns(4)
            for i, member_ign in enumerate(rows(own_team.get("players"))):
                p = player_by_ign(member_ign, all_players) or {}
                with cols[i % 4]:
                    st.markdown(f"<div class='arena-card'><div class='logo-orb'>{clean(p.get('avatar','🎮'))}</div><b>{clean(p.get('name', member_ign))}</b><br><span class='arena-muted'>{clean(member_ign)}</span><br><small>{'👑 Captain' if member_ign == own_team.get('captain') else 'Squad member'}</small></div>", unsafe_allow_html=True)
        else:
            st.info("You are not currently a member of a team. Send a join request to one of the available teams below.")
            for team in all_teams:
                members = rows(team.get("players"))
                if len(members) >= 4:
                    continue
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(f"**{team.get('logo','🛡️')} {team.get('team_name')}**")
                    st.caption(f"Captain: {team.get('captain')} · {len(members)}/4 players")
                with col2:
                    st.caption("Available" if len(members) < 4 else "Full")
                with col3:
                    requests = rows(read_json("team_requests.json"))
                    already = any(r.get("player_ign") == ign and r.get("team_id") == team.get("team_id") and r.get("status") == "Pending" for r in requests)
                    if st.button("Requested" if already else "Request join", disabled=already, key=f"request_{team.get('team_id')}"):
                        requests.append({
                            "request_id": secrets.token_hex(5), "team_id": team.get("team_id"),
                            "team_name": team.get("team_name"), "player_ign": ign,
                            "status": "Pending", "created_at": datetime.now().isoformat(timespec="seconds"),
                        })
                        write_json("team_requests.json", requests)
                        st.success("Your join request has been sent to the team captain/Admin.")
                        st.rerun()
        st.subheader("My team requests")
        my_requests = [r for r in rows(read_json("team_requests.json")) if r.get("player_ign") == ign]
        if my_requests:
            st.dataframe(pd.DataFrame(my_requests), use_container_width=True, hide_index=True)
    else:
        if can_operate:
            with st.expander("➕ Create a team", expanded=False):
                available = [
                    p.get("user_ingame_name") for p in all_players
                    if p.get("user_ingame_name") and not player_team(p.get("user_ingame_name"), all_teams)
                ]
                with st.form("team_create_form"):
                    team_name = st.text_input("Team name")
                    captain = st.selectbox("Team captain", available) if available else None
                    team_logo_label = st.selectbox("Choose team emblem", [f"{e}  {n}" for e, n in TEAM_LOGOS])
                    members = st.multiselect("Squad players (captain included)", available,
                                             default=[captain] if captain else [])
                    create_team = st.form_submit_button("CREATE SQUAD", type="primary", disabled=not bool(available))
                if create_team:
                    if not team_name.strip() or not captain or captain not in members:
                        st.error("Team name and captain are required. Please include the captain in the squad.")
                    elif len(members) > 4:
                        st.error("A PUBG squad can have a maximum of 4 players.")
                    elif len(members) > 4:
                        st.error("A PUBG squad can have a maximum of 4 players.")
                    elif any(t.get("team_name", "").casefold() == team_name.strip().casefold() for t in all_teams):
                        st.error("Team name already exists.")
                    else:
                        logo_index = [f"{e}  {n}" for e, n in TEAM_LOGOS].index(team_logo_label)
                        logo, logo_name = TEAM_LOGOS[logo_index]
                        tid = new_id("T", all_teams)
                        record = {"team_id": tid, "team_name": team_name.strip(),
                                  "captain": captain, "players": members,
                                  "logo": logo, "logo_name": logo_name,
                                  "created_at": datetime.now().isoformat(timespec="seconds")}
                        if Team is not None:
                            captain_obj = player_object(player_by_ign(captain, all_players))
                            team_obj = Team(tid, team_name.strip(), captain_obj)
                            for member in members:
                                if member != captain:
                                    team_obj.add_player(player_object(player_by_ign(member, all_players)))
                            record["players"] = [x.get_user_id() for x in team_obj.get_players()]
                        all_teams.append(record)
                        write_json("teams.json", all_teams)
                        st.success("Team created successfully.")
                        st.rerun()

        st.subheader("Team join requests")
        requests = rows(read_json("team_requests.json"))
        pending = [r for r in requests if r.get("status") == "Pending"]
        if pending:
            for req in pending:
                team = team_by_id(req.get("team_id"), all_teams)
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.write(f"**{req.get('player_ign')}** wants to join **{req.get('team_name')}**")
                with col2:
                    if st.button("Approve", key=f"approve_req_{req.get('request_id')}"):
                        fresh_teams = rows(read_json("teams.json"))
                        fresh_players = rows(read_json("players.json"))
                        fresh_requests = rows(read_json("team_requests.json"))
                        target_team = team_by_id(req.get("team_id"), fresh_teams)
                        target_request = next((r for r in fresh_requests if r.get("request_id") == req.get("request_id")), None)
                        already = player_team(req.get("player_ign"), fresh_teams)
                        if not target_team or len(rows(target_team.get("players"))) >= 4 or already:
                            st.error("The request cannot be approved because the team is full or the player is already on a team.")
                        elif target_request:
                            target_team["players"].append(req.get("player_ign"))
                            target_request["status"] = "Approved"
                            write_json("teams.json", fresh_teams)
                            write_json("team_requests.json", fresh_requests)
                            st.success("Player added to the team successfully.")
                            st.rerun()
                with col3:
                    if st.button("Reject", key=f"reject_req_{req.get('request_id')}"):
                        fresh = rows(read_json("team_requests.json"))
                        target = next((r for r in fresh if r.get("request_id") == req.get("request_id")), None)
                        if target:
                            target["status"] = "Rejected"
                            write_json("team_requests.json", fresh)
                            st.rerun()
        else:
            st.caption("No pending join requests.")

        st.subheader("Registered squads")
        if all_teams:
            for team in all_teams:
                with st.container(border=True):
                    top, action = st.columns([4, 1])
                    with top:
                        st.markdown(f"<span class='logo-orb'>{clean(team.get('logo','🛡️'))}</span> **{clean(team.get('team_name'))}**", unsafe_allow_html=True)
                        st.caption(f"Captain: {team.get('captain')} · {len(rows(team.get('players')))}/4 members")
                    with action:
                        st.write("Registered" if str(team.get("team_id")) in {str(t.get("team_id")) for t in registered} else "Not in event")
                    member_cols = st.columns(4)
                    for idx in range(4):
                        with member_cols[idx]:
                            if idx < len(rows(team.get("players"))):
                                ign = team["players"][idx]
                                p = player_by_ign(ign, all_players) or {}
                                st.write(f"{p.get('avatar','🎮')} **{ign}**")
                                st.caption(f"PUBG ID: {p.get('game_id','—')}")
                            else:
                                st.caption("Empty slot")
                    if is_admin:
                        with st.expander(f"Edit {team.get('team_name')}"):
                            options = rows(team.get("players"))
                            if options:
                                new_captain = st.selectbox("Captain", options, index=options.index(team.get("captain")) if team.get("captain") in options else 0, key=f"captain_{team.get('team_id')}")
                            else:
                                new_captain = None
                            logo_option = st.selectbox("Team emblem", [f"{e} {n}" for e, n in TEAM_LOGOS],
                                index=next((i for i,(e,n) in enumerate(TEAM_LOGOS) if e == team.get("logo")), 0),
                                key=f"logo_{team.get('team_id')}")
                            available_to_add = [p.get("user_ingame_name") for p in all_players
                                                if p.get("user_ingame_name") and not player_team(p.get("user_ingame_name"), all_teams)]
                            add_member = st.selectbox("Add player to squad", [""] + available_to_add, key=f"team_add_{team.get('team_id')}")
                            remove_member = st.selectbox("Remove player", [""] + options, key=f"team_remove_{team.get('team_id')}")
                            save_col, add_col, remove_col = st.columns(3)
                            with save_col:
                                save_settings = st.button("Save settings", key=f"save_team_{team.get('team_id')}")
                            with add_col:
                                add_clicked = st.button("Add player", key=f"add_team_member_{team.get('team_id')}")
                            with remove_col:
                                remove_clicked = st.button("Remove player", key=f"remove_team_member_{team.get('team_id')}")
                            if save_settings:
                                fresh = rows(read_json("teams.json"))
                                target = team_by_id(team.get("team_id"), fresh)
                                if target:
                                    if new_captain:
                                        target["captain"] = new_captain
                                    li = [f"{e} {n}" for e, n in TEAM_LOGOS].index(logo_option)
                                    target["logo"], target["logo_name"] = TEAM_LOGOS[li]
                                    write_json("teams.json", fresh)
                                    st.rerun()
                            if add_clicked:
                                fresh = rows(read_json("teams.json"))
                                target = team_by_id(team.get("team_id"), fresh)
                                if target and add_member and len(rows(target.get("players"))) < 4:
                                    target["players"].append(add_member)
                                    write_json("teams.json", fresh)
                                    st.success("Player added to the squad successfully.")
                                    st.rerun()
                                else:
                                    st.error("Select a player and make sure the squad has fewer than 4 members.")
                            if remove_clicked:
                                fresh = rows(read_json("teams.json"))
                                target = team_by_id(team.get("team_id"), fresh)
                                if target and remove_member:
                                    target["players"] = [x for x in rows(target.get("players")) if x != remove_member]
                                    if target.get("captain") == remove_member:
                                        target["captain"] = target["players"][0] if target["players"] else ""
                                    write_json("teams.json", fresh)
                                    st.success("Player removed from the squad successfully.")
                                    st.rerun()
        else:
            st.info("No teams have been created yet.")


# ---------------------------------------------------------------------------
# TOURNAMENT MANAGEMENT
# ---------------------------------------------------------------------------

elif page == "Tournament":
    page_header("EVENT CONTROL", "Tournament Center", "Create an event, register squads and monitor tournament capacity.")
    if is_admin:
        with st.expander("⚙️ Create / update tournament", expanded=not bool(tournament)):
            with st.form("tournament_form"):
                c1, c2 = st.columns(2)
                with c1:
                    tid = st.text_input("Tournament ID", value=tournament.get("tournament_id", "PUBG-001"))
                    name = st.text_input("Tournament name", value=tournament.get("name", ""))
                    tournament_date = st.date_input("Tournament date", value=date.today())
                with c2:
                    max_teams = st.number_input("Maximum teams", min_value=2, max_value=128,
                                                value=int(tournament.get("max_teams", 16)))
                    prize_pool = st.number_input("Prize pool (Rs.)", min_value=0, step=1000,
                                                 value=int(tournament.get("prize_pool", 0)))
                    fmt = st.selectbox("Tournament format", ["Battle Royale Points", "Single Elimination", "Round Robin"],
                                       index=["Battle Royale Points", "Single Elimination", "Round Robin"].index(
                                           tournament.get("tournament_format", "Battle Royale Points")
                                           if tournament.get("tournament_format") in ["Battle Royale Points", "Single Elimination", "Round Robin"]
                                           else "Battle Royale Points"))
                save_tournament = st.form_submit_button("SAVE TOURNAMENT", type="primary")
            if save_tournament:
                if not tid.strip() or not name.strip():
                    st.error("Tournament ID and name are required.")
                elif PUBGTournament is not None and fmt != "Battle Royale Points":
                    try:
                        PUBGTournament(tid.strip(), name.strip(), int(max_teams),
                                       tournament_date.strftime("%d-%m-%Y"), float(prize_pool),
                                       "Single Elimination" if fmt == "Single Elimination" else "Round Robin")
                    except Exception as exc:
                        st.error(str(exc))
                        st.stop()
                write_json("tournament_details.json", {
                    "tournament_id": tid.strip(), "name": name.strip(), "game": "PUBG",
                    "max_teams": int(max_teams), "tournament_date": tournament_date.strftime("%d-%m-%Y"),
                    "prize_pool": int(prize_pool), "tournament_format": fmt,
                    "status": "Upcoming",
                })
                st.success("Tournament saved successfully.")
                st.rerun()

    if not tournament:
        st.info("The Admin must create a tournament first.")
    else:
        max_count = max(1, int(tournament.get("max_teams", 1)))
        metric_row([
            ("TOURNAMENT", tournament.get("name", "PUBG")),
            ("REGISTERED SQUADS", len(registered)),
            ("OPEN SLOTS", max(0, max_count - len(registered))),
            ("PRIZE POOL", f"Rs. {int(tournament.get('prize_pool', 0)):,}"),
        ])
        st.progress(min(len(registered) / max_count, 1.0))
        st.caption(f"{tournament.get('tournament_date')} · {tournament.get('tournament_format')} · PUBG Mobile")
        st.subheader("Registered teams")
        if registered:
            st.dataframe(pd.DataFrame([
                {"Logo": t.get("logo", "🛡️"), "Team ID": t.get("team_id"),
                 "Team": t.get("team_name"), "Captain": t.get("captain"),
                 "Players": ", ".join(rows(t.get("players")))}
                for t in registered
            ]), use_container_width=True, hide_index=True)
        else:
            st.info("No teams have registered for this tournament yet.")
        if can_operate:
            with st.expander("➕ Register an existing team"):
                registered_ids = {str(t.get("team_id")) for t in registered}
                eligible = [t for t in all_teams if str(t.get("team_id")) not in registered_ids]
                eligible = [t for t in eligible if len(rows(t.get("players"))) >= 1]
                choice = st.selectbox(
                    "Select squad",
                    eligible,
                    format_func=lambda x: f"{x.get('logo','🛡️')} {x.get('team_name')}",
                    disabled=not eligible,
                )
                if st.button("REGISTER SQUAD", type="primary", disabled=not eligible):
                    if len(registered) >= max_count:
                        st.error("The tournament is full.")
                    else:
                        if PUBGTournament is not None and Registration is not None:
                            try:
                                obj = PUBGTournament(
                                    str(tournament["tournament_id"]), tournament["name"],
                                    max_count, tournament.get("tournament_date", ""),
                                    float(tournament.get("prize_pool", 0)),
                                    tournament.get("tournament_format", "Single Elimination")
                                    if tournament.get("tournament_format") in ["Single Elimination", "Round Robin"]
                                    else "Round Robin",
                                )
                                for old in registered:
                                    built = make_team_object(old, all_players)
                                    if built:
                                        obj.add_team(built)
                                built = make_team_object(choice, all_players)
                                registration = Registration(f"REG-{len(registered)+1:03d}", built, obj)
                                registration.register_team()
                                if registration.get_status() != "Approved":
                                    st.error("OOP Registration class ne registration reject kar di.")
                                    st.stop()
                            except Exception as exc:
                                st.error(f"Registration issue: {exc}")
                                st.stop()
                        registered.append(choice)
                        write_json("tournament.json", registered)
                        st.success("Squad registered for the tournament successfully.")
                        st.rerun()


# ---------------------------------------------------------------------------
# MATCH SCHEDULING + PUBG BATTLE ROYALE SCORING
# ---------------------------------------------------------------------------

elif page == "Matches & Scoring":
    page_header("MATCH OPERATIONS", "Match Center & Scoring", "Create a match, enter player kills/damage and calculate PUBG placement points automatically.")
    if not tournament:
        st.info("Please ask the Admin to create a tournament first.")
    else:
        event_teams = registered
        if can_operate:
            with st.expander("➕ Schedule a Battle Royale match", expanded=False):
                with st.form("battle_royale_schedule_form"):
                    match_date = st.date_input("Match date", value=date.today())
                    match_time = st.time_input("Match time", value=time(20, 0))
                    default_names = [t.get("team_name") for t in event_teams]
                    participating = st.multiselect("Participating teams", default_names, default=default_names)
                    schedule = st.form_submit_button("CREATE MATCH", type="primary", disabled=len(default_names) < 2)
                if schedule:
                    if len(participating) < 2:
                        st.error("Select at least 2 teams for a Battle Royale match.")
                    else:
                        fresh = rows(read_json("schedules.json"))
                        match_id = new_id("M", fresh)
                        selected_teams = [t for t in event_teams if t.get("team_name") in participating]
                        fresh.append({
                            "match_id": match_id,
                            "tournament_id": tournament_id,
                            "match_type": "Battle Royale",
                            "teams": [t.get("team_name") for t in selected_teams],
                            "team_ids": [str(t.get("team_id")) for t in selected_teams],
                            "team1": selected_teams[0].get("team_name"),
                            "team2": selected_teams[1].get("team_name"),
                            "match_date": match_date.strftime("%d-%m-%Y"),
                            "match_time": match_time.strftime("%H:%M"),
                            "status": "Scheduled",
                            "team_results": {},
                            "player_performances": {},
                        })
                        write_json("schedules.json", fresh)
                        st.success(f"{match_id} created successfully.")
                        st.rerun()

        event_matches = [
            m for m in rows(read_json("schedules.json"))
            if str(m.get("tournament_id")) == str(tournament_id)
        ]
        if not event_matches:
            st.info("No matches have been scheduled yet.")
        else:
            for match in event_matches:
                with st.container(border=True):
                    header, status_col = st.columns([4, 1])
                    with header:
                        st.markdown(f"### ⚔️ {match.get('match_id')} · {match.get('match_type', 'Match')}")
                        st.caption(f"{match.get('match_date')} · {match.get('match_time')} · {len(match.get('teams', [])) or 2} squads")
                    with status_col:
                        st.markdown(f"**{match.get('status', 'Scheduled')}**")
                    match_teams = [
                        team_by_id(tid, all_teams)
                        for tid in match.get("team_ids", [])
                    ]
                    match_teams = [t for t in match_teams if t]
                    if not match_teams:
                        names = match.get("teams", [match.get("team1"), match.get("team2")])
                        match_teams = [t for t in event_teams if t.get("team_name") in names]
                    results = current_match_results(match)
                    if results:
                        result_rows = []
                        for tid, result in results.items():
                            result_rows.append({
                                "Team": result.get("team_name"),
                                "Position": result.get("position"),
                                "Kills": result.get("total_kills"),
                                "Placement Pts": result.get("placement_points"),
                                "Kill Pts": result.get("kill_points"),
                                "Total Pts": result.get("total_points"),
                            })
                        st.dataframe(pd.DataFrame(result_rows).sort_values("Position"), use_container_width=True, hide_index=True)
                    if can_operate:
                        with st.expander(f"📝 Enter / edit results — {match.get('match_id')}"):
                            saved_performances = match.get("player_performances", {})
                            saved_positions = {
                                str(tid): int(result.get("position", 0) or 0)
                                for tid, result in results.items()
                            }
                            with st.form(f"score_form_{match.get('match_id')}"):
                                st.markdown("**Placement scoring:** 1st=10 · 2nd=6 · 3rd=5 · 4th=4 · 5th=3 · 6th=2 · 7th=1 · 8th=1 · 9th+=0")
                                st.caption("Enter each player’s kills and damage. Team kills and total points will be calculated automatically.")
                                positions = {}
                                performances = {}
                                for team in match_teams:
                                    tid = str(team.get("team_id"))
                                    with st.container(border=True):
                                        st.markdown(f"### {team.get('logo','🛡️')} {team.get('team_name')}")
                                        position_options = list(range(1, len(match_teams) + 1))
                                        old_position = saved_positions.get(tid, 0)
                                        pos_index = position_options.index(old_position) if old_position in position_options else 0
                                        position = st.selectbox(
                                            "Team placement", position_options,
                                            index=pos_index,
                                            format_func=lambda x: f"{x}{'st' if x == 1 else 'nd' if x == 2 else 'rd' if x == 3 else 'th'} place — {placement_points(x)} points",
                                            key=f"position_{match.get('match_id')}_{tid}",
                                        )
                                        positions[tid] = position
                                        member_names = rows(team.get("players"))
                                        for ign in member_names:
                                            p = player_by_ign(ign, all_players) or {}
                                            previous = saved_performances.get(ign, {})
                                            c1, c2, c3 = st.columns([2, 1, 1])
                                            with c1:
                                                st.write(f"{p.get('avatar','🎮')} **{ign}**")
                                            with c2:
                                                kills = st.number_input(
                                                    "Kills", min_value=0, step=1,
                                                    value=int(previous.get("kills", 0)),
                                                    key=f"kills_{match.get('match_id')}_{ign}",
                                                )
                                            with c3:
                                                damage = st.number_input(
                                                    "Damage", min_value=0.0, step=10.0,
                                                    value=float(previous.get("damage", 0)),
                                                    key=f"damage_{match.get('match_id')}_{ign}",
                                                )
                                            performances[ign] = {
                                                "kills": int(kills), "damage": float(damage),
                                                "team_id": tid, "team_name": team.get("team_name"),
                                            }
                                new_status = st.selectbox(
                                    "Match status", ["Scheduled", "Live", "Completed"],
                                    index=["Scheduled", "Live", "Completed"].index(match.get("status", "Scheduled"))
                                    if match.get("status") in ["Scheduled", "Live", "Completed"] else 0,
                                    key=f"match_status_{match.get('match_id')}",
                                )
                                save_result = st.form_submit_button("SAVE MATCH RESULTS", type="primary")
                            if save_result:
                                # Enforce unique placement positions.
                                if len(set(positions.values())) != len(positions):
                                    st.error("Each team must have a unique placement.")
                                elif new_status == "Completed" and any(pos < 1 for pos in positions.values()):
                                    st.error("Select a placement for every team before completing the match.")
                                else:
                                    ok, message = save_match_result(
                                        match.get("match_id"), new_status,
                                        positions, performances, match_teams,
                                    )
                                    if ok:
                                        st.success(message)
                                        st.rerun()
                                    else:
                                        st.error(message)
                    if is_admin and st.button("Delete match", key=f"delete_match_{match.get('match_id')}"):
                        fresh = rows(read_json("schedules.json"))
                        fresh = [m for m in fresh if m.get("match_id") != match.get("match_id")]
                        write_json("schedules.json", fresh)
                        st.rerun()


# ---------------------------------------------------------------------------
# TEAM STANDINGS
# ---------------------------------------------------------------------------

elif page == "Standings":
    page_header("LEADERBOARD", "Tournament Standings", "Overall squad ranking from all completed matches.")
    if not tournament:
        st.info("No tournament has been created yet.")
    else:
        st.markdown("**Scoring rules:** 1 kill = 1 point · Chicken Dinner = 10 · 2nd = 6 · 3rd = 5 · 4th = 4 · 5th = 3 · 6th = 2 · 7th/8th = 1 · 9th onwards = 0.")
        if team_standings:
            view = []
            for index, team in enumerate(team_standings, 1):
                view.append({
                    "Rank": "🥇" if index == 1 else "🥈" if index == 2 else "🥉" if index == 3 else index,
                    "Emblem": team.get("logo", "🛡️"),
                    "Team": team.get("team_name"),
                    "Matches": team.get("matches"),
                    "Wins": team.get("wins"),
                    "Kills": team.get("kills"),
                    "Kill Points": team.get("kill_points"),
                    "Placement Points": team.get("placement_points"),
                    "TOTAL POINTS": team.get("points"),
                })
            st.dataframe(pd.DataFrame(view), use_container_width=True, hide_index=True)
            chart = pd.DataFrame([
                {"Team": t["team_name"], "Total points": t["points"]}
                for t in team_standings
            ]).set_index("Team")
            st.subheader("📈 Points comparison")
            race_bars(chart)
        else:
            st.info("Standings will update automatically when completed match results are entered.")


# ---------------------------------------------------------------------------
# BRACKETS
# ---------------------------------------------------------------------------

elif page == "Brackets":
    page_header("KNOCKOUT CONTROL", "Tournament Brackets", "Generate knockout rounds and record match winners.")
    if not tournament:
        st.info("Please create a tournament first.")
    elif tournament.get("tournament_format") == "Battle Royale Points":
        st.info("In Battle Royale Points format, the overall champion is determined by total points in the standings. Brackets are optional.")
        if team_standings:
            st.success(f"Current leader: {team_standings[0]['team_name']} · {team_standings[0]['points']} points")
    else:
        bracket_rows = rows(read_json("brackets.json"))
        bracket = next((b for b in bracket_rows if str(b.get("tournament_id")) == str(tournament_id)), None)
        if can_operate:
            c1, c2 = st.columns(2)
            with c1:
                if st.button("CREATE BRACKET", disabled=bool(bracket)):
                    teams_names = [t.get("team_name") for t in registered]
                    if len(teams_names) >= 2:
                        bracket_rows.append({"tournament_id": tournament_id, "teams": teams_names,
                                             "rounds": [], "status": "Created"})
                        write_json("brackets.json", bracket_rows)
                        st.rerun()
                    else:
                        st.error("At least 2 registered teams are required.")
            with c2:
                if st.button("GENERATE FIRST ROUND", disabled=not bracket or bool(bracket.get("rounds"))):
                    fresh_brackets = rows(read_json("brackets.json"))
                    current = next(b for b in fresh_brackets if str(b.get("tournament_id")) == str(tournament_id))
                    names = current["teams"]
                    first = []
                    for i in range(0, len(names), 2):
                        first.append({
                            "match_number": i // 2 + 1, "team1": names[i],
                            "team2": names[i+1] if i+1 < len(names) else None,
                            "winner": names[i] if i+1 >= len(names) else None,
                            "status": "Bye" if i+1 >= len(names) else "Upcoming",
                        })
                    current["rounds"] = [first]
                    current["status"] = "In Progress"
                    write_json("brackets.json", fresh_brackets)
                    st.rerun()
        bracket_rows = rows(read_json("brackets.json"))
        bracket = next((b for b in bracket_rows if str(b.get("tournament_id")) == str(tournament_id)), None)
        if bracket:
            for round_index, round_matches in enumerate(bracket.get("rounds", []), 1):
                st.subheader(f"Round {round_index}")
                for item in round_matches:
                    with st.container(border=True):
                        st.write(f"**{item.get('team1')}** vs **{item.get('team2') or 'BYE'}**")
                        st.caption(f"Winner: {item.get('winner') or 'Pending'}")
                        if can_operate and item.get("status") not in ("Bye", "Completed"):
                            options = [x for x in [item.get("team1"), item.get("team2")] if x]
                            winner = st.selectbox("Winner", options, key=f"bracket_winner_{round_index}_{item.get('match_number')}")
                            if st.button("Confirm winner", key=f"bracket_confirm_{round_index}_{item.get('match_number')}"):
                                fresh = rows(read_json("brackets.json"))
                                b = next(x for x in fresh if str(x.get("tournament_id")) == str(tournament_id))
                                m = next(x for x in b["rounds"][-1] if x["match_number"] == item["match_number"])
                                m.update(winner=winner, status="Completed")
                                write_json("brackets.json", fresh)
                                st.rerun()
            if can_operate and bracket.get("rounds"):
                if st.button("GENERATE NEXT ROUND", disabled=bracket.get("status") == "Completed"):
                    fresh = rows(read_json("brackets.json"))
                    b = next(x for x in fresh if str(x.get("tournament_id")) == str(tournament_id))
                    previous = b["rounds"][-1]
                    if any(not m.get("winner") for m in previous):
                        st.error("Please select all winners from the current round first.")
                    else:
                        winners = [m["winner"] for m in previous]
                        if len(winners) == 1:
                            b["status"] = "Completed"
                        else:
                            nxt = []
                            for i in range(0, len(winners), 2):
                                nxt.append({
                                    "match_number": i // 2 + 1,
                                    "team1": winners[i],
                                    "team2": winners[i+1] if i+1 < len(winners) else None,
                                    "winner": winners[i] if i+1 >= len(winners) else None,
                                    "status": "Bye" if i+1 >= len(winners) else "Upcoming",
                                })
                            b["rounds"].append(nxt)
                        write_json("brackets.json", fresh)
                        st.rerun()
            if bracket.get("status") == "Completed":
                champion = bracket.get("rounds", [[]])[-1][0].get("winner")
                st.success(f"🏆 Champion: {champion}")
                if can_operate and st.button("SAVE CHAMPION TO HISTORY"):
                    winners = rows(read_json("winners.json"))
                    if not any(w.get("tournament_id") == tournament_id for w in winners):
                        winners.append({"tournament_id": tournament_id, "winner": champion})
                        write_json("winners.json", winners)
                    save_history_snapshot(tournament, registered, champion)
                    st.rerun()


# ---------------------------------------------------------------------------
# PLAYER STATISTICS / MY STATISTICS
# ---------------------------------------------------------------------------

elif page in ("Statistics", "My Statistics"):
    page_header("PERFORMANCE LAB", "My Statistics" if is_player else "Player Statistics",
                "Kills, damage, average kills and match-by-match performance.")
    _, player_stats = aggregate_tournament(tournament_id or None)
    if is_player:
        ign = player_record.get("user_ingame_name", "")
        player_stats = [p for p in player_stats if str(p.get("player_id", "")).casefold() == ign.casefold()]
    if player_stats:
        st.dataframe(pd.DataFrame([
            {"Player": p.get("player_name"), "IGN": p.get("player_id"),
             "Team": p.get("team_name"), "Matches": p.get("matches"),
             "Kills": p.get("kills"), "Avg Kills": round(p.get("kills", 0) / max(p.get("matches", 0), 1), 2),
             "Damage": round(p.get("damage", 0), 1), "Best Kills": p.get("best_kills")}
            for p in player_stats
        ]), use_container_width=True, hide_index=True)
        if not is_player:
            left, right = st.columns(2)
            with left:
                st.subheader("🎯 Kills leaderboard")
                race_bars(pd.DataFrame([
                    {"Player": p["player_name"], "Kills": p["kills"]} for p in player_stats
                ]).set_index("Player"))
            with right:
                st.subheader("💥 Damage leaderboard")
                race_bars(pd.DataFrame([
                    {"Player": p["player_name"], "Damage": p["damage"]} for p in player_stats
                ]).set_index("Player"))
        if is_player and player_stats:
            p = player_stats[0]
            metric_row([
                ("TOTAL KILLS", p["kills"]),
                ("TOTAL DAMAGE", f"{p['damage']:,.0f}"),
                ("MATCHES", p["matches"]),
                ("BEST KILLS", p["best_kills"]),
            ])
    else:
        st.info("No completed match performances have been recorded yet.")


# ---------------------------------------------------------------------------
# HISTORY
# ---------------------------------------------------------------------------

elif page == "History":
    page_header("HALL OF FAME", "Tournament History", "Past tournaments, champions and final squad records.")
    history = rows(read_json("tournament_history.json"))
    if can_operate and tournament:
        if st.button("SAVE / UPDATE CURRENT TOURNAMENT HISTORY"):
            champion = team_standings[0]["team_name"] if team_standings else None
            save_history_snapshot(tournament, registered, champion)
            st.success("Tournament history updated successfully.")
            st.rerun()
    winners = rows(read_json("winners.json"))
    if history:
        for record in reversed(history):
            winner = record.get("winner") or next(
                (w.get("winner") for w in winners if w.get("tournament_id") == record.get("tournament_id")),
                None,
            )
            with st.container(border=True):
                st.markdown(f"### 🏆 {clean(record.get('tournament_name', 'Tournament'))}")
                st.caption(f"{clean(record.get('tournament_id'))} · {clean(record.get('game', 'PUBG'))}")
                c1, c2, c3 = st.columns(3)
                c1.metric("Teams", record.get("total_teams", 0))
                c2.metric("Status", record.get("status", "—"))
                c3.metric("Champion", winner or "Pending")
                st.write("Registered teams: " + ", ".join(rows(record.get("registered_teams"))))
    else:
        st.info("There are no history records yet. An Organizer or Admin can save the current tournament.")


# ---------------------------------------------------------------------------
# PLAYER PROFILE
# ---------------------------------------------------------------------------

elif page == "My Profile":
    page_header("PLAYER ACCOUNT", "My PUBG Profile", "Update your identity and choose your gaming avatar.")
    if not player_record:
        st.error("Unable to load the player account.")
    else:
        st.markdown(
            f"<div class='arena-card'><span class='logo-orb'>{clean(player_record.get('avatar','🎮'))}</span>"
            f"<h2>{clean(player_record.get('name'))}</h2>"
            f"<span class='arena-muted'>{clean(player_record.get('user_ingame_name'))}</span></div>",
            unsafe_allow_html=True,
        )
        with st.form("profile_update_form"):
            name = st.text_input("Full name", value=player_record.get("name", ""))
            game_id = st.text_input("PUBG Game ID", value=str(player_record.get("game_id", "")))
            avatar_labels = [f"{e}  {n}" for e, n in PLAYER_AVATARS]
            current_avatar = player_record.get("avatar", PLAYER_AVATARS[0][0])
            avatar_index = next((i for i, (e, _) in enumerate(PLAYER_AVATARS) if e == current_avatar), 0)
            avatar_choice = st.selectbox("Select player avatar", avatar_labels, index=avatar_index)
            save_profile = st.form_submit_button("SAVE PROFILE", type="primary")
        if save_profile:
            fresh = rows(read_json("players.json"))
            target = next((p for p in fresh if p.get("email", "").casefold() == player_record.get("email", "").casefold()), None)
            if target:
                idx = avatar_labels.index(avatar_choice)
                target["name"] = name.strip()
                target["game_id"] = game_id.strip()
                target["avatar"], target["avatar_name"] = PLAYER_AVATARS[idx]
                write_json("players.json", fresh)
                st.success("Profile updated successfully.")
                st.rerun()
        st.write(f"**Email:** {player_record.get('email')}")
        st.write(f"**Game:** {player_record.get('game_name', 'PUBG Mobile')}")
        team = player_team(player_record.get("user_ingame_name"), all_teams)
        st.write(f"**Team:** {(team or {}).get('team_name', 'Not assigned')}")
