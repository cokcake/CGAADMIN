import os
from dotenv import load_dotenv
from flask import Flask, redirect, url_for

from admin.routes_admin import admin_bp

# โหลด .env จากโฟลเดอร์เดียวกับไฟล์นี้ (กันพลาด)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

app = Flask(__name__)

# 🔐 secret key (จำเป็นสำหรับ session)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-change-me")

# =========================
# Blueprints
# =========================
app.register_blueprint(admin_bp, url_prefix="/admin")

# =========================
# Routes
# =========================
@app.get("/")
def home():
    # ส่งไปหน้า login admin เสมอ
    return redirect(url_for("admin.login_get"))

# =========================
# Run
# =========================
if __name__ == "__main__":
    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
