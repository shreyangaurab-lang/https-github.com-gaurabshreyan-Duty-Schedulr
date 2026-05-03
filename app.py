from flask import Flask, render_template, request, redirect, url_for
from twilio.rest import Client
from dotenv import load_dotenv
import smtplib
from email.mime.text import MIMEText
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)

# In-memory storage
professors = []
duties = []

# Twilio credentials
ACCOUNT_SID = os.getenv("TWILIO_SID")
AUTH_TOKEN = os.getenv("TWILIO_AUTH")
client = Client(ACCOUNT_SID, AUTH_TOKEN)

# Send WhatsApp message
def send_whatsapp(phone, message):
    try:
        client.messages.create(
            body=message,
            from_='whatsapp:+14155238886',
            to=f'whatsapp:{phone}'
        )
        print("✅ WhatsApp sent successfully")
    except Exception as e:
        print("❌ WhatsApp error:", e)

# Send Email
def send_email(to, subject, message):
    try:
        msg = MIMEText(message)
        msg["From"] = os.getenv("EMAIL_USER")
        msg["To"] = to
        msg["Subject"] = subject
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(os.getenv("EMAIL_USER"), os.getenv("EMAIL_PASS"))
            server.sendmail(os.getenv("EMAIL_USER"), to, msg.as_string())
        print("✅ Email sent successfully")
    except Exception as e:
        print("❌ Email error:", e)

# Routes
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/admin")
def admin():
    return render_template("admin.html", professors=professors, duties=duties)

@app.route("/add_professor", methods=["POST"])
def add_professor():
    professors.append({
        "name": request.form["name"],
        "whatsapp": request.form["whatsapp"],
        "email": request.form["email"]
    })
    return redirect(url_for("admin"))

@app.route("/add_duty", methods=["POST"])
def add_duty():
    duty = {
        "professor": request.form["professor"],
        "date": request.form["date"],
        "time": request.form["time"],
        "duty_type": request.form["duty_type"]
    }
    duties.append(duty)

    prof = next((p for p in professors if p["name"] == duty["professor"]), None)

    if prof:
        message = (
            f"📢 Duty Reminder\n"
            f"Professor: {duty['professor']}\n"
            f"Date: {duty['date']}\n"
            f"Time: {duty['time']}\n"
            f"Type: {duty['duty_type']}"
        )
        send_whatsapp(prof["whatsapp"], message)
        send_email(prof["email"], "Exam Duty Reminder", message)

    return redirect(url_for("admin"))

if __name__ == "__main__":
    app.run(debug=True)