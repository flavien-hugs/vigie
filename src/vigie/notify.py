"""Envoi du résumé. Email via SMTP (stdlib). SMS via l'API Twilio (requests).

Les identifiants se lisent dans les variables d'environnement, jamais dans le code.
"""

from __future__ import annotations

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import requests

from vigie.config import EmailConfig, SmsConfig
from vigie.logging_setup import get_logger

log = get_logger(__name__)


def send_email(subject: str, text_body: str, html_body: str, cfg: EmailConfig) -> None:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = cfg.sender
    msg["To"] = ", ".join(cfg.to)
    msg.attach(MIMEText(text_body, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    user = os.environ.get("SMTP_USER")
    password = os.environ.get("SMTP_PASSWORD")
    with smtplib.SMTP(cfg.smtp_host, cfg.smtp_port) as server:
        server.starttls()
        if user and password:
            server.login(user, password)
        server.sendmail(cfg.sender, cfg.to, msg.as_string())


def send_sms(body: str, cfg: SmsConfig) -> None:
    sid = os.environ.get("TWILIO_SID")
    token = os.environ.get("TWILIO_TOKEN")
    if not (sid and token):
        log.warning("identifiants Twilio absents — SMS ignoré")
        return
    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    for to in cfg.to:
        resp = requests.post(
            url,
            auth=(sid, token),
            data={"From": cfg.sender, "To": to, "Body": body},
            timeout=20,
        )
        if resp.status_code >= 300:
            log.error("échec SMS pour %s : %s", to, resp.text)
