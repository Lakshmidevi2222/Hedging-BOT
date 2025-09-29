import os
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from dotenv import load_dotenv

# --- Load Environment Variables ---
load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# --- Portfolio Data (in-memory) ---
portfolio = {
    "btc": 0.0,
    "avg_entry": 0.0,
    "realized_pnl": 0.0,
    "stop_loss": None,
    "take_profit": None
}

# --- Fetch BTC Price ---
def get_btc_price():
    url = "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"
    response = requests.get(url, timeout=10)
    data = response.json()
    return float(data["price"])

# --- START Command ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hedging Bot Ready! 🚀\n"
        "Commands:\n"
        "/price → Check BTC price\n"
        "/buy <amount> → Buy BTC\n"
        "/sell <amount> → Sell BTC\n"
        "/portfolio → Show portfolio\n"
        "/exposure → Show potential loss\n"
        "/net → Show net PnL\n"
        "/stoploss <price> → Set Stop-Loss\n"
        "/takeprofit <price> → Set Take-Profit"
    )

# --- PRICE Command ---
async def price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        btc_price = get_btc_price()
        await update.message.reply_text(f"💰 Current BTC/USDT Price: ${btc_price:,.2f}")
    except Exception as e:
        await update.message.reply_text(f"⚠️ Error fetching price: {e}")

# --- BUY Command ---
async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not context.args:
            await update.message.reply_text("Usage: /buy <amount>")
            return
        amount = float(context.args[0])
        btc_price = get_btc_price()

        total_cost = portfolio["avg_entry"] * portfolio["btc"]
        total_cost += btc_price * amount
        portfolio["btc"] += amount
        portfolio["avg_entry"] = total_cost / portfolio["btc"]

        await update.message.reply_text(
            f"✅ Bought {amount} BTC at ${btc_price:,.2f}\n"
            f"📊 New Avg Entry: ${portfolio['avg_entry']:,.2f}, Total BTC: {portfolio['btc']:.4f}"
        )
    except Exception as e:
        await update.message.reply_text(f"⚠️ Error in buy: {e}")

# --- SELL Command ---
async def sell(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not context.args:
            await update.message.reply_text("Usage: /sell <amount>")
            return
        amount = float(context.args[0])
        if amount > round(portfolio["btc"], 8):
            await update.message.reply_text("⚠️ Not enough BTC to sell.")
            return

        btc_price = get_btc_price()
        sell_value = btc_price * amount
        cost_basis = portfolio["avg_entry"] * amount
        profit_loss = sell_value - cost_basis

        portfolio["btc"] -= amount
        portfolio["realized_pnl"] += profit_loss

        if portfolio["btc"] == 0:
            portfolio["avg_entry"] = 0
            portfolio["stop_loss"] = None
            portfolio["take_profit"] = None

        await update.message.reply_text(
            f"✅ Sold {amount} BTC at ${btc_price:,.2f}\n"
            f"💵 Realized PnL: {'🟢' if profit_loss>=0 else '🔴'} ${profit_loss:,.2f}\n"
            f"📊 Remaining BTC: {portfolio['btc']:.4f}"
        )
    except Exception as e:
        await update.message.reply_text(f"⚠️ Error in sell: {e}")

# --- PORTFOLIO Command ---
async def portfolio_summary(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        btc_price = get_btc_price()
        holdings = portfolio["btc"]
        avg_entry = portfolio["avg_entry"]
        realized_pnl = portfolio["realized_pnl"]
        current_value = holdings * btc_price
        unrealized_pnl = (btc_price - avg_entry) * holdings if holdings > 0 else 0

        await update.message.reply_text(
            f"📊 Portfolio Summary:\n"
            f"• BTC Holdings: {holdings:.4f} BTC\n"
            f"• Avg Entry: ${avg_entry:,.2f}\n"
            f"• Current Price: ${btc_price:,.2f}\n"
            f"• Current Value: ${current_value:,.2f}\n"
            f"• Unrealized PnL: {'🟢' if unrealized_pnl>=0 else '🔴'} ${unrealized_pnl:,.2f}\n"
            f"• Realized PnL: {'🟢' if realized_pnl>=0 else '🔴'} ${realized_pnl:,.2f}\n"
            f"• Stop-Loss: {portfolio['stop_loss'] if portfolio['stop_loss'] else 'Not Set'}\n"
            f"• Take-Profit: {portfolio['take_profit'] if portfolio['take_profit'] else 'Not Set'}"
        )
    except Exception as e:
        await update.message.reply_text(f"⚠️ Error in portfolio: {e}")

# --- EXPOSURE Command ---
async def exposure(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        btc_price = get_btc_price()
        holdings = portfolio["btc"]
        avg_entry = portfolio["avg_entry"]
        potential_loss = (avg_entry - btc_price) * holdings if holdings > 0 else 0

        await update.message.reply_text(
            f"⚠️ Exposure:\n"
            f"• BTC Holdings: {holdings:.4f} BTC\n"
            f"• Avg Entry: ${avg_entry:,.2f}\n"
            f"• Current Price: ${btc_price:,.2f}\n"
            f"• Potential Loss: ${potential_loss:,.2f}"
        )
    except Exception as e:
        await update.message.reply_text(f"⚠️ Error in exposure: {e}")

# --- NET Command ---
async def net(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        btc_price = get_btc_price()
        holdings = portfolio["btc"]
        avg_entry = portfolio["avg_entry"]
        unrealized_pnl = (btc_price - avg_entry) * holdings if holdings > 0 else 0
        realized_pnl = portfolio["realized_pnl"]
        net_pnl = unrealized_pnl + realized_pnl

        await update.message.reply_text(
            f"📊 Net PnL:\n"
            f"• Unrealized PnL: ${unrealized_pnl:,.2f}\n"
            f"• Realized PnL: ${realized_pnl:,.2f}\n"
            f"• Net PnL: ${net_pnl:,.2f}"
        )
    except Exception as e:
        await update.message.reply_text(f"⚠️ Error in net: {e}")

# --- Set Stop-Loss ---
async def set_stop_loss(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /stoploss <price>")
        return
    price = float(context.args[0])
    portfolio["stop_loss"] = price
    await update.message.reply_text(f"🛑 Stop-Loss set at ${price:,.2f}")

# --- Set Take-Profit ---
async def set_take_profit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /takeprofit <price>")
        return
    price = float(context.args[0])
    portfolio["take_profit"] = price
    await update.message.reply_text(f"💰 Take-Profit set at ${price:,.2f}")

# --- Auto-Sell Check ---
def check_auto_sell():
    btc_price = get_btc_price()
    sold = False

    if portfolio["btc"] > 0:
        # Stop-Loss
        if portfolio["stop_loss"] and btc_price <= portfolio["stop_loss"]:
            amount = portfolio["btc"]
            profit_loss = (btc_price - portfolio["avg_entry"]) * amount
            portfolio["btc"] = 0
            portfolio["avg_entry"] = 0
            portfolio["realized_pnl"] += profit_loss
            portfolio["stop_loss"] = None
            portfolio["take_profit"] = None
            sold = True

        # Take-Profit
        elif portfolio["take_profit"] and btc_price >= portfolio["take_profit"]:
            amount = portfolio["btc"]
            profit_loss = (btc_price - portfolio["avg_entry"]) * amount
            portfolio["btc"] = 0
            portfolio["avg_entry"] = 0
            portfolio["realized_pnl"] += profit_loss
            portfolio["stop_loss"] = None
            portfolio["take_profit"] = None
            sold = True

    return sold, btc_price

# --- Periodic Monitoring ---
async def monitor_prices(context: ContextTypes.DEFAULT_TYPE):
    sold, price = check_auto_sell()
    if sold:
        print(f"Auto-sell executed at ${price:,.2f}")
        # Optional: send Telegram message to yourself
        # await context.bot.send_message(chat_id=YOUR_CHAT_ID, text=f"Auto-sell executed at ${price:,.2f}")

# --- MAIN ---
def main():
    print("🚀 Bot started... listening for commands")
    
    app = Application.builder().token(TOKEN).build()

    # Command Handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("price", price))
    app.add_handler(CommandHandler("buy", buy))
    app.add_handler(CommandHandler("sell", sell))
    app.add_handler(CommandHandler("portfolio", portfolio_summary))
    app.add_handler(CommandHandler("exposure", exposure))
    app.add_handler(CommandHandler("net", net))
    app.add_handler(CommandHandler("stoploss", set_stop_loss))
    app.add_handler(CommandHandler("takeprofit", set_take_profit))

    # JobQueue for periodic monitoring
    app.job_queue.run_repeating(monitor_prices, interval=5, first=5)

    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
