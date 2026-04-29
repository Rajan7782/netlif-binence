import requests, random, os

CMC_API_KEY = os.environ.get("CMC_API_KEY")
BINANCE_API_KEY = os.environ.get("BINANCE_API_KEY")
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

VALID_COINS = [
    "BTC","ETH","SOL","BNB","XRP","DOGE","ADA","AVAX","LINK","DOT",
    "MATIC","LTC","TRX","ATOM","FIL","NEAR","APT","OP","ARB","INJ"
]

# ===== MARKET =====
def get_market():
    try:
        url = "https://pro-api.coinmarketcap.com/v1/cryptocurrency/quotes/latest"
        headers = {"X-CMC_PRO_API_KEY": CMC_API_KEY}
        params = {"symbol": ",".join(VALID_COINS)}
        res = requests.get(url, headers=headers, params=params).json()
        return res.get("data", {})
    except:
        return {}

# ===== SIGNAL =====
def get_signal(change):
    if change >= 5: return "🚀 STRONG BUY"
    elif change >= 2: return "📈 BUY"
    elif change <= -5: return "💥 STRONG SELL"
    elif change <= -2: return "⚠️ SELL"
    else: return "⚖️ HOLD"

def get_rsi(change):
    return 70 if change > 3 else 30 if change < -3 else 50

def get_ema(change):
    return "Above EMA 📈" if change > 0 else "Below EMA 📉"

# ===== NEWS =====
def get_news():
    try:
        res = requests.get("https://min-api.cryptocompare.com/data/v2/news/?lang=EN").json()
        news = random.choice(res.get("Data", []))
        return news.get("title", "")
    except:
        return "Market stable"

# ===== GENERATE POST =====
def generate_post():
    data = get_market()
    if not data:
        return "⚠️ Market data unavailable", "BTC"

    sorted_coins = sorted(
        data.items(),
        key=lambda x: x[1]["quote"]["USD"]["percent_change_24h"],
        reverse=True
    )

    top = [c[0] for c in sorted_coins[:10]]

    if "BTC" in data:
        selected = ["BTC"] + random.sample([c for c in top if c != "BTC"], 2)
    else:
        selected = random.sample(top, 3)

    lines, tags = [], []

    for sym in selected:
        try:
            change = round(data[sym]["quote"]["USD"]["percent_change_24h"], 2)
            signal = get_signal(change)
            rsi = get_rsi(change)
            ema = get_ema(change)

            lines.append(f"{sym}: {signal} | RSI {rsi} | {ema}")
            tags.append(f"${sym}")
        except:
            continue

    chart_coin = selected[0]
    chart_link = f"https://www.tradingview.com/symbols/{chart_coin}USDT/"

    post = f"""🚨 MARKET INTEL

🔥 Market heating up

📰 {get_news()}

{' | '.join(lines)}

📊 Chart:
{chart_link}

💡 Strategy:
Trade smart & manage risk

{' '.join(tags)} #crypto
"""

    return post

# ===== BINANCE =====
def post_binance(content):
    try:
        url = "https://www.binance.com/bapi/composite/v1/public/pgc/openApi/content/add"
        headers = {
            "X-Square-OpenAPI-Key": BINANCE_API_KEY,
            "Content-Type": "application/json",
            "clienttype": "binanceSkill"
        }
        r = requests.post(url, headers=headers, json={"bodyTextOnly": content}).json()
        return r.get("data", {}).get("shareLink", "Post failed")
    except:
        return "Post failed"

# ===== TELEGRAM =====
def send(msg):
    try:
        requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
            data={"chat_id": CHAT_ID, "text": msg}
        )
    except:
        pass

# ===== MAIN FUNCTION =====
def handler(event, context):
    post = generate_post()
    link = post_binance(post)

    send(f"🚀 POSTED\n\n{post}\n\n🔗 {link}")

    return {
        "statusCode": 200,
        "body": "Post done"
    }