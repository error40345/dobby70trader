# 🤖 Advanced Crypto Telegram Bot

A feature-rich Telegram bot that provides real-time cryptocurrency data, market analysis, and AI-powered chat capabilities.

## ✨ Features

- 💰 **Real-time Crypto Prices** - Get live prices for any cryptocurrency
- 📊 **Market Analysis** - Detailed market data including market cap, volume, and sentiment
- 🔥 **Trending Coins** - See what's trending in the crypto world
- 📈 **Top Movers** - Track top gainers and losers in 24h
- 😱 **Fear & Greed Index** - Monitor market sentiment
- 🌍 **Global Market Stats** - Total market cap, volume, and dominance metrics
- 🤖 **AI-Powered Chat** - Ask questions about crypto and get intelligent responses
- ⚡ **Live Data** - All data comes with real timestamps

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- A Telegram Bot Token (get it from [@BotFather](https://t.me/botfather))
- (Optional) Firework AI API key for AI chat features

### Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/crypto-telegram-bot.git
cd crypto-telegram-bot
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
```

4. Edit `.env` and add your credentials:
```
BOT_TOKEN=your_telegram_bot_token_here
FIREWORK_API_KEY=your_firework_api_key_here
```

5. Run the bot:
```bash
python main.py
```

## 📱 Bot Commands

- `/start` - Welcome message and help
- `/commands` - Show all available commands
- `/price <coin>` - Get real-time price of any coin (e.g., `/price bitcoin`)
- `/market <coin>` - Full market analysis (e.g., `/market ethereum`)
- `/trending` - Top trending cryptocurrencies
- `/movers` - Top gainers and losers (24h)
- `/fear` - Fear & Greed Index
- `/global` - Global market statistics
- `/news` - Latest crypto buzz

You can also chat directly with the bot - just send any message and it will respond using AI!

## 🔧 Configuration

### Environment Variables

- `BOT_TOKEN` (required) - Your Telegram bot token from BotFather
- `FIREWORK_API_KEY` (optional) - API key for AI chat features. If not set, the bot will use fallback responses

### Port Configuration

The bot runs a Flask web server on port 8080 for health checks and webhook support. You can change this in `main.py` if needed.

## 📚 API Data Sources

This bot uses the following free APIs:
- [CoinGecko API](https://www.coingecko.com/api) - Cryptocurrency data
- [Alternative.me API](https://alternative.me/crypto/fear-and-greed-index/) - Fear & Greed Index
- [Firework AI](https://fireworks.ai/) - AI chat capabilities

## 🛠️ Development

### Project Structure

```
.
├── main.py              # Main bot application
├── requirements.txt     # Python dependencies
├── .env.example        # Environment variables template
├── .gitignore          # Git ignore file
└── README.md           # This file
```

### Running in Development

The bot automatically runs in polling mode, which is perfect for development and testing.

### Webhook Mode (Production)

For production deployments, you can configure webhook mode by setting up the `/webhook` endpoint with your hosting provider.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Thanks to CoinGecko for providing free cryptocurrency data
- Thanks to Firework AI for AI capabilities
- Built with [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot)

## ⚠️ Disclaimer

This bot is for informational purposes only. Cryptocurrency investments carry risk. Always do your own research before making investment decisions.
