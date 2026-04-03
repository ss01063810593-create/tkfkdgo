from flask import Flask, render_template, request, redirect
import sqlite3
import requests
from datetime import datetime

app = Flask(__name__)

# 🔗 카카오페이 링크
KAKAOPAY_LINK = "https://qr.kakaopay.com/FbBtiEm15"

# 🔗 디스코드 웹훅
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1489580922528333905/haJmnakcMqeuV7a3jbx4l1XZB_IT3xNb5cE9yLplp2EzttjYwRjmn_HOm4QKxim15JP5"

# 🔗 카카오 Access Token
KAKAO_ACCESS_TOKEN = "42775c07dea436ebcc5c8f58e20cf574"

# ✅ DB 생성
def init_db():
    conn = sqlite3.connect("donations.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS donations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            amount INTEGER,
            time TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ✅ 디스코드 알림
def send_discord(name, amount):
    data = {
        "content": f"💖 {name}님이 {amount}원 후원했습니다!"
    }
    try:
        requests.post(DISCORD_WEBHOOK_URL, json=data)
    except:
        pass

# ✅ 카카오톡 알림 (나에게 보내기)
def send_kakao(name, amount):
    url = "https://kapi.kakao.com/v2/api/talk/memo/default/send"

    headers = {
        "Authorization": f"Bearer {KAKAO_ACCESS_TOKEN}"
    }

    data = {
        "template_object": str({
            "object_type": "text",
            "text": f"💖 {name}님이 {amount}원 후원했습니다!",
            "link": {
                "web_url": "https://google.com"
            }
        }).replace("'", '"')
    }

    try:
        requests.post(url, headers=headers, data=data)
    except:
        pass

# ✅ 메인 페이지
@app.route("/")
def home():
    return render_template("index.html", kakao_link=KAKAOPAY_LINK)

# ✅ 후원 처리
@app.route("/donate", methods=["POST"])
def donate():
    name = request.form.get("name")
    amount = request.form.get("amount")

    if not name or not amount:
        return "입력값이 없습니다"

    # DB 저장
    conn = sqlite3.connect("donations.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO donations (name, amount, time) VALUES (?, ?, ?)",
        (name, amount, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()

    # 알림 보내기
    send_discord(name, amount)
    send_kakao(name, amount)

    # 카카오페이로 이동
    return redirect(KAKAOPAY_LINK)

# ✅ 실행
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)