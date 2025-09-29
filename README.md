# Hedging Bot

A FastAPI + Telegram bot for cryptocurrency hedging operations.

## Setup

1. Install dependencies:
\`\`\`bash
pip install -r requirements.txt
\`\`\`

2. Create `.env` file from `.env.example` and add your Telegram bot token

3. Run the FastAPI server:
\`\`\`bash
uvicorn app.main:app --reload
\`\`\`

4. Run the Telegram bot:
\`\`\`bash
python app/telegram_bot.py
\`\`\`

## Usage

- FastAPI health check: `http://127.0.0.1:8000/health`
- Telegram bot: Send `/start` command

## Project Structure

\`\`\`
hedging-bot/
├── app/
│   ├── main.py          # FastAPI application
│   ├── telegram_bot.py  # Telegram bot
│   ├── utils/           # Helper functions
│   └── risk/            # Hedging calculations
├── requirements.txt     # Dependencies
├── .env.example        # Environment variables template
└── README.md           # This file
\`\`\`

## Next Steps

- Add BTC price fetching from exchange API
- Implement hedging calculation logic
- Add risk management features
