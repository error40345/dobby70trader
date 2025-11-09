import os
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from flask import Flask, request
from threading import Thread
import time

BOT_TOKEN = os.getenv("BOT_TOKEN")
FIREWORK_API_KEY = os.getenv("FIREWORK_API_KEY")

# --- Web Server for Keep-Alive ---
app_web = Flask(__name__)

@app_web.route('/')
def home():
    return "🤖 Bot is alive!"

@app_web.route('/ping')
def ping():
    return "pong"

@app_web.route('/health')
def health():
    return {"status": "healthy", "bot": "running"}

@app_web.route('/webhook', methods=['POST'])
def webhook():
    """Webhook endpoint for Telegram"""
    try:
        import json
        import asyncio
        update = request.get_json()
        if update:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            from telegram import Update
            telegram_update = Update.de_json(update, app.bot)
            loop.run_until_complete(app.process_update(telegram_update))
            loop.close()
        return "OK"
    except Exception as e:
        print(f"Webhook error: {e}")
        return "ERROR", 500

def run():
    app_web.run(host='0.0.0.0', port=8080, debug=False)

def keep_alive():
    Thread(target=run).start()

keep_alive()

# --- Crypto Price ---
def get_price(symbol='bitcoin'):
    timestamp = int(time.time())
    url = f'https://api.coingecko.com/api/v3/simple/price?ids={symbol}&vs_currencies=usd&include_24hr_change=true&include_last_updated_at=true&_t={timestamp}'
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if symbol not in data:
            return f"❌ Coin '{symbol}' not found. Try: bitcoin, ethereum, dogecoin, etc."

        price = data[symbol]['usd']
        change = data[symbol].get('usd_24h_change', 0)
        last_updated = data[symbol].get('last_updated_at', timestamp)

        change_emoji = "📈" if change > 0 else "📉" if change < 0 else "➡️"

        from datetime import datetime
        update_time = datetime.fromtimestamp(last_updated).strftime('%H:%M:%S')

        return f"💰 {symbol.title()}: ${price:,.2f} {change_emoji} {change:+.2f}% (24h)\n⏰ Last updated: {update_time}"
    except requests.exceptions.RequestException:
        return f"❌ Network error fetching price for {symbol}. Please try again."
    except Exception:
        return f"❌ Error fetching price for {symbol}. Try: /price bitcoin"

# --- Get Market Data ---
def get_market_data(symbol='bitcoin'):
    timestamp = int(time.time())
    url = f'https://api.coingecko.com/api/v3/coins/{symbol}?_t={timestamp}'
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if 'error' in data:
            return f"❌ Coin '{symbol}' not found. Try: bitcoin, ethereum, solana, etc."

        price = data['market_data']['current_price']['usd']
        market_cap = data['market_data'].get('market_cap', {}).get('usd', 0)
        volume = data['market_data'].get('total_volume', {}).get('usd', 0)
        change_24h = data['market_data'].get('price_change_percentage_24h', 0)
        sentiment = data.get('sentiment_votes_up_percentage', 50)

        change_emoji = "📈" if change_24h > 0 else "📉" if change_24h < 0 else "➡️"
        sentiment_emoji = "😊" if sentiment > 60 else "😐" if sentiment > 40 else "😔"

        return f"""📊 **{data['name']} ({data['symbol'].upper()})**
💰 Price: ${price:,.2f} {change_emoji} {change_24h:+.2f}%
🏛️ Market Cap: ${market_cap:,.0f}
📈 Volume (24h): ${volume:,.0f}
{sentiment_emoji} Sentiment: {sentiment:.0f}% bullish"""
    except requests.exceptions.RequestException:
        return f"❌ Network error fetching market data for {symbol}"
    except Exception:
        return f"❌ Error fetching market data for {symbol}. Try: bitcoin, ethereum, etc."

# --- Get Trending Coins ---
def get_trending():
    timestamp = int(time.time())
    url = f'https://api.coingecko.com/api/v3/search/trending?_t={timestamp}'
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        result = "🔥 **Trending Cryptocurrencies:**\n"
        for i, item in enumerate(data['coins'][:7], 1):
            coin = item['item']
            result += f"{i}. {coin['name']} ({coin['symbol']}) - Rank #{coin['market_cap_rank']}\n"
        
        return result
    except:
        return "❌ Error fetching trending coins"

# --- Get Fear & Greed Index ---
def get_fear_greed_index():
    try:
        response = requests.get('https://api.alternative.me/fng/', timeout=10)
        response.raise_for_status()
        data = response.json()
        
        value = int(data['data'][0]['value'])
        classification = data['data'][0]['value_classification']
        
        emoji_map = {
            'Extreme Fear': '😱',
            'Fear': '😨',
            'Neutral': '😐',
            'Greed': '🤑',
            'Extreme Greed': '🤯'
        }
        
        emoji = emoji_map.get(classification, '📊')
        
        return f"{emoji} **Fear & Greed Index:** {value}/100 - {classification}"
    except:
        return "❌ Error fetching Fear & Greed Index"

# --- Get Global Market Stats ---
def get_global_stats():
    timestamp = int(time.time())
    url = f'https://api.coingecko.com/api/v3/global?_t={timestamp}'
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        global_data = data['data']
        total_market_cap = global_data['total_market_cap']['usd']
        total_volume = global_data['total_volume']['usd']
        btc_dominance = global_data['market_cap_percentage']['btc']
        eth_dominance = global_data['market_cap_percentage']['eth']
        
        return f"""🌍 **Global Crypto Market:**
💰 Total Market Cap: ${total_market_cap:,.0f}
📈 24h Volume: ${total_volume:,.0f}
₿ BTC Dominance: {btc_dominance:.1f}%
Ξ ETH Dominance: {eth_dominance:.1f}%"""
    except:
        return "❌ Error fetching global market stats"

# --- Get Top Gainers/Losers ---
def get_top_movers():
    timestamp = int(time.time())
    url = f'https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=100&page=1&sparkline=false&price_change_percentage=24h&_t={timestamp}'
    try:
        response = requests.get(url, timeout=10)
        data = response.json()

        gainers = sorted([coin for coin in data if coin['price_change_percentage_24h'] and coin['price_change_percentage_24h'] > 0], 
                        key=lambda x: x['price_change_percentage_24h'], reverse=True)[:5]
        losers = sorted([coin for coin in data if coin['price_change_percentage_24h'] and coin['price_change_percentage_24h'] < 0], 
                       key=lambda x: x['price_change_percentage_24h'])[:5]

        result = "🚀 **Top Gainers (24h):**\n"
        for i, coin in enumerate(gainers, 1):
            result += f"{i}. {coin['name']} ({coin['symbol'].upper()}) +{coin['price_change_percentage_24h']:.2f}%\n"

        result += "\n📉 **Top Losers (24h):**\n"
        for i, coin in enumerate(losers, 1):
            result += f"{i}. {coin['name']} ({coin['symbol'].upper()}) {coin['price_change_percentage_24h']:.2f}%\n"

        return result
    except:
        return "❌ Error fetching market movers"

# --- Get Crypto News ---
def get_crypto_news():
    try:
        trending_data = get_trending()
        fear_data = get_fear_greed_index()
        return f"📰 **Latest Crypto Buzz:**\n\n{trending_data}\n\n{fear_data}"
    except:
        return "❌ Error fetching crypto news"

# --- AI Reply using Firework API ---
def get_sentient_reply(prompt):
    if not FIREWORK_API_KEY:
        return "🤖 Please set your FIREWORK_API_KEY to use AI features!"

    headers = {
        "Authorization": f"Bearer {FIREWORK_API_KEY}",
        "Content-Type": "application/json"
    }
    market_context = ""
    try:
        fear_greed = get_fear_greed_index()
        global_stats = get_global_stats()
        market_context = f"\n\nCurrent Market Context:\n{fear_greed}\n{global_stats}"
    except:
        pass

    payload = {
        "model": "accounts/fireworks/models/llama-v3p1-70b-instruct",
        "messages": [
            {
                "role": "system",
                "content": f"You are an expert crypto assistant with access to live market data. Answer questions about cryptocurrency, blockchain, and DeFi in a friendly and informative way. Use emojis appropriately. Keep responses concise but informative.{market_context}"
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_tokens": 200
    }
    try:
        res = requests.post("https://api.fireworks.ai/inference/v1/chat/completions", json=payload, headers=headers, timeout=10)
        if res.status_code == 200:
            return res.json().get("choices", [{}])[0].get("message", {}).get("content", "⚠️ No reply from AI.")
        else:
            return f"⚠️ API returned status {res.status_code}. Using fallback response."
    except requests.exceptions.RequestException:
        prompt_lower = prompt.lower()
        if "trending" in prompt_lower:
            return get_trending()
        elif "fear" in prompt_lower or "greed" in prompt_lower:
            return get_fear_greed_index()
        elif "global" in prompt_lower or "market cap" in prompt_lower:
            return get_global_stats()
        elif "bitcoin" in prompt_lower or "btc" in prompt_lower:
            return get_market_data('bitcoin')
        elif "ethereum" in prompt_lower or "eth" in prompt_lower:
            return get_market_data('ethereum')
        elif "price" in prompt_lower:
            return "💰 Use /price <coin> for prices or /market <coin> for full analysis!"
        else:
            return "🤖 Try: /trending, /fear, /global, /market bitcoin, or ask me anything! (AI temporarily offline)"
    except Exception as e:
        return f"⚠️ Unexpected error: {str(e)}"

# --- Telegram Handlers ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_msg = """🚀 **Welcome to Advanced Crypto Bot!**

📱 **Quick Commands Menu:**
Type / to see all available commands!

🔥 **Live Data Commands:**
/price bitcoin - Real-time price with timestamp
/market ethereum - Full market analysis
/trending - Top trending coins right now
/movers - Top gainers & losers (24h)
/fear - Fear & Greed Index
/global - Live global market stats
/news - Latest crypto buzz

💬 **Smart Chat:**
Just ask me anything! Examples:
• "What's Bitcoin price?"
• "Explain DeFi to me"
• "Should I invest in Ethereum?"

⚡ All data is LIVE with real timestamps!
🤖 Powered by AI for smart responses!"""
    await update.message.reply_text(welcome_msg, parse_mode='Markdown')

async def commands(update: Update, context: ContextTypes.DEFAULT_TYPE):
    commands_list = """📢 **Available Commands:**
- /start - Welcome message and help
- /commands - Show all available commands
- /price <coin> - Get real-time price of any coin
- /market <coin> - Full market analysis of any coin
- /trending - Top trending cryptocurrencies
- /movers - Top gainers and losers (24h)
- /fear - Fear & Greed Index
- /global - Global market statistics
- /news - Latest crypto news and buzz"""
    await update.message.reply_text(commands_list, parse_mode='Markdown')

async def price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    coin = context.args[0] if context.args else 'bitcoin'
    msg = get_price(coin.lower())
    await update.message.reply_text(msg)

async def market(update: Update, context: ContextTypes.DEFAULT_TYPE):
    coin = context.args[0] if context.args else 'bitcoin'
    msg = get_market_data(coin.lower())
    await update.message.reply_text(msg, parse_mode='Markdown')

async def trending(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = get_trending()
    await update.message.reply_text(msg, parse_mode='Markdown')

async def fear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = get_fear_greed_index()
    await update.message.reply_text(msg, parse_mode='Markdown')

async def global_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = get_global_stats()
    await update.message.reply_text(msg, parse_mode='Markdown')

async def movers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = get_top_movers()
    await update.message.reply_text(msg, parse_mode='Markdown')

async def news(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = get_crypto_news()
    await update.message.reply_text(msg, parse_mode='Markdown')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_input = update.message.text
    reply = get_sentient_reply(user_input)
    await update.message.reply_text(reply)

# --- Setup Bot ---
async def post_init(application):
    """Set bot commands for the menu"""
    commands = [
        ("start", "Welcome message and help"),
        ("commands", "Show all available commands"),
        ("price", "Get real-time price of any coin"),
        ("market", "Full market analysis of any coin"),
        ("trending", "Top trending cryptocurrencies"),
        ("movers", "Top gainers and losers (24h)"),
        ("fear", "Fear & Greed Index"),
        ("global", "Global market statistics"),
        ("news", "Latest crypto news and buzz")
    ]
    await application.bot.set_my_commands(commands)

app = ApplicationBuilder().token(BOT_TOKEN).post_init(post_init).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("commands", commands))
app.add_handler(CommandHandler("price", price))
app.add_handler(CommandHandler("market", market))
app.add_handler(CommandHandler("trending", trending))
app.add_handler(CommandHandler("movers", movers))
app.add_handler(CommandHandler("fear", fear))
app.add_handler(CommandHandler("global", global_cmd))
app.add_handler(CommandHandler("news", news))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

print("🚀 Bot is running...")

# Simple polling mode
def run_bot():
    """Run bot in polling mode"""
    while True:
        try:
            print("Starting Telegram bot polling...")
            app.run_polling(drop_pending_updates=True)
        except Exception as e:
            print(f"❌ Bot stopped with error: {e}")
            print("🔄 Restarting in 10 seconds...")
            time.sleep(10)

# Start the bot
if __name__ == "__main__":
    run_bot()
