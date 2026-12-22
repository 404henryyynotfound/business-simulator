# api/index.py
import json
import os
import random
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from groq import Groq

app = FastAPI()

GROQ_MODELS = ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"]

@app.post("/api/ai")
async def ai_endpoint(request: Request):
    body = await request.json()
    action_type = body.get("type", "industry")

    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        return JSONResponse(
            status_code=500,
            content={"error": "GROQ_API_KEY not set in Vercel Environment Variables"},
        )

    client = Groq(api_key=api_key)
    seed = random.randint(1000, 99999)

    if action_type == "industry":
        biz_name = body.get("biz_name", "My Company")
        concept = body.get("concept", "General business")
        prompt = f"""
        Seed #{seed}. Build a completely unique business world for 'Business Simulator 2026' (inspired by Coffee Inc 2).
        Player founded '{biz_name}': '{concept}'.
        Return ONLY valid JSON with:
        - "ticker": 3-4 uppercase letter stock symbol
        - "product_name": core product or service name
        - "secondary_product": upscale R&D add-on product
        - "base_price": integer price in Buckeroos (10 to 95)
        - "unit_cost": integer production cost (25-45% of base_price)
        - "branch_label": single location name (e.g. "Cafe", "Studio", "Clinic", "Branch")
        - "rivals": list of 3 distinct rivals, each {{"name": str, "ticker": str, "price": float, "ceo": str}}
        - "custom_floors": list of 4 specialized HQ floor names for this industry
        - "vc_startups": list of 3 startups seeking funding, each {{"name": str, "pitch": str, "ask": int, "equity": int}}
        - "opening_headline": punchy 1-sentence news ticker headline
        """
    elif action_type == "crisis":
        state = body.get("state", {})
        prompt = f"""
        Seed #{seed}. Generate a unique weekly business dilemma for {json.dumps(state)}.
        Return ONLY valid JSON with:
        - "title": short event title
        - "description": 2-sentence situation requiring a CEO decision
        - "option_a_label": short aggressive/risky action label
        - "option_a_cash": integer cash change (-2500 to +5000)
        - "option_a_brand": integer brand change (-10 to +15)
        - "option_a_result": 1-sentence result summary
        - "option_b_label": short safe/defensive action label
        - "option_b_cash": integer cash change (-1000 to +2000)
        - "option_b_brand": integer brand change (-5 to +8)
        - "option_b_result": 1-sentence result summary
        """
    else:
        state = body.get("state", {})
        order = body.get("order", "")
        prompt = f"""
        You are the dynamic AI Game Master of 'Business Simulator 2026'.
        Company state: {json.dumps(state)}
        CEO Executive Order: "{order}"
        Judge realism, risk, and payoff. Return ONLY valid JSON with:
        - "buckeroos_change": integer cash gain or loss (-4000 to +12000)
        - "brand_change": integer from -15 to +22
        - "stock_multiplier": float from 0.82 to 1.28
        - "headline": 1-sentence retro news ticker headline
        - "outcome_detail": 2-sentence story of what happened and market reaction
        """

    last_err = None
    for model_id in GROQ_MODELS:
        try:
            res = client.chat.completions.create(
                model=model_id,
                messages=[
                    {"role": "system", "content": "You are a creative video game engine. Always return strict JSON."},
                    {"role": "user", "content": prompt},
                ],
                response_format={"type": "json_object"},
                temperature=0.85,
            )
            data = json.loads(res.choices[0].message.content)
            return JSONResponse(status_code=200, content=data)
        except Exception as e:
            last_err = e
            continue

    return JSONResponse(status_code=500, content={"error": str(last_err)})
