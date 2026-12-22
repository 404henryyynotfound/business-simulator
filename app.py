# app.py
import os
import json
import random
import streamlit as st
import streamlit.components.v1 as components
from groq import Groq

st.set_page_config(
    page_title="Business Simulator 2026",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Current active Groq production models (replaces deprecated llama-3.3-70b-versatile)
GROQ_MODELS = ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"]

# --- RETRO PIXEL CSS ---
st.markdown("""
<style>
@import url('https://googleapis.com');

html, body, [class*="css"] {
    background-color: #0e131f !important;
    color: #f1f5f9 !important;
    font-family: 'VT323', monospace !important;
    font-size: 21px !important;
}
h1, h2, h3, .px {
    font-family: 'Press Start 2P', monospace !important;
    color: #facc15 !important;
    text-shadow: 3px 3px 0px #000000;
    line-height: 1.5 !important;
}
.stButton > button {
    font-family: 'Press Start 2P', monospace !important;
    font-size: 11px !important;
    background-color: #2563eb !important;
    color: #ffffff !important;
    border: 3px solid #93c5fd !important;
    border-radius: 0px !important;
    box-shadow: 4px 4px 0px #000000 !important;
    padding: 9px 12px !important;
    transition: transform 0.05s;
}
.stButton > button:hover {
    background-color: #1d4ed8 !important;
    transform: translate(2px, 2px);
    box-shadow: 2px 2px 0px #000000 !important;
}
div[data-testid="stMetric"] {
    background-color: #182032 !important;
    border: 3px solid #475569 !important;
    padding: 10px 14px !important;
    box-shadow: 4px 4px 0px #000000 !important;
}
div[data-testid="stMetricValue"] {
    font-family: 'Press Start 2P', monospace !important;
    font-size: 15px !important;
    color: #4ade80 !important;
}
.pixel-box {
    background-color: #182032;
    border: 3px solid #475569;
    padding: 14px;
    margin-bottom: 12px;
    box-shadow: 5px 5px 0px #000000;
}
.ticker-bar {
    background-color: #070a10;
    border: 3px solid #facc15;
    padding: 10px 14px;
    font-family: 'Press Start 2P', monospace;
    font-size: 11px;
    color: #facc15;
    margin-bottom: 14px;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'Press Start 2P', monospace !important;
    font-size: 10px !important;
    background-color: #182032 !important;
    border: 2px solid #475569 !important;
    color: #f1f5f9 !important;
    padding: 9px 12px !important;
}
.stTabs [aria-selected="true"] {
    background-color: #facc15 !important;
    color: #0e131f !important;
    border-color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)

# --- GROQ CLIENT & AUTOMATIC MODEL FALLBACK ---
def get_groq_client():
    key = ""
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        pass
    if not key:
        key = os.environ.get("GROQ_API_KEY", "")
    return Groq(api_key=key.strip()) if key.strip() else None

def call_groq_json(client, prompt: str, temperature: float = 0.85) -> dict:
    if not client:
        raise RuntimeError("No GROQ_API_KEY configured.")
    last_err = None
    for model_id in GROQ_MODELS:
        try:
            res = client.chat.completions.create(
                model=model_id,
                messages=[
                    {"role": "system", "content": "You are a creative, dynamic video game engine. Always output strict valid JSON."},
                    {"role": "user", "content": prompt},
                ],
                response_format={"type": "json_object"},
                temperature=temperature,
            )
            return json.loads(res.choices[0].message.content)
        except Exception as e:
            last_err = e
            continue
    raise RuntimeError(str(last_err))

# --- PIXEL AVATAR SVG ---
def render_pixel_avatar(skin: str, hair: str, hair_style: str, suit: str, glasses: bool) -> str:
    if hair_style == "Executive Part":
        hair_svg = f'<rect x="4" y="1" width="8" height="2" fill="{hair}"/><rect x="3" y="2" width="10" height="2" fill="{hair}"/>'
    elif hair_style == "Spiky Tech":
        hair_svg = f'<rect x="4" y="0" width="2" height="2" fill="{hair}"/><rect x="7" y="0" width="2" height="2" fill="{hair}"/><rect x="10" y="0" width="2" height="2" fill="{hair}"/><rect x="3" y="2" width="10" height="2" fill="{hair}"/>'
    elif hair_style == "Long Flow":
        hair_svg = f'<rect x="3" y="1" width="10" height="3" fill="{hair}"/><rect x="3" y="4" width="2" height="6" fill="{hair}"/><rect x="11" y="4" width="2" height="6" fill="{hair}"/>'
    else:
        hair_svg = f'<rect x="4" y="2" width="8" height="1" fill="{hair}"/>'

    glasses_svg = '<rect x="5" y="5" width="2" height="2" fill="#38bdf8"/><rect x="9" y="5" width="2" height="2" fill="#38bdf8"/><rect x="7" y="5" width="2" height="1" fill="#111"/>' if glasses else ""

    return f"""
    <div style="display:inline-block; border:4px solid #facc15; background:#090d16; padding:6px; box-shadow:4px 4px 0 #000;">
    <svg width="96" height="96" viewBox="0 0 16 16" shape-rendering="crispEdges">
        <rect x="4" y="3" width="8" height="7" fill="{skin}"/>
        {hair_svg}
        <rect x="5" y="5" width="1" height="2" fill="#111"/><rect x="10" y="5" width="1" height="2" fill="#111"/>
        {glasses_svg}
        <rect x="7" y="8" width="2" height="1" fill="#7f1d1d"/>
        <rect x="2" y="10" width="12" height="6" fill="{suit}"/>
        <rect x="7" y="10" width="2" height="5" fill="#fff"/><rect x="7" y="11" width="2" height="4" fill="#ef4444"/>
    </svg>
    </div>
    """

# --- INTERACTIVE PIXEL CITY MAP CANVAS ---
def render_interactive_city_canvas(s: dict):
    locs_json = json.dumps(s["locations"])
    rivals_json = json.dumps(s["rivals"])
    districts_json = json.dumps(s["districts"])
    selected_idx = s.get("selected_district", 0)

    html_code = f"""
    <div style="border:4px solid #475569; background:#0b1120; padding:8px; box-shadow:5px 5px 0 #000;">
      <canvas id="cityCanvas" width="860" height="340" style="width:100%; height:auto; image-rendering:pixelated; cursor:pointer; display:block;"></canvas>
      <div style="font-family:monospace; color:#94a3b8; font-size:13px; margin-top:6px;">
        🖱️ Click any District Zone on the pixel map to inspect foot traffic, rival stores, and lease property!
      </div>
    </div>
    <script>
      const canvas = document.getElementById('cityCanvas');
      const ctx = canvas.getContext('2d');
      const districts = {districts_json};
      const locs = {locs_json};
      const rivals = {rivals_json};
      let sel = {selected_idx};
      let tick = 0;

      // Animated pixel cars
      const cars = [
        {{x: 40, y: 166, dx: 2.2, col: '#facc15'}},
        {{x: 780, y: 174, dx: -1.8, col: '#38bdf8'}},
        {{x: 426, y: 30, dy: 1.5, col: '#f43f5e'}}
      ];

      function draw() {{
        tick++;
        // Grass & City Ground
        ctx.fillStyle = '#14532d';
        ctx.fillRect(0, 0, 860, 340);

        // River on right edge
        ctx.fillStyle = '#0284c7';
        ctx.fillRect(790, 0, 70, 340);
        ctx.fillStyle = '#38bdf8';
        for (let y = (tick % 20); y < 340; y += 20) {{
          ctx.fillRect(805, y, 16, 4);
          ctx.fillRect(830, y + 10, 14, 4);
        }}

        // Pixel Roads
        ctx.fillStyle = '#334155';
        ctx.fillRect(0, 160, 790, 24);
        ctx.fillRect(420, 0, 24, 340);
        ctx.fillStyle = '#facc15';
        for (let x = 0; x < 790; x += 24) ctx.fillRect(x, 171, 12, 2);
        for (let y = 0; y < 340; y += 24) ctx.fillRect(431, y, 2, 12);

        // District Zones
        districts.forEach((d, idx) => {{
          const isSel = idx === sel;
          ctx.fillStyle = isSel ? 'rgba(250, 204, 21, 0.22)' : 'rgba(15, 23, 42, 0.55)';
          ctx.fillRect(d.x, d.y, d.w, d.h);
          ctx.strokeStyle = isSel ? '#facc15' : '#64748b';
          ctx.lineWidth = isSel ? 4 : 2;
          ctx.strokeRect(d.x, d.y, d.w, d.h);

          // District Title
          ctx.fillStyle = isSel ? '#facc15' : '#f8fafc';
          ctx.font = 'bold 13px monospace';
          ctx.fillText(d.name.toUpperCase(), d.x + 10, d.y + 20);
          ctx.fillStyle = '#94a3b8';
          ctx.font = '11px monospace';
          ctx.fillText(`Rent: Ƀ${{d.rent}} | Traffic: ${{d.traffic}}`, d.x + 10, d.y + 36);

          // Draw Rival HQ/Store block in each district
          const rival = rivals[idx % rivals.length];
          if (rival) {{
            const rx = d.x + d.w - 52;
            const ry = d.y + 46;
            ctx.fillStyle = '#ef4444';
            ctx.fillRect(rx, ry, 34, 38);
            ctx.fillStyle = '#fecaca';
            ctx.fillRect(rx + 6, ry + 6, 8, 8);
            ctx.fillRect(rx + 20, ry + 6, 8, 8);
            ctx.fillStyle = '#fff';
            ctx.font = 'bold 9px monospace';
            ctx.fillText(rival.ticker, rx + 3, ry + 32);
          }}

          // Draw Player Stores in this district
          const myStores = locs.filter(l => l.district === d.name);
          myStores.forEach((st, sIdx) => {{
            const bx = d.x + 14 + (sIdx * 44);
            const by = d.y + 52;
            ctx.fillStyle = '#22c55e';
            ctx.fillRect(bx, by, 34, 34);
            ctx.fillStyle = '#facc15';
            ctx.fillRect(bx - 2, by - 6, 38, 6);
            ctx.fillStyle = '#052e16';
            ctx.fillRect(bx + 12, by + 18, 10, 16);
            ctx.fillStyle = '#fff';
            ctx.font = 'bold 10px monospace';
            ctx.fillText(`#${{sIdx+1}}`, bx + 8, by + 13);
          }});
        }});

        // Update & Draw Cars
        cars.forEach(c => {{
          if (c.dx) {{
            c.x += c.dx;
            if (c.x > 780) c.x = 0;
            if (c.x < 0) c.x = 780;
            ctx.fillStyle = c.col;
            ctx.fillRect(c.x, c.y, 14, 7);
          }} else {{
            c.y += c.dy;
            if (c.y > 330) c.y = 0;
            ctx.fillStyle = c.col;
            ctx.fillRect(c.x, c.y, 7, 14);
          }}
        }});

        requestAnimationFrame(draw);
      }}
      draw();
    </script>
    """
    components.html(html_code, height=380)

# --- AI DYNAMIC GENERATORS ---
def ai_generate_world(client, biz_name: str, concept: str) -> dict:
    seed = random.randint(1000, 99999)
    prompt = f"""
    Seed #{seed}. Build a completely unique, richly detailed business world for 'Business Simulator 2026' (inspired by Coffee Inc 2).
    Company Name: '{biz_name}'
    Concept: '{concept}'
    Make every detail fresh, creative, and tailored specifically to this exact concept!
    Return ONLY valid JSON with:
    - "ticker": 3-4 uppercase letter stock symbol
    - "product_name": signature product/service name
    - "secondary_product": an upscale add-on product/service players can unlock via R&D
    - "base_price": integer price in Buckeroos (10 to 95)
    - "unit_cost": integer production cost (must be 25-45% of base_price)
    - "branch_label": what a single retail/office location is called (e.g., "Roastery", "Cyber-Cafe", "Clinic", "Dojo", "Studio")
    - "rivals": list of 3 distinct rival companies, each {{"name": str, "ticker": str, "price": float, "ceo": str, "specialty": str}}
    - "custom_floors": list of 4 unique corporate HQ floors tailored to this industry
    - "vc_startups": list of 3 quirky startups seeking Venture Capital funding, each {{"name": str, "pitch": str, "ask": int, "equity": int, "risk": str}}
    - "opening_headline": punchy 1-sentence retro news ticker headline
    """
    try:
        data = call_groq_json(client, prompt, temperature=0.9)
        return data
    except Exception as e:
        return {
            "ticker": (biz_name[:4] or "BIZ").upper(),
            "product_name": "Signature Offering",
            "secondary_product": "VIP Reserve Edition",
            "base_price": 24,
            "unit_cost": 7,
            "branch_label": "Branch",
            "rivals": [
                {"name": "Apex Syndicate", "ticker": "APEX", "price": 48.0, "ceo": "Victor Sterling", "specialty": "Luxury"},
                {"name": "Nova Dynamics", "ticker": "NOVA", "price": 31.0, "ceo": "Kira Chen", "specialty": "Tech"},
                {"name": "ValueMart Corp", "ticker": "VALU", "price": 17.5, "ceo": "Bob Vance", "specialty": "Volume"},
            ],
            "custom_floors": ["Operations Command", "R&D Innovation Lab", "Investment Banking", "Global PR & Legal"],
            "vc_startups": [
                {"name": "ByteBite AI", "pitch": "Smart vending machines powered by neural nets", "ask": 3000, "equity": 15, "risk": "High"},
                {"name": "GreenGrid Logistics", "pitch": "Zero-emission drone delivery fleet", "ask": 6000, "equity": 12, "risk": "Medium"},
                {"name": "SynthWave Media", "pitch": "Holographic billboard ad network", "ask": 4500, "equity": 18, "risk": "Medium"},
            ],
            "opening_headline": f"{biz_name} enters the market with Ƀ5,000 Buckeroos! (AI fallback: {e})",
        }

def ai_judge_order(client, s: dict, order: str) -> dict:
    context = {
        "company": s["biz_name"],
        "concept": s["concept"],
        "product": s["product_name"],
        "buckeroos": s["buckeroos"],
        "locations": len(s["locations"]),
        "brand": round(s["brand"], 1),
        "rivals": [r["name"] for r in s["rivals"]],
        "week": s["week"],
    }
    prompt = f"""
    You are the dynamic, unpredictable AI Game Master for 'Business Simulator 2026'.
    Current State: {json.dumps(context)}
    CEO's Custom Order: "{order}"

    Evaluate this exact move creatively—reward clever synergy, punish reckless blunders, and trigger hilarious or dramatic market reactions!
    Return ONLY valid JSON:
    - "buckeroos_change": integer cash impact (-4000 to +12000)
    - "brand_change": integer brand awareness change (-15 to +22)
    - "stock_multiplier": float valuation multiplier (0.82 to 1.28)
    - "headline": 1-sentence punchy breaking news headline
    - "outcome_detail": 2-sentence story of what happened, including customer or rival reaction
    - "unlocked_perk": short string name of a temporary or permanent bonus if clever (or "None")
    """
    return call_groq_json(client, prompt, temperature=0.9)

def ai_generate_weekly_crisis(client, s: dict) -> dict:
    prompt = f"""
    Generate a unique, interactive random business event/dilemma for Week {s['week']} of '{s['biz_name']}' ({s['concept']}).
    Return ONLY valid JSON:
    - "title": short event title
    - "description": 2-sentence situation requiring a CEO decision
    - "option_a_label": short action button text (aggressive/risky)
    - "option_a_cash": integer cash change (-2500 to +5000)
    - "option_a_brand": integer brand change (-10 to +15)
    - "option_a_result": 1-sentence result summary
    - "option_b_label": short action button text (safe/defensive)
    - "option_b_cash": integer cash change (-1000 to +2000)
    - "option_b_brand": integer brand change (-5 to +8)
    - "option_b_result": 1-sentence result summary
    """
    return call_groq_json(client, prompt, temperature=0.95)

# --- WEEKLY TURN SIMULATION ---
def advance_week(client):
    s = st.session_state.game
    s["week"] += 1
    total_rev = 0
    total_exp = 0

    coo_mult = 1.18 if s["c_suite"].get("COO") else 1.0
    cmo_mult = 1.25 if s["c_suite"].get("CMO") else 1.0
    cto_mult = 1.15 if s["c_suite"].get("CTO") else 1.0
    rd_bonus = 1.20 if s.get("rd_unlocked") else 1.0

    for loc in s["locations"]:
        price_ratio = s["base_price"] / max(1, loc["price"])
        demand = (
            loc["traffic"]
            * (0.65 + s["brand"] / 100.0)
            * (0.75 + (loc["quality"] / 100.0) * cto_mult)
            * rd_bonus
            * min(1.7, max(0.35, price_ratio ** 1.3))
        )
        capacity = loc["staff"] * 48 * coo_mult
        sold = int(min(demand, capacity))
        rev = sold * loc["price"]
        cogs = sold * s["unit_cost"]
        payroll = loc["staff"] * 220
        exp = cogs + payroll + loc["rent"] + loc["marketing"]

        loc["sold"] = sold
        loc["profit"] = rev - exp
        total_rev += rev
        total_exp += exp
        if loc["marketing"] > 0:
            s["brand"] = min(100.0, s["brand"] + (loc["marketing"] / 380.0) * cmo_mult)

    # HQ & Executive Payroll
    total_exp += len(s["hq_floors"]) * 400
    total_exp += sum(v["salary"] for v in s["c_suite"].values() if v)
    if "Investment Banking" in s["hq_floors"]:
        total_rev += int(max(0, s["buckeroos"]) * 0.015)
    if s["loan"] > 0:
        total_exp += int(s["loan"] * 0.02)

    net = total_rev - total_exp
    s["buckeroos"] += net
    s["last_net"] = net
    s["valuation"] = max(5000, s["buckeroos"] + len(s["locations"]) * 20000 + max(0, net * 12))

    # Rival & VC drift
    for r in s["rivals"]:
        r["price"] = round(max(3.0, r["price"] * random.uniform(0.93, 1.08)), 2)
    for vc in s["vc_portfolio"]:
        vc["current_val"] = int(vc["current_val"] * random.uniform(0.88, 1.22))

    # Every 3 weeks, trigger a fresh AI interactive dilemma!
    if client and s["week"] % 3 == 0:
        try:
            s["active_event"] = ai_generate_weekly_crisis(client, s)
        except Exception:
            pass

    if s["mode"] != "Sandbox" and s["buckeroos"] < -15000:
        s["game_over"] = "💀 BANKRUPTCY! Creditors seized your assets after debt passed Ƀ15,000."
    elif s["mode"] == "Career" and s["valuation"] >= 1_000_000:
        s["victory"] = "🏆 CAREER VICTORY! You built a Ƀ1,000,000+ empire!"

# --- START / SETUP SCREEN ---
client = get_groq_client()

if "game" not in st.session_state:
    st.markdown("<h1 style='text-align:center;'>🏢 BUSINESS SIMULATOR 2026</h1>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='text-align:center; color:#94a3b8;'>Groq AI Engine: {'🟢 CONNECTED (GPT-OSS-120B)' if client else '🔴 MISSING GROQ_API_KEY'}</p>",
        unsafe_allow_html=True,
    )

    c_left, c_right = st.columns([1, 1.45], gap="large")
    with c_left:
        st.markdown("<div class='pixel-box'><h3>1. FOUNDER AVATAR</h3>", unsafe_allow_html=True)
        founder = st.text_input("Founder Name", "Alex Mercer")
        skin = st.selectbox("Skin Tone", ["#f1c27d", "#ffdbac", "#c68642", "#8d5524", "#4b2c20"])
        h_style = st.selectbox("Hairstyle", ["Executive Part", "Spiky Tech", "Long Flow", "Buzz Cut"])
        h_col = st.selectbox("Hair Color", ["#1f2937", "#78350f", "#d97706", "#dc2626", "#e5e7eb"])
        suit = st.selectbox("Power Suit", ["#1e3a8a", "#111827", "#065f46", "#7f1d1d", "#581c87"])
        glasses = st.checkbox("Executive Glasses", True)
        st.markdown(render_pixel_avatar(skin, h_col, h_style, suit, glasses), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c_right:
        st.markdown("<div class='pixel-box'><h3>2. BUILD ANY BUSINESS</h3>", unsafe_allow_html=True)
        biz_name = st.text_input("Company Name", "Neon Byte Roasters")
        concept = st.text_area(
            "Describe your business (Type ANYTHING — AI generates products, rivals, HQ floors & VC startups!)",
            "Cyberpunk espresso & hacker lounge serving nootropic cold brews",
            height=90,
        )
        mode = st.radio(
            "Select Mode",
            ["Career (Start Ƀ5,000 → Reach Ƀ1M Valuation)", "Sandbox (Start Ƀ10,000,000)", "Endless (Start Ƀ5,000 → Infinite Scale)"],
        )
        mode_short = mode.split(" ")[0]

        if st.button("🚀 GENERATE WORLD & LAUNCH", use_container_width=True):
            with st.spinner("Groq AI building your custom industry, rivals, HQ floors & VC market..."):
                world = ai_generate_world(client, biz_name, concept)
                cash = 10_000_000 if mode_short == "Sandbox" else 5000
                st.session_state.game = {
                    "founder": founder,
                    "avatar": {"skin": skin, "hair": h_col, "style": h_style, "suit": suit, "glasses": glasses},
                    "biz_name": biz_name,
                    "concept": concept,
                    "mode": mode_short,
                    "ticker": world.get("ticker", "BIZ"),
                    "product_name": world.get("product_name", "Core Product"),
                    "secondary_product": world.get("secondary_product", "Pro Edition"),
                    "base_price": int(world.get("base_price", 22)),
                    "unit_cost": int(world.get("unit_cost", 6)),
                    "branch_label": world.get("branch_label", "Branch"),
                    "rivals": world.get("rivals", []),
                    "custom_floors": world.get("custom_floors", ["Operations", "R&D Lab", "Investment Banking", "Legal"]),
                    "vc_market": world.get("vc_startups", []),
                    "vc_portfolio": [],
                    "buckeroos": cash,
                    "loan": 0,
                    "week": 1,
                    "brand": 18.0,
                    "board": 100,
                    "is_public": False,
                    "ownership": 100.0,
                    "valuation": cash,
                    "last_net": 0,
                    "rd_unlocked": False,
                    "ticker_msg": world.get("opening_headline", f"{biz_name} opens for business!"),
                    "log": [world.get("opening_headline", f"{biz_name} opens for business!")],
                    "selected_district": 0,
                    "districts": [
                        {"name": "Downtown Financial", "rent": 1400, "traffic": 95, "wealth": 95, "x": 16, "y": 14, "w": 390, "h": 135},
                        {"name": "Silicon Alley", "rent": 1100, "traffic": 85, "wealth": 90, "x": 456, "y": 14, "w": 320, "h": 135},
                        {"name": "University District", "rent": 550, "traffic": 90, "wealth": 45, "x": 16, "y": 194, "w": 240, "h": 132},
                        {"name": "Midtown Plaza", "rent": 900, "traffic": 82, "wealth": 75, "x": 268, "y": 194, "w": 140, "h": 132},
                        {"name": "Oakwood Suburbs", "rent": 450, "traffic": 60, "wealth": 65, "x": 456, "y": 194, "w": 320, "h": 132},
                    ],
                    "locations": [],
                    "hq_floors": ["Lobby & CEO Penthouse"],
                    "c_suite": {"COO": None, "CFO": None, "CMO": None, "CTO": None},
                    "stocks": {},
                    "active_event": None,
                    "game_over": None,
                    "victory": None,
                }
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

# --- MAIN INTERACTIVE EXECUTIVE HUB ---
else:
    s = st.session_state.game

    # Top Bar
    top_a, top_b, top_c = st.columns([0.55, 2.7, 1])
    with top_a:
        av = s["avatar"]
        st.markdown(render_pixel_avatar(av["skin"], av["hair"], av["style"], av["suit"], av["glasses"]), unsafe_allow_html=True)
    with top_b:
        st.markdown(f"<h2>{s['biz_name']} [{s['ticker']}]</h2>", unsafe_allow_html=True)
        st.caption(f"CEO: {s['founder']} | Mode: {s['mode']} | {'PUBLIC' if s['is_public'] else 'PRIVATE'} ({s['ownership']:.0f}% Equity) | Core Product: {s['product_name']}")
    with top_c:
        if st.button("⏭️ NEXT WEEK", use_container_width=True):
            advance_week(client)
            st.rerun()
        if st.button("🔄 NEW COMPANY", use_container_width=True):
            del st.session_state.game
            st.rerun()

    st.markdown(f"<div class='ticker-bar'>📰 {s['ticker_msg']}</div>", unsafe_allow_html=True)

    # Interactive AI Dilemma Modal Banner
    if s.get("active_event"):
        ev = s["active_event"]
        st.warning(f"🚨 **BREAKING DILEMMA: {ev['title']}** — {ev['description']}")
        ec1, ec2 = st.columns(2)
        if ec1.button(f"⚡ {ev['option_a_label']}", use_container_width=True):
            s["buckeroos"] += int(ev.get("option_a_cash", 0))
            s["brand"] = min(100.0, max(0.0, s["brand"] + int(ev.get("option_a_brand", 0))))
            s["ticker_msg"] = ev.get("option_a_result", "Bold decision made!")
            s["log"].insert(0, f"W{s['week']}: {ev['title']} → {ev['option_a_result']}")
            s["active_event"] = None
            st.rerun()
        if ec2.button(f"🛡️ {ev['option_b_label']}", use_container_width=True):
            s["buckeroos"] += int(ev.get("option_b_cash", 0))
            s["brand"] = min(100.0, max(0.0, s["brand"] + int(ev.get("option_b_brand", 0))))
            s["ticker_msg"] = ev.get("option_b_result", "Safe decision made!")
            s["log"].insert(0, f"W{s['week']}: {ev['title']} → {ev['option_b_result']}")
            s["active_event"] = None
            st.rerun()

    if s["game_over"]:
        st.error(s["game_over"])
    if s["victory"]:
        st.success(s["victory"])

    # Metrics Row
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("BUCKEROOS", f"Ƀ{s['buckeroos']:,}", f"Ƀ{s['last_net']:+,}/wk")
    m2.metric("VALUATION", f"Ƀ{s['valuation']:,}", f"Ƀ{s['valuation']/100000:.2f}/sh")
    m3.metric("WEEK / QTR", f"W{s['week']} (Q{(s['week']-1)//12 + 1})")
    m4.metric("BRAND POWER", f"{s['brand']:.1f}%")
    m5.metric("LOCATIONS", f"{len(s['locations'])} {s['branch_label']}s")

    # Tabs
    t_map, t_ops, t_hq, t_fin, t_ai = st.tabs([
        "🗺️ INTERACTIVE CITY MAP",
        "🏪 STORE OPERATIONS",
        "🏢 HQ, R&D & C-SUITE",
        "📈 WALL ST, VC & M&A",
        "🧠 AI EXECUTIVE DESK",
    ])

    # TAB 1: ANIMATED PIXEL CITY MAP + INTERACTIVE DISTRICT INSPECTOR
    with t_map:
        map_col, insp_col = st.columns([1.8, 1])
        with map_col:
            render_interactive_city_canvas(s)
            # Interactive District Selector Buttons right below map
            d_btns = st.columns(len(s["districts"]))
            for idx, d in enumerate(s["districts"]):
                if d_btns[idx].button(d["name"].split(" ")[0], key=f"sel_d_{idx}", use_container_width=True):
                    s["selected_district"] = idx
                    st.rerun()

        with insp_col:
            d = s["districts"][s["selected_district"]]
            rival_here = s["rivals"][s["selected_district"] % len(s["rivals"])]
            owned_count = sum(1 for l in s["locations"] if l["district"] == d["name"])
            lease_cost = d["rent"] * 2

            st.markdown(f"""<div class='pixel-box'>
            <h3>📍 {d['name'].upper()}</h3>
            Weekly Rent: <b>Ƀ{d['rent']:,}</b><br>
            Foot Traffic: <b>{d['traffic']}/100</b><br>
            District Wealth: <b>{d['wealth']}/100</b><br>
            Rival Presence: <b style='color:#f87171;'>{rival_here['name']}</b><br>
            Your {s['branch_label']}s Here: <b style='color:#4ade80;'>{owned_count}</b>
            </div>""", unsafe_allow_html=True)

            if st.button(f"🏗️ LEASE {s['branch_label'].upper()} (Ƀ{lease_cost:,})", use_container_width=True):
                if s["buckeroos"] >= lease_cost:
                    s["buckeroos"] -= lease_cost
                    s["locations"].append({
                        "name": f"{d['name']} #{owned_count + 1}",
                        "district": d["name"],
                        "rent": d["rent"],
                        "traffic": d["traffic"],
                        "price": s["base_price"],
                        "quality": 65,
                        "staff": 2,
                        "marketing": 150,
                        "sold": 0,
                        "profit": 0,
                    })
                    s["ticker_msg"] = f"GRAND OPENING! {s['biz_name']} opened {d['name']} #{owned_count + 1}!"
                    st.rerun()
                else:
                    st.warning("Not enough Buckeroos!")

    # TAB 2: STORE / BRANCH MICRO-MANAGEMENT
    with t_ops:
        st.subheader(f"MANAGE YOUR {s['branch_label'].upper()}S")
        if not s["locations"]:
            st.info(f"No {s['branch_label']}s open yet! Select a district on the Interactive City Map to open your first location.")
        else:
            for i, loc in enumerate(s["locations"]):
                with st.expander(f"🏪 {loc['name']} — Net: Ƀ{loc['profit']:+,}/wk | Sold: {loc['sold']} units", expanded=True):
                    c1, c2, c3, c4, c5 = st.columns(5)
                    loc["price"] = c1.number_input("Price (Ƀ)", 1, 500, int(loc["price"]), key=f"pr_{i}")
                    loc["quality"] = c2.slider("Quality %", 10, 100, int(loc["quality"]), key=f"ql_{i}")
                    loc["marketing"] = c3.number_input("Ad Budget/wk", 0, 10000, int(loc["marketing"]), step=50, key=f"mk_{i}")
                    with c4:
                        st.write(f"Staff: **{loc['staff']}** (Ƀ{loc['staff']*220}/wk)")
                        bh, bf = st.columns(2)
                        if bh.button("+Hire", key=f"h_{i}"):
                            loc["staff"] += 1
                            st.rerun()
                        if bf.button("-Fire", key=f"f_{i}") and loc["staff"] > 1:
                            loc["staff"] -= 1
                            st.rerun()
                    with c5:
                        if st.button("🗑️ Close", key=f"cl_{i}"):
                            s["locations"].pop(i)
                            st.rerun()

    # TAB 3: HQ FLOORS, R&D LAB & C-SUITE
    with t_hq:
        col_f, col_e = st.columns(2)
        with col_f:
            st.subheader("🏢 HQ SKYSCRAPER FLOORS")
            for fl in reversed(s["hq_floors"]):
                st.markdown(f"<div class='pixel-box'>🧱 <b>{fl}</b></div>", unsafe_allow_html=True)

            rem_floors = [f for f in s["custom_floors"] if f not in s["hq_floors"]]
            if rem_floors:
                chosen_fl = st.selectbox("Select Floor to Construct (Ƀ4,000)", rem_floors)
                if st.button("🏗️ BUILD FLOOR (Ƀ4,000)"):
                    if s["buckeroos"] >= 4000:
                        s["buckeroos"] -= 4000
                        s["hq_floors"].append(chosen_fl)
                        s["ticker_msg"] = f"HQ EXPANSION: {s['biz_name']} constructed {chosen_fl}!"
                        st.rerun()
                    else:
                        st.warning("Need Ƀ4,000 Buckeroos!")

            st.subheader("🔬 R&D PRODUCT LAUNCH")
            if not s["rd_unlocked"]:
                st.write(f"Research **{s['secondary_product']}** to boost demand across all locations by +20%!")
                if st.button("🧪 RESEARCH & LAUNCH (Ƀ6,500)"):
                    if s["buckeroos"] >= 6500:
                        s["buckeroos"] -= 6500
                        s["rd_unlocked"] = True
                        s["ticker_msg"] = f"BREAKTHROUGH! {s['biz_name']} launches {s['secondary_product']}!"
                        st.rerun()
                    else:
                        st.warning("Need Ƀ6,500 Buckeroos!")
            else:
                st.success(f"✅ {s['secondary_product']} Active (+20% Global Demand)")

        with col_e:
            st.subheader("👔 C-SUITE EXECUTIVE TEAM")
            execs = {
                "COO": ("Elena Vance", 900, "+18% Staff Output Capacity"),
                "CFO": ("Marcus Sterling", 1000, "Unlocks Corporate Bonds"),
                "CMO": ("Sora Takahashi", 850, "+25% Marketing Brand Growth"),
                "CTO": ("Devon Brooks", 950, "+15% Product Quality Impact"),
            }
            for role, (ename, sal, perk) in execs.items():
                if s["c_suite"].get(role):
                    ca, cb = st.columns([3, 1])
                    ca.success(f"**{role}:** {ename} (Ƀ{sal}/wk) — {perk}")
                    if cb.button("Fire", key=f"fe_{role}"):
                        s["c_suite"][role] = None
                        st.rerun()
                else:
                    ca, cb = st.columns([3, 1])
                    ca.info(f"**{role}:** {ename} (Ƀ{sal}/wk) — {perk}")
                    if cb.button("Hire", key=f"he_{role}"):
                        s["c_suite"][role] = {"name": ename, "salary": sal}
                        st.rerun()

    # TAB 4: BANK, IPO, STOCK EXCHANGE, VENTURE CAPITAL & M&A
    with t_fin:
        f1, f2, f3 = st.columns(3)
        with f1:
            st.subheader("🏦 BANK & IPO")
            st.write(f"Debt: **Ƀ{s['loan']:,}** (2%/wk interest)")
            if st.button("Borrow Ƀ5,000"):
                s["buckeroos"] += 5000
                s["loan"] += 5000
                st.rerun()
            if st.button("Borrow Ƀ25,000"):
                s["buckeroos"] += 25000
                s["loan"] += 25000
                st.rerun()
            if s["loan"] > 0 and st.button("Repay Ƀ2,500"):
                pay = min(2500, s["loan"], max(0, s["buckeroos"]))
                s["buckeroos"] -= pay
                s["loan"] -= pay
                st.rerun()

            st.markdown("---")
            if not s["is_public"]:
                st.write("Go Public at **Ƀ25,000** valuation to raise massive capital:")
                if st.button("🔔 LAUNCH IPO (Sell 30%)"):
                    if s["valuation"] >= 25000:
                        raised = int(s["valuation"] * 0.30)
                        s["buckeroos"] += raised
                        s["ownership"] -= 30.0
                        s["is_public"] = True
                        s["ticker_msg"] = f"IPO BELL! {s['biz_name']} [{s['ticker']}] debuts on Wall St raising Ƀ{raised:,}!"
                        st.rerun()
                    else:
                        st.warning("Need Ƀ25,000 Valuation!")
            else:
                st.success(f"PUBLICLY TRADED [{s['ticker']}]")

        with f2:
            st.subheader("📊 RIVAL STOCKS & M&A")
            for idx, r in enumerate(s["rivals"]):
                own = s["stocks"].get(r["ticker"], 0)
                st.write(f"**{r['name']} [{r['ticker']}]** — Ƀ{r['price']}/sh (Own: {own})")
                sb1, sb2, sb3 = st.columns(3)
                if sb1.button("Buy 10", key=f"bs_{idx}"):
                    cost = int(r["price"] * 10)
                    if s["buckeroos"] >= cost:
                        s["buckeroos"] -= cost
                        s["stocks"][r["ticker"]] = own + 10
                        st.rerun()
                if sb2.button("Sell 10", key=f"ss_{idx}") and own >= 10:
                    s["buckeroos"] += int(r["price"] * 10)
                    s["stocks"][r["ticker"]] = own - 10
                    st.rerun()
                buyout_cost = int(r["price"] * 1500)
                if sb3.button(f"Buyout Ƀ{buyout_cost//1000}k", key=f"bo_{idx}"):
                    if s["buckeroos"] >= buyout_cost:
                        s["buckeroos"] -= buyout_cost
                        s["brand"] = min(100.0, s["brand"] + 20)
                        s["ticker_msg"] = f"HOSTILE TAKEOVER! {s['biz_name']} acquires {r['name']}!"
                        s["rivals"].pop(idx)
                        st.rerun()

        with f3:
            st.subheader("🚀 VENTURE CAPITAL")
            for idx, vc in enumerate(s["vc_market"]):
                st.markdown(f"<div class='pixel-box'><b>{vc['name']}</b> ({vc['risk']} Risk)<br>{vc['pitch']}<br>Ask: Ƀ{vc['ask']:,} for {vc['equity']}%</div>", unsafe_allow_html=True)
                if st.button(f"Fund Ƀ{vc['ask']:,}", key=f"vc_{idx}"):
                    if s["buckeroos"] >= vc["ask"]:
                        s["buckeroos"] -= vc["ask"]
                        s["vc_portfolio"].append({"name": vc["name"], "equity": vc["equity"], "current_val": vc["ask"]})
                        s["ticker_msg"] = f"VC DEAL: {s['biz_name']} invests Ƀ{vc['ask']:,} into {vc['name']}!"
                        s["vc_market"].pop(idx)
                        st.rerun()
            if s["vc_portfolio"]:
                st.write("**Your VC Portfolio:**")
                for p_idx, p in enumerate(s["vc_portfolio"]):
                    if st.button(f"Cash Out {p['name']} (Ƀ{p['current_val']:,})", key=f"exit_{p_idx}"):
                        s["buckeroos"] += p["current_val"]
                        s["vc_portfolio"].pop(p_idx)
                        st.rerun()

    # TAB 5: DO ANYTHING AI EXECUTIVE DESK
    with t_ai:
        st.subheader("🧠 AI EXECUTIVE COMMAND — DO LITERALLY ANYTHING")
        st.write("Type any wild idea, marketing stunt, rival sabotage, product pivot, or corporate deal—and Groq AI will simulate the exact outcome:")

        # Quick Inspiration Chips
        q1, q2, q3 = st.columns(3)
        preset = ""
        if q1.button("🎭 Leak Rival's Secret Recipe"):
            preset = f"Leak embarrassing internal memos from {s['rivals'][0]['name'] if s['rivals'] else 'our top rival'} to the press"
        if q2.button("🛸 Viral Celebrity Collab"):
            preset = f"Pay a mega-influencer to livestream using our {s['product_name']} for 24 hours straight"
        if q3.button("🕵️ Poach Rival Engineers"):
            preset = "Offer signing bonuses to poach top talent from our biggest competitor"

        order_text = st.text_input(
            "Executive Order",
            value=preset,
            placeholder="e.g., Host a midnight tournament at our flagship branch or launch an underground loyalty cult",
        )
        if st.button("⚡ EXECUTE AI ORDER", use_container_width=True) and order_text.strip():
            with st.spinner("Groq AI calculating market fallout & competitor reactions..."):
                try:
                    out = ai_judge_order(client, s, order_text.strip())
                    cash_d = int(out.get("buckeroos_change", 0))
                    brand_d = float(out.get("brand_change", 0))
                    mult = float(out.get("stock_multiplier", 1.0))
                    s["buckeroos"] += cash_d
                    s["brand"] = min(100.0, max(0.0, s["brand"] + brand_d))
                    s["valuation"] = int(s["valuation"] * mult)
                    s["ticker_msg"] = out.get("headline", "Executive order executed!")
                    s["log"].insert(0, f"W{s['week']}: {out.get('headline')} — {out.get('outcome_detail')} (Ƀ{cash_d:+,} | Brand {brand_d:+.0f}%)")
                    st.rerun()
                except Exception as e:
                    st.error(f"AI Error: {e}")

        st.markdown("### 📜 LIVE EXECUTIVE LOG")
        for entry in s["log"][:10]:
            st.markdown(f"<div class='pixel-box'>{entry}</div>", unsafe_allow_html=True)
