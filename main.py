from fastapi import FastAPI, HTTPException
import requests
from datetime import datetime

app = FastAPI()

# Simple rate limiting
request_count = {}

def rate_limit(user="default"):
    minute = datetime.now().minute

    if user not in request_count:
        request_count[user] = {"count": 1, "minute": minute}
    else:
        if request_count[user]["minute"] == minute:
            request_count[user]["count"] += 1
        else:
            request_count[user] = {"count": 1, "minute": minute}

    if request_count[user]["count"] > 5:
        raise HTTPException(status_code=429, detail="Too many requests")


def generate_report(sector, data):
    return f"""
# 📊 Market Analysis Report: {sector.title()}

## 📰 Current Trends
{data[:300]}

## 📈 Opportunities
- Growth potential in {sector}
- Increasing demand
- Investment opportunities

## ⚠️ Risks
- Market fluctuations
- Policy changes

## 💡 Conclusion
{sector.title()} sector shows promising future in India.
"""


@app.get("/analyze/{sector}")
def analyze(sector: str):
    try:
        rate_limit()

        url = f"https://api.duckduckgo.com/?q={sector}+market+india&format=json"
        response = requests.get(url)
        data = response.json()

        text = data.get("AbstractText", "No data available")

        report = generate_report(sector, text)

        return {
            "sector": sector,
            "report": report
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
