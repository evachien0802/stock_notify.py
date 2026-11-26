import os
import requests
import yfinance as yf
from datetime import datetime

# 從 GitHub Secrets 讀取敏感資訊
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

# 指定股票代號（台積電為 2330.TW，若要加其他股票可放在清單中）
STOCK_LIST = [
    {"symbol": "2330.TW", "name": "台積電"}
]

def get_stock_info(symbol, name):
    stock = yf.Ticker(symbol)
    # 抓取近 5 天的歷史資料，確保能計算與前一日的漲跌
    hist = stock.history(period="5d")
    
    if len(hist) < 2:
        return f"⚠️ {name} ({symbol}) 無法取得足夠的交易資料"
    
    latest = hist.iloc[-1]
    prev = hist.iloc[-2]
    
    close_price = latest['Close']
    prev_close = prev['Close']
    change = close_price - prev_close
    change_pct = (change / prev_close) * 100
    
    # 判斷漲跌符號（台股習慣紅漲綠跌）
    if change > 0:
        trend = f"🔴 ▲ +{change:.2f} (+{change_pct:.2f}%)"
    elif change < 0:
        trend = f"🟢 ▼ {change:.2f} ({change_pct:.2f}%)"
    else:
        trend = "⚪ ▬ 0.00 (0.00%)"
        
    date_str = latest.name.strftime('%Y-%m-%d')
    
    msg = (
        f"📈 **{name} ({symbol}) 每日股價通知**\n"
        f"📅 資料日期：{date_str}\n"
        f"💰 收盤價：**{close_price:.2f} 元**\n"
        f"📊 漲跌幅：{trend}"
    )
    return msg

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown"
    }
    response = requests.post(url, json=payload)
    if response.status_code != 200:
        print(f"發送失敗: {response.text}")
    else:
        print("Telegram 通知發送成功！")

if __name__ == "__main__":
    messages = []
    for item in STOCK_LIST:
        messages.append(get_stock_info(item["symbol"], item["name"]))
    
    final_message = "\n\n".join(messages)
    send_telegram_message(final_message)
