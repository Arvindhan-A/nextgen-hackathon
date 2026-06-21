#!/usr/bin/env python3
import json
import re
import smtplib
import threading
from datetime import datetime, timezone
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from flask import Flask, jsonify, render_template, request
from supabase import create_client, Client

from config import Config

app = Flask(__name__)
app.config.from_object(Config)

supabase: Client = create_client(Config.SUPABASE_URL, Config.SUPABASE_KEY)

EMAIL_LOGO = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAUAAAAFABAMAAAA/vriZAAAAMFBMVEU6gOr////r8fyBqPD1+P7W4vrh6fubuvOpwvRhlu3F1vhxn+60yvVOiuuOsPG40vecDMVXAAANjUlEQVR42u2de2xb133HPxbFl0jK+VJ8SKQsi7KTOPY6kHNmtEiKmprsJE4ciJntNAMCkI7NBDYSSF5i103dkmmWpOiCUomz1hgSkF6GIt6CUl3zwFwEYlMUSOcudF5NlhqjiqxZH+iiDcWGrd32x716kfIjjukZ6/nAoMzfOffHj+6555zDK95DMBgMBoPBYDAYDAaDwWAwGAwGg8FgMBgMBoPBYDAYDAaDwWAwGAy/jfi0wgj+/xH0vf9TAF5//5MA7x44cODAF9R74I85cD/w1Oer8NLP6wDe4yUW/vRZm7QXT1raC/xI0m3gTssmiqKwQYpUn5dW1uHttEKPAu6EQj+wN32m3X6BnCSN4U1IUpLxWT/1oShuSfoDScpaVYIla5NQlUDG+tlenAp9I6ceOhT6Rk7xgMLXHD9+/AX1HK+iKCcV2iFpU04DvCZtlz6GS9qd1g106brj92qwzYIp3Y4jHWRcv6FbYa/i851EUaZ1O5MK41CYmn7DP6qXcd3OjxRjUlW86YE2C1aCdZhWNRcBijqilaWFgkWVcCoOmSDpMJAJkYsAM6pXYsBMrM2C6V6gU4c0AJxUMqHgfy8QnBH4dRnMhKydm9KTGgAmlEyHH3nkkUywzYKKAi69ojiwTGPflHTVAsEQeLQRiiErNqFP2FULdmdqt2AM6NSj6gFOqhH4WUKh+tKCfcCkDtlVP7hIgkFgUslEDJhWCbwzqi4lGFAUqKmRXglMq5DoP3Xq1KlT7RbUFN5EqF7TGL50EAecVNKneIsgmVAJn5ScURJvQmO1IOCl7YKRh2cU5Q2FD1TUQ+22QFElr8LXlJoFJ9W/viYlJ7Ry/YNBNSb0LI7cWLsFQ5L0Ab60JBXcUlphSEjZZkGPJCWU7JakTap6pD9K6Ia29+KEdB3whKRVUJP0LKSWEOQ9KZhSkt+TQt9SnRlJkVK7BQccr36xDvDVV78IeH/x64OA9wvHCuTvYf9ucOdHYf9uCPzL9kffylfhU9sfnQ5Dd0bhZNuPwfM7VX1NPQDt7sLnKfjWzrQ0epGmq+cjeFJSrH6RBP/nvz78Nq8N7f56CYPBYDD8NhPIhFtiE+WzvINeamp6to3O+3rCOi5twcnCeVyDaBEstvGCR9IIfsQrRros9RkVfBkV4Dn1AiwrOHoe0B2+jMrwgG4C9unO78yVpw7kgmPwnGIlAhWtoSIVlhUcPft1JbgTkc8NXtA9mLqixHTZvYXuGPeWLcHwXm9uuuDegvM67i3jibFvaK48dUvyzTjuWP35G3GtojZFEZYVHLFVgUyVYtk9dIEFB/HeBKmxw1M4opZgEN4YgGJ9PIk7zhtlvMPMlqduIHATE1Owk+kknhW2YKjEG1OBLXD4AgsW8GwFV/nBOuyxBKPg2gip5LXgjVKswlFmy1MF2E6tDqnGeBXvM7ZgLzhHPXHousCCY7hGoWtwN3DUPgbBOWp3IW+Up4GjzJanxmAHu4HOqcN77U5i/VbObNfGdgh2SNJgQlKwWfA7UpRbgKPMlqfG4BbWAh2jvtzasYWCg87BtgiWAdbasYWCr63BOyu4dsEwMysI3w8m2y/oGgXYvYTgd0uLm3hecA/QOQW8tXWhYHua2L8CoFZvFdy+oJPMlluC361DqvEIdPcsFGxPJ/HGwFOdKMOXmwSPQlfUHmZmyy1Ba5h5uo47TrE+J9iOYWYMxm8LVMbc4dI/RJsEU7f7tvXiibFvmNlyS9Adqz8f5/AdPFgmVZgTpFh2r77wgr6M/gqeU6zaJOjIhZ7dAvt059G5ckuQ31eshLei66FL5TlBdyLy2UH+D9jxISaZ2Yst567j"


def get_supabase():
    return supabase


def build_email_html(school_name, reg_type, teams):
    team_rows = ""
    for i, t in enumerate(teams, 1):
        members = t.get("members", [])
        member_lines = "".join(
            f"<tr><td style='padding:10px 16px;border-bottom:1px solid #eee;font-size:14px;color:#222'>{m.get('name','')}</td>"
            f"<td style='padding:10px 16px;border-bottom:1px solid #eee;font-size:14px;color:#666'>{m.get('email','')}</td>"
            f"<td style='padding:10px 16px;border-bottom:1px solid #eee;font-size:14px;color:#666'>Class {m.get('class','')}</td></tr>"
            for m in members
        )
        team_rows += f"""
        <div style="margin-bottom:24px">
        <h3 style='margin:0 0 10px;font-size:15px;color:#7c5fb8;font-family:Space Grotesk,sans-serif;letter-spacing:-.02em'>Team {i}: {t.get('team_name','')}</h3>
        <table style='width:100%;border-collapse:collapse;border-radius:8px;overflow:hidden;border:1px solid #eee'>
        <thead><tr style='background:#9b7bcb'>
        <th style='padding:10px 16px;text-align:left;font-size:11px;font-weight:700;color:#fff;letter-spacing:.04em'>NAME</th>
        <th style='padding:10px 16px;text-align:left;font-size:11px;font-weight:700;color:#fff;letter-spacing:.04em'>EMAIL</th>
        <th style='padding:10px 16px;text-align:left;font-size:11px;font-weight:700;color:#fff;letter-spacing:.04em'>CLASS</th>
        </tr></thead>
        <tbody>{member_lines}</tbody></table></div>"""

    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'></head><body style='margin:0;padding:0;font-family:Manrope,Helvetica,Arial,sans-serif;background:#f0ecff;-webkit-font-smoothing:antialiased'>
<div style='max-width:540px;margin:40px auto;background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 8px 32px rgba(0,0,0,.06)'>

<div style='background:#9b7bcb;padding:36px 32px;text-align:center'>
<img src="{EMAIL_LOGO}" width="52" height="52" alt="BTG" style="margin-bottom:14px;border-radius:10px">
<h1 style='margin:0;color:#fff;font-size:20px;font-family:Space Grotesk,sans-serif;font-weight:700;letter-spacing:-.02em'>Registration Confirmed</h1>
<p style='margin:6px 0 0;color:rgba(255,255,255,.8);font-size:13px;font-weight:500'>NextGen Hackathon 2026</p></div>

<div style='padding:32px'>
<p style='font-size:14px;color:#333;margin:0 0 6px'>Hello,</p>
<p style='font-size:14px;color:#555;margin:0 0 24px;line-height:1.7'>Your registration for the <strong style='color:#222'>NextGen Hackathon</strong> is confirmed. Here's a summary:</p>

<table style='width:100%;border-collapse:collapse;margin-bottom:24px;border:1px solid #eee;border-radius:8px;overflow:hidden'>
<tr style='background:#f8f6ff'><td style='padding:10px 16px;font-size:13px;color:#666;font-weight:600;width:40%'>Type</td><td style='padding:10px 16px;font-size:13px;color:#222'>{reg_type.title()}</td></tr>
<tr><td style='padding:10px 16px;font-size:13px;color:#666;font-weight:600;background:#f8f6ff'>School</td><td style='padding:10px 16px;font-size:13px;color:#222'>{school_name or 'Individual'}</td></tr>
<tr style='background:#f8f6ff'><td style='padding:10px 16px;font-size:13px;color:#666;font-weight:600'>Teams</td><td style='padding:10px 16px;font-size:13px;color:#222'>{len(teams)}</td></tr>
<tr><td style='padding:10px 16px;font-size:13px;color:#666;font-weight:600;background:#f8f6ff'>Total Members</td><td style='padding:10px 16px;font-size:13px;color:#222'>{sum(len(t.get('members',[])) for t in teams)}</td></tr></table>

{team_rows}

<table style='width:100%;border-collapse:collapse;background:#f8f6ff;border-radius:8px;overflow:hidden;border:1px solid #eee;margin-top:8px'>
<tr><td style='padding:12px 16px;font-size:13px;color:#666;font-weight:600;width:35%'>Date</td><td style='padding:12px 16px;font-size:13px;color:#222'>July 20, 2026</td></tr>
<tr style='background:#fff'><td style='padding:12px 16px;font-size:13px;color:#666;font-weight:600'>Duration</td><td style='padding:12px 16px;font-size:13px;color:#222'>3 Hours</td></tr>
<tr><td style='padding:12px 16px;font-size:13px;color:#666;font-weight:600'>Venue</td><td style='padding:12px 16px;font-size:13px;color:#222'>Anna Centenary Library, Chennai</td></tr>
<tr style='background:#fff'><td style='padding:12px 16px;font-size:13px;color:#666;font-weight:600'>Theme</td><td style='padding:12px 16px;font-size:13px;color:#222'>Revealed at the venue</td></tr></table>

<p style='font-size:14px;color:#555;margin:28px 0 0;line-height:1.7'>Good luck! Bring your curiosity and show us what you've got.</p></div>

<div style='background:#f8f6ff;padding:18px 32px;text-align:center;border-top:1px solid #eee'>
<p style='margin:0;font-size:11px;color:#999'>Bridge the Gap Robotics Foundation · NextGen Hackathon · Chennai</p></div>

</div></body></html>"""


def send_registration_email(to_email, school_name, reg_type, teams):
    if not to_email:
        return
    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = f"{Config.SENDER_NAME} <{Config.SMTP_USER}>"
        msg["To"] = to_email
        msg["Subject"] = "Registration Confirmed — NextGen Hackathon 2026"
        html = build_email_html(school_name, reg_type, teams)
        msg.attach(MIMEText(html, "html"))
        with smtplib.SMTP(Config.SMTP_HOST, Config.SMTP_PORT) as s:
            s.starttls()
            s.login(Config.SMTP_USER, Config.SMTP_PASS)
            s.sendmail(Config.SMTP_USER, to_email, msg.as_string())
        print(f"[EMAIL] Sent confirmation to {to_email}")
    except Exception as e:
        print(f"[EMAIL] Failed to send to {to_email}: {e}")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/admin.html")
def admin():
    return render_template("admin.html")


@app.route("/teams")
def teams():
    return render_template("teams.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok", "event": "NextGen Hackathon"})


@app.route("/api/registrations")
def api_registrations():
    try:
        result = get_supabase().table("team_registrations").select("*").order("created_at", desc=True).execute()
        out = []
        for r in result.data:
            teams = r.get("teams_json", [])
            if isinstance(teams, str):
                teams = json.loads(teams)
            out.append({
                "id": r["id"], "reg_type": r["reg_type"], "school_name": r["school_name"],
                "school_email": r["school_email"], "school_phone": r["school_phone"],
                "teams": teams, "team_count": r["team_count"], "created_at": r["created_at"]
            })
        return jsonify(out)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/register", methods=["POST"])
def api_register():
    try:
        body = request.get_json(force=True)
    except Exception:
        return jsonify({"error": "Invalid JSON"}), 400

    reg_type = (body.get("reg_type") or "individual").strip()
    school_name = (body.get("school_name") or "").strip()
    school_email = (body.get("school_email") or "").strip()
    school_phone = (body.get("school_phone") or "").strip()
    teams = body.get("teams", [])

    if reg_type == "school":
        if not school_name:
            return jsonify({"error": "School name is required."}), 400
        if not school_email:
            return jsonify({"error": "School email is required."}), 400
        if not re.match(r"[^@\s]+@[^@\s]+\.[^@\s]+", school_email):
            return jsonify({"error": "Invalid school email."}), 400
        if len(teams) > 2:
            return jsonify({"error": "Maximum 2 teams per school."}), 400

    if not teams or len(teams) < 1:
        return jsonify({"error": "At least one team is required."}), 400

    for t in teams:
        tn = (t.get("team_name") or "").strip()
        if not tn:
            return jsonify({"error": "Each team must have a name."}), 400
        t["team_name"] = tn
        members = t.get("members", [])
        for m in members:
            for key in ("name", "email", "phone", "class"):
                m[key] = (m.get(key) or "").strip()

    now = datetime.now(timezone.utc).isoformat()
    try:
        result = get_supabase().table("team_registrations").insert({
            "reg_type": reg_type,
            "school_name": school_name,
            "school_email": school_email,
            "school_phone": school_phone,
            "teams_json": json.dumps(teams),
            "team_count": len(teams),
            "created_at": now
        }).execute()
        new_id = result.data[0]["id"] if result.data else None
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    recipients = set()
    if reg_type == "school" and school_email:
        recipients.add(school_email)
    for t in teams:
        for m in t.get("members", []):
            if m.get("email"):
                recipients.add(m["email"])
    for addr in recipients:
        threading.Thread(target=send_registration_email, args=(addr, school_name, reg_type, teams), daemon=True).start()

    return jsonify({"success": True, "id": new_id, "message": "Registration successful!"}), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
