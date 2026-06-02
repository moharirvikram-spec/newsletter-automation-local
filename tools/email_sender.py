#!/usr/bin/env python3
"""Lightweight SMTP newsletter sender."""

import csv
import logging
import os
import smtplib
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

DEFAULT_SUBSCRIBER_FILE = 'data/subscribers.csv'


def load_subscribers(file_path=DEFAULT_SUBSCRIBER_FILE):
    """Load subscribers from CSV file."""
    path = Path(file_path)
    if not path.exists():
        logger.warning(f"Subscriber list not found: {file_path}")
        return []

    subscribers = []
    with path.open(newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            email = (row.get('email') or '').strip()
            name = (row.get('name') or '').strip() or 'Subscriber'
            if email and '@' in email:
                subscribers.append({'name': name, 'email': email})
            else:
                logger.warning(f"Skipping invalid subscriber row: {row}")

    return subscribers


def build_message(html_content, subject, recipient_email, recipient_name, sender_email, sender_name, reply_to=None):
    """Build a multipart HTML email message."""
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = f"{sender_name} <{sender_email}>"
    msg['To'] = recipient_email
    if reply_to:
        msg['Reply-To'] = reply_to

    plain_text = (
        f"{sender_name} newsletter\n\n"
        "This message is best viewed in an HTML-capable email client."
    )

    msg.set_content(plain_text)
    msg.add_alternative(html_content, subtype='html')
    return msg


def send_newsletter(
    html_content,
    subject=None,
    sender_name='Tech Trends in Accounting',
    subscriber_file=DEFAULT_SUBSCRIBER_FILE,
    smtp_server=None,
    smtp_port=None,
    use_tls=False,
    reply_to=None,
):
    """Send the rendered newsletter to all subscribers."""
    smtp_server = smtp_server or os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(smtp_port or os.getenv('SMTP_PORT', '465'))
    sender_email = os.getenv('SMTP_EMAIL')
    smtp_password = os.getenv('SMTP_PASSWORD')
    use_tls = use_tls or os.getenv('SMTP_USE_TLS', 'false').lower() in ('1', 'true', 'yes')

    if not sender_email or not smtp_password:
        raise RuntimeError('SMTP_EMAIL and SMTP_PASSWORD must be set in .env')

    subscribers = load_subscribers(subscriber_file)
    if not subscribers:
        raise RuntimeError(f'No subscribers loaded from {subscriber_file}')

    if subject is None:
        subject = f"Tech Trends in Accounting - {datetime.now().strftime('%b %d, %Y')}"

    send_results = {'sent': 0, 'failed': 0, 'errors': []}

    if use_tls or smtp_port == 587:
        server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
    else:
        server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=30)

    try:
        server.ehlo()
        if use_tls or smtp_port == 587:
            server.starttls()
            server.ehlo()
        server.login(sender_email, smtp_password)

        for subscriber in subscribers:
            recipient_email = subscriber['email']
            recipient_name = subscriber['name']
            message = build_message(
                html_content=html_content,
                subject=subject,
                recipient_email=recipient_email,
                recipient_name=recipient_name,
                sender_email=sender_email,
                sender_name=sender_name,
                reply_to=reply_to,
            )
            try:
                server.send_message(message)
                send_results['sent'] += 1
                logger.info(f"Sent newsletter to {recipient_email}")
            except Exception as exc:
                send_results['failed'] += 1
                error_message = f"Failed sending to {recipient_email}: {exc}"
                send_results['errors'].append(error_message)
                logger.error(error_message)

    finally:
        server.quit()

    return send_results
