# api/ai.py
from http.server import BaseHTTPRequestHandler
import json
import os
import random
from groq import Groq

GROQ_MODELS = ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"]

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(content_length).decode("utf-8"))
        action_type = body.get("type", "industry")

        api_key = os.environ.get("GROQ_API_KEY", "").strip()
        if not api_key:
            self._send_json(500, {"error": "GROQ_API_KEY not set in Vercel Environment Variables"})
            return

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
                self._send_json(200, data)
                return
            except Exception as e:
                last_err = e
                continue

        self._send_json(500, {"error": str(last_err)})

    def _send_json(self, status: int, payload: dict):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode("utf-8"))
