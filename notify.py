"""Envoi du résumé. Email via SMTP (stdlib). SMS via l'API Twilio (requests).
Les identifiants se lisent dans les variables d'environnement, jamais dans le code."""
import os
import smtplib
import requests
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def send_email(subject, text_body, html_body, cfg):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = cfg["from"]
    msg["To"] = ", ".join(cfg["to"])
    msg.attach(MIMEText(text_body, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    user = os.environ.get("SMTP_USER")
    password = os.environ.get("SMTP_PASSWORD")
    with smtplib.SMTP(cfg["smtp_host"], cfg.get("smtp_port", 587)) as server:
        server.starttls()
        if user and password:
            server.login(user, password)
        server.sendmail(cfg["from"], cfg["to"], msg.as_string())


def send_sms(body, cfg):
    sid = os.environ.get("TWILIO_SID")
    token = os.environ.get("TWILIO_TOKEN")
    if not (sid and token):
        print("[sms] identifiants Twilio absents — SMS ignoré")
        return
    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    for to in cfg["to"]:
        resp = requests.post(
            url,
            auth=(sid, token),
            data={"From": cfg["from"], "To": to, "Body": body},
            timeout=20,
        )
        if resp.status_code >= 300:
            print(f"[sms] échec pour {to} : {resp.text}")
