# app.py
import os
import json
import random
import streamlit as st
from groq import Groq

st.set_page_config(
    page_title="Business Simulator 2026",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --- RETRO PIXEL CSS & STYLING ---
st.markdown("""
<style>
@import url('https://googleapis.com');

html, body, [class*="css"] {
    background-color: #121621 !important;
    color: #f0f4f8 !important;
    font-family: 'VT323', monospace !important;
    font-size: 20px !important;
}
h1, h2, h3, .pixel-title {
    font-family: 'Press Start 2P', monospace !important;
    color: #f5c542 !important;
    text-shadow: 3px 3px 0px #000000;
    line-height: 1.5 !important;
}
.stButton > button {
    font-family: 'Press Start 2P', monospace !important;
    font-size: 12px !important;
    background-color: #2563eb !important;
    color: #ffffff !important;
    border: 3px solid #93c5fd !important;
    border-radius: 0px !important;
    box-shadow: 4px 4px 0px #000000 !important;
    padding: 10px 14px !important;
    transition: transform 0.05s;
}
.stButton > button:hover {
    background-color: #1d4ed8 !important;
    transform: translate(2px, 2px);
    box-shadow: 2px 2px 0px #000000 !important;
}
div[data-testid="stMetric"] {
    background-color: #1c2230 !important;
    border: 3px solid #4a5672 !important;
    padding: 10px 14px !important;
    box-shadow: 4px 4px 0px #000000 !important;
}
div[data-testid="stMetricValue"] {
    font-family: 'Press Start 2P', monospace !important;
    font-size: 16px !important;
    color: #48c774 !important;
}
.pixel-card {
    background-color: #1c2230;
    border: 3px solid #4a5672;
    padding: 16px;
    margin-bottom: 14px;
    box-shadow: 5px 5px 0px #000000;
}
.ticker-bar {
    background-color: #0b0e14;
    border: 3px solid #f5c542;
    padding: 10px 14px;
    font-family: 'Press Start 2P', monospace;
    font-size: 11px;
    color: #f5c542;
    margin-bottom: 16px;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'Press Start 2P', monospace !important;
    font-size: 11px !important;
    background-color: #1c2230 !important;
    border: 2px solid #4a5672 !important;
    color: #f0f4f8 !important;
    padding: 10px 14px !important;
}
.stTabs [aria-selected="true"] {
    background-color: #f5c542 !important;
    color: #121621 !important;
    border-color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)

# --- GROQ CLIENT LOADER ---
def get_groq_client():
    key = ""
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        pass
    if not key:
        key = os.environ.get("GROQ_API_KEY", "")
    return Groq(api_key=key.strip()) if key.strip() else None

# --- PIXEL AVATAR SVG GENERATOR ---
def render_pixel_avatar(skin: str, hair: str, hair_style: str, suit: str, glasses: bool) -> str:
    hair_blocks = ""
    if hair_style == "Executive Part":
        hair_blocks = f'<rect x="4" y="1" width="8" height="2" fill="{hair}"/><rect x="3" y="2" width="10" height="2" fill="{hair}"/>'
    elif hair_style == "Spiky Tech":
        hair_blocks = f'<rect x="4" y="0" width="2" height="2" fill="{hair}"/><rect x="7" y="0" width="2" height="2" fill="{hair}"/><rect x="10" y="0" width="2" height="2" fill="{hair}"/><rect x="3" y="2" width="10" height="2" fill="{hair}"/>'
    elif hair_style == "Long Flow":
        hair_blocks = f'<rect x="3" y="1" width="10" height="3" fill="{hair}"/><rect x="3" y="4" width="2" height="6" fill="{hair}"/><rect x="11" y="4" width="2" height="6" fill="{hair}"/>'
    else:  # Buzz / Bold
        hair_blocks = f'<rect x="4" y="2" width="8" height="1" fill="{hair}"/>'

    glasses_blocks = ""
    if glasses:
        glasses_blocks = '<rect x="5" y="5" width="2" height="2" fill="#38bdf8"/><rect x="9" y="5" width="2" height="2" fill="#38bdf8"/><rect x="7" y="5" width="2" height="1" fill="#111"/>'

    return f"""
    <div style="display:inline-block; border:4px solid #f5c542; background:#0f172a; padding:8px; box-shadow:4px 4px 0 #000;">
    <svg width="112" height="112" viewBox="0 0 16 16" shape-rendering="crispEdges" xmlns="http://w3.org">
        <!-- Head -->
        <rect x="4" y="3" width="8" height="7" fill="{skin}"/>
        {hair_blocks}
        <!-- Eyes -->
        <rect x="5" y="5" width="1" height="2" fill="#111111"/>
        <rect x="10" y="5" width="1" height="2" fill="#111111"/>
        {glasses_blocks}
        <!-- Mouth -->
        <rect x="7" y="8" width="2" height="1" fill="#7f1d1d"/>
        <!-- Suit & Tie -->
        <rect x="2" y="10" width="12" height="6" fill="{suit}"/>
        <rect x="7" y="10" width="2" height="5" fill="#ffffff"/>
        <rect x="7" y="11" width="2" height="4" fill="#ef4444"/>
    </svg>
    </div>
    """

# --- AI GAME MASTER FUNCTIONS ---
def ai_generate_industry(client, biz_name: str, concept: str) -> dict:
    fallback = {
        "ticker": (biz_name[:4] or "BIZ").upper(),
        "product_name": "Signature Offering",
        "base_price": 18,
        "unit_cost": 5,
        "branch_label": "Flagship Location",
        "rivals": [
            {"name": "Apex Corp", "ticker": "APEX", "price": 45.0, "strength": 75},
            {"name": "OmniVentures", "ticker": "OMNI", "price": 32.0, "strength": 60},
            {"name": "BudgetCo", "ticker": "BDGT", "price": 19.0, "strength": 50},
        ],
        "custom_floors": ["Operations Hub", "R&D Lab", "Investment Banking", "Legal & PR"],
        "opening_headline": f"{biz_name} opens its doors with 5,000 Buckeroos and big ambitions!",
    }
    if not client:
        return fallback

    prompt = f"""
    You are the game engine for 'Business Simulator 2026' (a deep executive tycoon game like Coffee Inc 2).
    The player founded '{biz_name}', described as: '{concept}'.
    Return ONLY valid JSON with these exact keys:
    - "ticker": 3-4 uppercase letter stock symbol
    - "product_name": name of their core product or service
    - "base_price": realistic integer customer price in Buckeroos (5 to 120)
    - "unit_cost": integer cost per unit (must be less than base_price)
    - "branch_label": what a single retail/office location is called (e.g. "Cafe", "Studio", "Clinic", "Branch")
    - "rivals": list of 3 rival companies, each with {{"name": str, "ticker": str, "price": float, "strength": int 40-90}}
    - "custom_floors": list of 4 specialized HQ floor names tailored to this industry
    - "opening_headline": punchy 1-sentence retro news ticker headline
    """
    try:
        res = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.7,
        )
        data = json.loads(res.choices[0].message.content)
        for k, v in fallback.items():
            data.setdefault(k, v)
        return data
    except Exception:
        return fallback

def ai_execute_wildcard(client, state: dict, action_text: str) -> dict:
    if not client:
        delta = random.choice([-800, 1200, 2500, -400])
        return {
            "buckeroos_change": delta,
            "brand_change": 6 if delta > 0 else -4,
            "stock_multiplier": 1.05 if delta > 0 else 0.95,
            "headline": f"EXECUTIVES ACT: '{action_text}' causes ripples across the market!",
            "outcome_detail": "Simulated offline outcome (connect GROQ_API_KEY in Secrets for live AI judgment).",
        }

    summary = {
        "company": state["biz_name"],
        "concept": state["concept"],
        "buckeroos": state["buckeroos"],
        "locations": len(state["locations"]),
        "brand_awareness": state["brand"],
        "reputation": state["reputation"],
        "is_public": state["is_public"],
        "week": state["week"],
    }
    prompt = f"""
    You are the ruthless, witty AI Game Master of 'Business Simulator 2026'.
    Current company state: {json.dumps(summary)}
    The CEO just ordered this custom executive move: "{action_text}"

    Judge how realistic, clever, risky, or absurd this move is for their specific business.
    Return ONLY valid JSON with:
    - "buckeroos_change": integer cash gain or loss (e.g. -2500 to +8000, scaled reasonably to their cash)
    - "brand_change": integer from -15 to +20
    - "stock_multiplier": float between 0.80 and 1.25
    - "headline": punchy 1-sentence news ticker headline about what happened
    - "outcome_detail": 2-sentence explanation of the result, competitor reaction, or PR fallout
    """
    try:
        res = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.8,
        )
        return json.loads(res.choices[0].message.content)
    except Exception as e:
        return {
            "buckeroos_change": 0,
            "brand_change": 0,
            "stock_multiplier": 1.0,
            "headline": "Boardroom delay: AI Game Master momentarily unreachable.",
            "outcome_detail": str(e),
        }

# --- WEEKLY TURN SIMULATION ENGINE ---
def advance_week():
    s = st.session_state.game
    s["week"] += 1
    total_rev = 0
    total_exp = 0

    # 1. Calculate revenue & expenses per location (Coffee Inc 2 mechanics)
    coo_bonus = 1.15 if s["c_suite"].get("COO") else 1.0
    cmo_bonus = 1.20 if s["c_suite"].get("CMO") else 1.0
    cto_bonus = 1.12 if s["c_suite"].get("CTO") else 1.0

    for loc in s["locations"]:
        # Demand driven by district traffic, brand, quality, marketing, and price sensitivity
        price_ratio = s["base_price"] / max(1, loc["price"])
        demand = (
            loc["traffic"]
            * (0.6 + (s["brand"] / 100.0))
            * (0.7 + (loc["quality"] / 100.0) * cto_bonus)
            * min(1.6, max(0.3, price_ratio ** 1.3))
        )
        capacity = loc["staff"] * 45 * coo_bonus
        units_sold = int(min(demand, capacity))

        rev = units_sold * loc["price"]
        cogs = units_sold * s["unit_cost"]
        payroll = loc["staff"] * 220
        rent = loc["rent"]
        mkt = loc["marketing"]

        loc["last_profit"] = rev - (cogs + payroll + rent + mkt)
        loc["units_sold"] = units_sold
        total_rev += rev
        total_exp += cogs + payroll + rent + mkt

        # Local marketing builds brand awareness
        if mkt > 0:
            s["brand"] = min(100, s["brand"] + (mkt / 400.0) * cmo_bonus)

    # 2. HQ Floors & C-Suite Overhead
    hq_cost = len(s["hq_floors"]) * 450
    exec_cost = sum(v["salary"] for v in s["c_suite"].values() if v)
    total_exp += hq_cost + exec_cost

    # Investment Floor passive yield
    if "Investment Banking" in s["hq_floors"]:
        total_rev += int(s["buckeroos"] * 0.015)

    # 3. Loan Interest
    if s["loan_balance"] > 0:
        interest = int(s["loan_balance"] * 0.02)
        total_exp += interest

    net_profit = total_rev - total_exp
    s["buckeroos"] += net_profit
    s["last_rev"] = total_rev
    s["last_exp"] = total_exp
    s["last_net"] = net_profit
    s["history_cash"].append(s["buckeroos"])

    # 4. Stock Market & Valuation Updates
    valuation = max(5000, s["buckeroos"] + len(s["locations"]) * 18000 + max(0, net_profit * 12))
    s["valuation"] = valuation
    s["share_price"] = round(valuation / s["total_shares"], 2)
    s["history_stock"].append(s["share_price"])

    for r in s["rivals"]:
        drift = random.uniform(-0.06, 0.07)
        r["price"] = round(max(2.0, r["price"] * (1 + drift)), 2)

    for vc in s["vc_portfolio"]:
        vc["value"] = int(vc["value"] * random.uniform(0.92, 1.16))

    # 5. Quarterly Board Meeting & Mode Win/Loss Checks
    if s["week"] % 12 == 0:
        if net_profit < 0 and s["player_ownership"] < 51:
            s["board_approval"] = max(10, s["board_approval"] - 15)
            s["ticker"] = f"Q{s['week']//12} BOARD ALERT: Directors unhappy with negative cashflow!"
        else:
            s["board_approval"] = min(100, s["board_approval"] + 5)
            s["ticker"] = f"Q{s['week']//12} EARNINGS REPORT: Net profit of Ƀ{net_profit:,}!"

    if s["mode"] != "Sandbox" and s["buckeroos"] < -10000:
        s["game_over"] = "BANKRUPTCY! Creditors seized your offices after debt exceeded Ƀ10,000."
    elif s["mode"] == "Career" and s["valuation"] >= 1_000_000:
        s["victory"] = "CAREER VICTORY! You built a Ƀ1,000,000+ corporate empire!"

# --- INITIALIZATION / SETUP SCREEN ---
client = get_groq_client()

if "game" not in st.session_state:
    st.markdown("<h1 style='text-align:center;'>🏢 BUSINESS SIMULATOR 2026</h1>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='text-align:center; color:#94a3b8;'>AI Connection: {'🟢 GROQ LIVE' if client else '🟡 OFFLINE FALLBACK (Add GROQ_API_KEY in Streamlit Secrets)'}</p>",
        unsafe_allow_html=True,
    )

    col_char, col_biz = st.columns([1, 1.4], gap="large")

    with col_char:
        st.markdown("<div class='pixel-card'><h3>1. FOUNDER AVATAR</h3>", unsafe_allow_html=True)
        founder_name = st.text_input("Founder Name", value="Alex Mercer")
        skin = st.selectbox("Skin Tone", ["#f1c27d", "#ffdbac", "#c68642", "#8d5524", "#4b2c20"])
        hair_style = st.selectbox("Hairstyle", ["Executive Part", "Spiky Tech", "Long Flow", "Buzz Cut"])
        hair_color = st.selectbox("Hair Color", ["#1f2937", "#78350f", "#d97706", "#dc2626", "#e5e7eb"])
        suit_color = st.selectbox("Power Suit", ["#1e3a8a", "#111827", "#065f46", "#7f1d1d", "#581c87"])
        glasses = st.checkbox("Executive Glasses", value=True)
        st.markdown(render_pixel_avatar(skin, hair_color, hair_style, suit_color, glasses), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_biz:
        st.markdown("<div class='pixel-card'><h3>2. COMPANY & MODE</h3>", unsafe_allow_html=True)
        biz_name = st.text_input("Company Name", value="Neon Byte Roasters")
        concept = st.text_area(
            "What is your business? (Type literally ANYTHING — AI builds the industry!)",
            value="Cyberpunk espresso & hacker lounge serving nootropic cold brews",
            height=90,
        )
        mode = st.radio(
            "Game Mode",
            ["Career (Start Ƀ5,000 → Reach Ƀ1M Valuation)", "Sandbox (Start Ƀ10,000,000)", "Endless (Start Ƀ5,000 → Infinite Scale)"],
        )
        mode_short = mode.split(" ")[0]

        if st.button("🚀 LAUNCH COMPANY", use_container_width=True):
            with st.spinner("Contacting Groq AI to generate your industry, products & rivals..."):
                industry = ai_generate_industry(client, biz_name, concept)
                start_cash = 10_000_000 if mode_short == "Sandbox" else 5000
                st.session_state.game = {
                    "founder": founder_name,
                    "avatar": {"skin": skin, "hair": hair_color, "style": hair_style, "suit": suit_color, "glasses": glasses},
                    "biz_name": biz_name,
                    "concept": concept,
                    "mode": mode_short,
                    "ticker_sym": industry["ticker"],
                    "product_name": industry["product_name"],
                    "base_price": industry["base_price"],
                    "unit_cost": industry["unit_cost"],
                    "branch_label": industry["branch_label"],
                    "custom_floors": industry["custom_floors"],
                    "rivals": industry["rivals"],
                    "buckeroos": start_cash,
                    "loan_balance": 0,
                    "week": 1,
                    "brand": 15.0,
                    "reputation": 60,
                    "board_approval": 100,
                    "is_public": False,
                    "total_shares": 100_000,
                    "player_ownership": 100.0,
                    "valuation": start_cash,
                    "share_price": round(start_cash / 100_000, 2),
                    "ticker": industry["opening_headline"],
                    "action_log": [industry["opening_headline"]],
                    "districts": [
                        {"name": "Downtown Financial", "rent": 1400, "traffic": 95, "wealth": 95, "x": 2, "y": 1},
                        {"name": "Silicon Alley", "rent": 1100, "traffic": 80, "wealth": 90, "x": 4, "y": 1},
                        {"name": "Midtown Plaza", "rent": 900, "traffic": 85, "wealth": 75, "x": 3, "y": 2},
                        {"name": "University District", "rent": 550, "traffic": 90, "wealth": 45, "x": 1, "y": 3},
                        {"name": "Oakwood Suburbs", "rent": 450, "traffic": 60, "wealth": 65, "x": 4, "y": 3},
                    ],
                    "locations": [],
                    "hq_floors": ["Lobby & CEO Suite"],
                    "c_suite": {"COO": None, "CFO": None, "CMO": None, "CTO": None},
                    "portfolio_stocks": {},
                    "vc_portfolio": [],
                    "history_cash": [start_cash],
                    "history_stock": [round(start_cash / 100_000, 2)],
                    "last_rev": 0,
                    "last_exp": 0,
                    "last_net": 0,
                    "game_over": None,
                    "victory": None,
                }
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

# --- MAIN EXECUTIVE GAME SCREEN ---
else:
    s = st.session_state.game

    # Top Header & Advance Turn
    h_left, h_mid, h_right = st.columns([0.6, 2.6, 1])
    with h_left:
        av = s["avatar"]
        st.markdown(render_pixel_avatar(av["skin"], av["hair"], av["style"], av["suit"], av["glasses"]), unsafe_allow_html=True)
    with h_mid:
        st.markdown(f"<h2>{s['biz_name']} [{s['ticker_sym']}]</h2>", unsafe_allow_html=True)
        st.caption(f"CEO: {s['founder']} | Mode: {s['mode']} | Status: {'PUBLIC (IPO)' if s['is_public'] else 'PRIVATE'} | Ownership: {s['player_ownership']:.1f}%")
    with h_right:
        if st.button("⏭️ NEXT WEEK", use_container_width=True):
            advance_week()
            st.rerun()
        if st.button("🔄 NEW GAME", use_container_width=True):
            del st.session_state.game
            st.rerun()

    # Live News Ticker
    st.markdown(f"<div class='ticker-bar'>📰 NEWS: {s['ticker']}</div>", unsafe_allow_html=True)

    if s["game_over"]:
        st.error(s["game_over"])
    if s["victory"]:
        st.success(s["victory"])

    # Top Financial HUD
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("BUCKEROOS", f"Ƀ{s['buckeroos']:,}", f"Ƀ{s['last_net']:+,}/wk")
    m2.metric("VALUATION", f"Ƀ{s['valuation']:,}", f"Ƀ{s['share_price']}/sh")
    m3.metric("WEEK / QTR", f"W{s['week']} (Q{(s['week']-1)//12 + 1})")
    m4.metric("BRAND AWARENESS", f"{s['brand']:.1f}%")
    m5.metric("LOCATIONS", f"{len(s['locations'])} {s['branch_label']}s")

    # Main Navigation Tabs (Coffee Inc 2 Executive Suite)
    tab_city, tab_ops, tab_hq, tab_fin, tab_ai = st.tabs([
        "🗺️ CITY MAP",
        "🏪 OPERATIONS",
        "🏢 HQ & BOARD",
        "📈 BANK & STOCKS",
        "🧠 AI EXECUTIVE DESK",
    ])

    # TAB 1: PIXEL CITY MAP & REAL ESTATE
    with tab_city:
        st.subheader("CITY REAL ESTATE & DISTRICT SCOUTING")
        cols = st.columns(len(s["districts"]))
        for idx, d in enumerate(s["districts"]):
            with cols[idx]:
                owned_here = sum(1 for l in s["locations"] if l["district"] == d["name"])
                st.markdown(
                    f"""<div class='pixel-card'>
                    <b>🏙️ {d['name']}</b><br>
                    Rent: Ƀ{d['rent']}/wk<br>
                    Traffic: {d['traffic']}/100<br>
                    Wealth: {d['wealth']}/100<br>
                    Your {s['branch_label']}s: <b>{owned_here}</b>
                    </div>""",
                    unsafe_allow_html=True,
                )
                lease_cost = d["rent"] * 2
                if st.button(f"Open ({lease_cost}Ƀ)", key=f"open_{idx}"):
                    if s["buckeroos"] >= lease_cost:
                        s["buckeroos"] -= lease_cost
                        s["locations"].append({
                            "name": f"{d['name']} #{owned_here + 1}",
                            "district": d["name"],
                            "rent": d["rent"],
                            "traffic": d["traffic"],
                            "price": s["base_price"],
                            "quality": 60,
                            "staff": 2,
                            "marketing": 150,
                            "last_profit": 0,
                            "units_sold": 0,
                        })
                        s["ticker"] = f"{s['biz_name']} leased a new {s['branch_label']} in {d['name']}!"
                        st.rerun()
                    else:
                        st.warning("Not enough Buckeroos!")

    # TAB 2: GRANULAR STORE / BRANCH OPERATIONS
    with tab_ops:
        st.subheader(f"MANAGE YOUR {s['branch_label'].upper()}S ({s['product_name']})")
        if not s["locations"]:
            st.info(f"You have 0 {s['branch_label']}s open. Go to the City Map tab to lease your first location!")
        else:
            for i, loc in enumerate(s["locations"]):
                with st.expander(f"📍 {loc['name']} — Weekly Net: Ƀ{loc['last_profit']:+,} | Sold: {loc['units_sold']} units", expanded=True):
                    c1, c2, c3, c4, c5 = st.columns(5)
                    loc["price"] = c1.number_input("Price (Ƀ)", 1, 500, int(loc["price"]), key=f"p_{i}")
                    loc["quality"] = c2.slider("Quality %", 10, 100, int(loc["quality"]), key=f"q_{i}")
                    loc["marketing"] = c3.number_input("Ad Spend/wk", 0, 10000, int(loc["marketing"]), step=50, key=f"m_{i}")
                    with c4:
                        st.write(f"Staff: **{loc['staff']}** (Ƀ{loc['staff']*220}/wk)")
                        b_hire, b_fire = st.columns(2)
                        if b_hire.button("+Hire", key=f"hire_{i}"):
                            loc["staff"] += 1
                            st.rerun()
                        if b_fire.button("-Fire", key=f"fire_{i}") and loc["staff"] > 1:
                            loc["staff"] -= 1
                            st.rerun()
                    with c5:
                        if st.button("🗑️ Close Branch", key=f"close_{i}"):
                            s["locations"].pop(i)
                            st.rerun()

    # TAB 3: HQ FLOORS, C-SUITE & BOARD OF DIRECTORS
    with tab_hq:
        col_floors, col_csuite = st.columns(2)
        with col_floors:
            st.subheader("🏢 CORPORATE HQ FLOORS")
            for fl in reversed(s["hq_floors"]):
                st.markdown(f"<div class='pixel-card'>🧱 <b>{fl}</b></div>", unsafe_allow_html=True)

            available_floors = [f for f in s["custom_floors"] if f not in s["hq_floors"]]
            if available_floors:
                pick_floor = st.selectbox("Build New Floor (Cost: Ƀ4,000 + Ƀ450/wk)", available_floors)
                if st.button("🏗️ Construct Floor"):
                    if s["buckeroos"] >= 4000:
                        s["buckeroos"] -= 4000
                        s["hq_floors"].append(pick_floor)
                        s["ticker"] = f"{s['biz_name']} constructed a new {pick_floor} floor at HQ!"
                        st.rerun()
                    else:
                        st.warning("Need Ƀ4,000 Buckeroos!")

        with col_csuite:
            st.subheader("👔 C-SUITE & BOARDROOM")
            st.write(f"Board Approval: **{s['board_approval']}%** | Founder Equity: **{s['player_ownership']:.1f}%**")
            candidates = {
                "COO": ("Elena Vance", 900, "+15% Staff Capacity"),
                "CFO": ("Marcus Sterling", 1000, "Unlocks Bonds & Audit Defense"),
                "CMO": ("Sora Takahashi", 850, "+20% Marketing Brand Boost"),
                "CTO": ("Devon Brooks", 950, "+12% Product Quality Output"),
            }
            for role, (cname, sal, perk) in candidates.items():
                hired = s["c_suite"].get(role)
                if hired:
                    c_a, c_b = st.columns([3, 1])
                    c_a.success(f"**{role}:** {hired['name']} (Ƀ{sal}/wk) — {perk}")
                    if c_b.button("Fire", key=f"fire_exec_{role}"):
                        s["c_suite"][role] = None
                        st.rerun()
                else:
                    c_a, c_b = st.columns([3, 1])
                    c_a.info(f"**{role} Vacant:** {cname} (Ƀ{sal}/wk) — {perk}")
                    if c_b.button("Hire", key=f"hire_exec_{role}"):
                        s["c_suite"][role] = {"name": cname, "salary": sal}
                        st.rerun()

    # TAB 4: BANKING, VENTURE CAPITAL, STOCK MARKET & IPO
    with tab_fin:
        f1, f2, f3 = st.columns(3)
        with f1:
            st.subheader("🏦 CENTRAL BANK")
            st.write(f"Current Debt: **Ƀ{s['loan_balance']:,}** (2% weekly interest)")
            loan_amt = st.selectbox("Loan Package", [2500, 10000, 50000])
            if st.button("Take Loan"):
                s["buckeroos"] += loan_amt
                s["loan_balance"] += loan_amt
                st.rerun()
            if s["loan_balance"] > 0 and st.button("Repay Ƀ2,500"):
                pay = min(2500, s["loan_balance"], max(0, s["buckeroos"]))
                s["buckeroos"] -= pay
                s["loan_balance"] -= pay
                st.rerun()

        with f2:
            st.subheader("🔔 IPO & EQUITY")
            if not s["is_public"]:
                st.write("Go public once Valuation reaches **Ƀ25,000** to raise massive expansion cash!")
                if st.button("🚀 LAUNCH IPO (Sell 30% Equity)"):
                    if s["valuation"] >= 25000:
                        raised = int(s["valuation"] * 0.30)
                        s["buckeroos"] += raised
                        s["player_ownership"] -= 30.0
                        s["is_public"] = True
                        s["ticker"] = f"BELL RINGS! {s['biz_name']} ({s['ticker_sym']}) goes PUBLIC raising Ƀ{raised:,}!"
                        st.rerun()
                    else:
                        st.warning("Reach Ƀ25,000 Valuation first!")
            else:
                st.success(f"TRADED PUBLICLY AS [{s['ticker_sym']}] @ Ƀ{s['share_price']}/share")
                if s["player_ownership"] < 100 and st.button("Buy Back 5% Shares"):
                    cost = int(s["valuation"] * 0.05)
                    if s["buckeroos"] >= cost:
                        s["buckeroos"] -= cost
                        s["player_ownership"] = min(100.0, s["player_ownership"] + 5.0)
                        st.rerun()

        with f3:
            st.subheader("📊 STOCK EXCHANGE")
            for r in s["rivals"]:
                owned_sh = s["portfolio_stocks"].get(r["ticker"], 0)
                st.write(f"**{r['name']} [{r['ticker']}]**: Ƀ{r['price']} (Own: {owned_sh})")
                b1, b2 = st.columns(2)
                if b1.button("Buy 10", key=f"buy_{r['ticker']}"):
                    cost = round(r["price"] * 10, 2)
                    if s["buckeroos"] >= cost:
                        s["buckeroos"] -= int(cost)
                        s["portfolio_stocks"][r["ticker"]] = owned_sh + 10
                        st.rerun()
                if b2.button("Sell 10", key=f"sell_{r['ticker']}") and owned_sh >= 10:
                    s["buckeroos"] += int(r["price"] * 10)
                    s["portfolio_stocks"][r["ticker"]] = owned_sh - 10
                    st.rerun()

    # TAB 5: DO ANYTHING AI EXECUTIVE DESK
    with tab_ai:
        st.subheader("🧠 AI EXECUTIVE COMMAND — DO LITERALLY ANYTHING")
        st.write("Type any strategy, publicity stunt, merger pitch, R&D experiment, or hostile rival move:")
        custom_cmd = st.text_input(
            "Executive Order",
            placeholder="e.g., Host a midnight hackathon tournament at our flagship location to go viral",
        )
        if st.button("⚡ EXECUTE ORDER", use_container_width=True) and custom_cmd.strip():
            with st.spinner("AI Game Master calculating market fallout..."):
                outcome = ai_execute_wildcard(client, s, custom_cmd.strip())
                s["buckeroos"] += int(outcome.get("buckeroos_change", 0))
                s["brand"] = min(100.0, max(0.0, s["brand"] + float(outcome.get("brand_change", 0))))
                s["valuation"] = int(s["valuation"] * float(outcome.get("stock_multiplier", 1.0)))
                s["ticker"] = outcome.get("headline", "Executive action completed.")
                s["action_log"].insert(0, f"W{s['week']}: {outcome.get('headline')} — {outcome.get('outcome_detail')} (Ƀ{outcome.get('buckeroos_change', 0):+,})")
                st.rerun()

        st.markdown("### 📜 EXECUTIVE FEED")
        for entry in s["action_log"][:8]:
            st.markdown(f"<div class='pixel-card'>{entry}</div>", unsafe_allow_html=True)
