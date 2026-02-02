from __future__ import annotations

from functools import wraps
from typing import Callable, Any
from flask import jsonify  # เพิ่มใน import ข้างบน

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
)
from werkzeug.security import check_password_hash

from database import get_db_connection

admin_bp = Blueprint("admin", __name__, template_folder="../templates")


# =========================
# Helpers
# =========================
def _is_admin_logged_in() -> bool:
    return bool(session.get("admin_logged_in"))


def admin_required(view: Callable[..., Any]):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not _is_admin_logged_in():
            flash("กรุณาเข้าสู่ระบบก่อน", "warning")
            return redirect(url_for("admin.login_get"))
        return view(*args, **kwargs)
    return wrapped


def _fetch_one(query: str, params: tuple = ()):
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(query, params)
        return cur.fetchone()
    finally:
        try:
            cur.close()
        finally:
            conn.close()


def _fetch_val(query: str, params: tuple = ()) -> int:
    row = _fetch_one(query, params)
    if not row:
        return 0
    return int(list(row.values())[0] or 0)


# =========================
# Login
# =========================
@admin_bp.get("/login")
def login_get():
    # 🔐 เคลียร์ session ทุกครั้งที่เข้าหน้า login
    session.clear()
    return render_template("admin/login.html")



@admin_bp.post("/login")
def login_post():
    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""

    if not username or not password:
        flash("กรุณากรอกชื่อผู้ใช้และรหัสผ่าน", "warning")
        return redirect(url_for("admin.login_get"))

    user = _fetch_one(
        """
        SELECT id, username, password_hash, is_active
        FROM admin_users
        WHERE username = %s
        LIMIT 1
        """,
        (username,),
    )

    if not user:
        flash("ไม่พบบัญชีผู้ใช้นี้", "danger")
        return redirect(url_for("admin.login_get"))

    if int(user.get("is_active") or 0) != 1:
        flash("บัญชีนี้ถูกปิดใช้งาน", "danger")
        return redirect(url_for("admin.login_get"))

    if not check_password_hash(user.get("password_hash") or "", password):
        flash("รหัสผ่านไม่ถูกต้อง", "danger")
        return redirect(url_for("admin.login_get"))

    session.clear()
    session["admin_logged_in"] = True
    session["admin_id"] = int(user["id"])
    session["admin_username"] = user["username"]

    flash("เข้าสู่ระบบสำเร็จ", "success")
    return redirect(url_for("admin.dashboard"))


# =========================
# Logout
# =========================
@admin_bp.get("/logout")
def logout():
    session.clear()
    flash("ออกจากระบบแล้ว", "success")
    return redirect(url_for("admin.login_get"))



@admin_bp.get("/ping-db")
@admin_required
def ping_db():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return jsonify({"ok": True, "message": "DB connected"})
    except Exception as e:
        return jsonify({"ok": False, "message": str(e)}), 500



# =========================
# Dashboard
# =========================
@admin_bp.get("/dashboard")
@admin_required
def dashboard():
    # ตัวอย่าง KPI (ถ้า table ไม่มี จะ fallback เป็น 0)
    try:
        total_patients = _fetch_val("SELECT COUNT(*) AS cnt FROM patients")
    except Exception:
        total_patients = 0

    try:
        total_encounters = _fetch_val("SELECT COUNT(*) AS cnt FROM encounters")
    except Exception:
        total_encounters = 0

    return render_template(
        "admin/dashboard.html",
        admin_username=session.get("admin_username"),
        total_patients=total_patients,
        total_encounters=total_encounters,
    )
