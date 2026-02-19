# Flask Backend for IntoAny Contact Form

This Flask backend processes contact form submissions from the IntoAny React frontend and sends emails to the website owner.

## Setup

### 1. Install Dependencies

```bash
cd backend
python -m venv venv
```

**Windows (CMD):**
```bash
venv\Scripts\activate
pip install -r requirements.txt
```

**Windows (PowerShell):**
```bash
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS/Linux:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Environment Variables

Copy `.env.example` to `.env` and fill in your SMTP credentials:

```bash
cp .env.example .env
```

Edit `.env` with your email provider's SMTP details:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-app-password
RECEIVER_EMAIL=intoany@vk.com
FLASK_DEBUG=false
PORT=5000
```

### 3. Run the Flask Server

**Windows (CMD):**
```bash
python app.py
```

**Windows (PowerShell):**
```bash
python .\app.py
```

**macOS/Linux:**
```bash
python app.py
```

The server will run on `http://localhost:5000` by default.

## API Endpoint

### POST /contact

Accepts JSON contact form data and sends an email to the website owner.

**Request (from React):**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "subject": "General Inquiry",
  "message": "I have a question about your services..."
}
```

**Success Response (200):**
```json
{
  "success": true
}
```

**Error Response (400/500):**
```json
{
  "success": false,
  "error": "Missing field: name"
}
```

## CORS Configuration

The backend only accepts requests from:
- `https://www.intoany.ru`
- `https://intoany.ru`
- `http://localhost:5173` (local development)

Requests from other origins will be blocked.

## Email Configuration Examples

### Gmail (Recommended)

1. Enable 2-factor authentication on your Gmail account.
2. Generate an App Password (not your main Gmail password):
   - Go to myaccount.google.com → Security
   - Find "App passwords" (requires 2FA enabled)
   - Select "Mail" and "Windows Computer" (or your device type)
   - Copy the generated 16-character password

3. Add to `.env`:
```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-16-char-app-password
```

### Outlook/Office 365

```env
SMTP_HOST=smtp-mail.outlook.com
SMTP_PORT=587
SMTP_USER=your-email@outlook.com
SMTP_PASS=your-password
```

### Custom SMTP Server

Replace `SMTP_HOST` and `SMTP_PORT` with your provider's details.

## Troubleshooting

**"SMTP connection failed"**
- Check your SMTP credentials in `.env`
- Verify your email account is active
- For Gmail: ensure you used an App Password, not your main password

**"CORS error in browser console"**
- Verify the React frontend is on one of the allowed origins
- Check the backend is running (`http://localhost:5000` by default)

**"Module not found" errors**
- Run `pip install -r requirements.txt` in the activated venv
- Verify the venv is activated (you should see `(venv)` in your terminal)

## Production Deployment

For production, consider:
- Using a cloud provider's managed email service (SendGrid, Mailgun, AWS SES)
- Setting `FLASK_DEBUG=false` in production
- Using a production WSGI server (Gunicorn, uWSGI)
- Adding rate limiting to prevent abuse
- Storing `.env` securely (never commit to git)
