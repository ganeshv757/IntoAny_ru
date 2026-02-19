from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import smtplib
import ssl
import logging
from email.message import EmailMessage
from dotenv import load_dotenv

# Load .env when present (development)
load_dotenv()

app = Flask(__name__)

# Configure logging: only show debug/info when FLASK_DEBUG is true
DEBUG = os.getenv('FLASK_DEBUG', 'false').lower() in ('1', 'true')
logging.basicConfig(level=logging.DEBUG if DEBUG else logging.WARNING)
logger = logging.getLogger(__name__)

# Allow only the specified origins for the /contact endpoint
CORS(app, resources={r"/contact": {"origins": [
    "https://www.intoany.ru",
    "https://intoany.ru",
    "http://localhost:5173"
]}})


def validate_env():
    required_vars = ['SMTP_HOST', 'SMTP_PORT', 'SMTP_USER', 'SMTP_PASS']
    missing = [var for var in required_vars if not os.getenv(var)]
    if missing:
        logger.error("Missing environment variables: %s", ", ".join(missing))
        logger.error("Create a backend/.env with SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, RECEIVER_EMAIL")
        raise SystemExit(1)

    logger.debug("Environment variables present")
    # Log non-sensitive info in debug only
    if DEBUG:
        logger.debug("SMTP Host: %s", os.getenv('SMTP_HOST'))
        logger.debug("SMTP User: %s", os.getenv('SMTP_USER'))
        logger.debug("Receiver Email: %s", os.getenv('RECEIVER_EMAIL', 'intoany@vk.com'))


# Validate on startup
validate_env()


@app.route('/contact', methods=['POST'])
def contact():
    # Require JSON
    if not request.is_json:
        return jsonify({"success": False, "error": "Request must be application/json"}), 400

    data = request.get_json()

    # Validate required fields
    required = ["name", "email", "subject", "message"]
    for field in required:
        if not data.get(field):
            return jsonify({"success": False, "error": f"Missing field: {field}"}), 400

    sender_name = data.get('name')
    sender_email = data.get('email')
    selection = data.get('subject')
    message = data.get('message')

    # Email configuration from environment
    SMTP_HOST = os.getenv('SMTP_HOST')
    SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
    SMTP_USER = os.getenv('SMTP_USER')
    SMTP_PASS = os.getenv('SMTP_PASS')
    RECEIVER_EMAIL = os.getenv('RECEIVER_EMAIL', 'intoany@vk.com')

    # Build email message
    email_msg = EmailMessage()
    email_msg['Subject'] = 'New Contact Form Submission - IntoAny'
    email_msg['From'] = SMTP_USER
    email_msg['To'] = RECEIVER_EMAIL

    body = (
        f"New contact form submission from IntoAny website:\n\n"
        f"Name: {sender_name}\n"
        f"Email: {sender_email}\n"
        f"Selection/Subject: {selection}\n"
        f"Message:\n{message}\n"
    )

    email_msg.set_content(body)

    # Send email using SMTP; support TLS (STARTTLS) and SSL (SMTPS/implicit)
    try:
        logger.debug("Attempting to send email from %s to %s", SMTP_USER, RECEIVER_EMAIL)
        context = ssl.create_default_context()

        # Use implicit SSL for port 465 (common for mail.ru / smtp.mail.ru), otherwise use STARTTLS
        if SMTP_PORT == 465:
            with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=context) as server:
                server.login(SMTP_USER, SMTP_PASS)
                server.send_message(email_msg)
        else:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
                server.starttls(context=context)
                server.login(SMTP_USER, SMTP_PASS)
                server.send_message(email_msg)

        logger.debug("Email sent successfully from %s", sender_name)
        return jsonify({"success": True})
    except smtplib.SMTPAuthenticationError as e:
        if DEBUG:
            logger.exception("SMTP Authentication Failed: %s", str(e))
        else:
            logger.error("SMTP Authentication Failed - check SMTP_USER and SMTP_PASS")

        return jsonify({"success": False, "error": "Invalid email credentials. Check SMTP_USER and SMTP_PASS."}), 500
    except Exception as e:
        if DEBUG:
            logger.exception("Error sending email: %s", str(e))
        else:
            logger.error("Error sending email; check server configuration")

        return jsonify({"success": False, "error": "Error sending email"}), 500


if __name__ == '__main__':
    # Default to listening on localhost:5000
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=DEBUG)
