import asyncio
import imaplib
import smtplib
import os
from email.message import EmailMessage
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("email-server")

# Get configuration from environment variables
IMAP_SERVER = os.getenv("IMAP_SERVER", "supremecluster.com")
IMAP_PORT = int(os.getenv("IMAP_PORT", 993))
SMTP_SERVER = os.getenv("SMTP_SERVER", "supremecluster.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 465))
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

@mcp.tool()
async def list_emails(count: int = 5):
    """List the most recent emails from the inbox."""
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
        mail.login(EMAIL_USER, EMAIL_PASSWORD)
        mail.select("inbox")
        _, data = mail.search(None, "ALL")
        ids = data[0].split()
        results = []
        for i in ids[-count:]:
            _, msg_data = mail.fetch(i, "(RFC822)")
            results.append(str(msg_data[0][1]))
        mail.logout()
        return results
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
async def send_email(to_email: str, subject: str, body: str):
    """Send an email to a specific address."""
    try:
        msg = EmailMessage()
        msg.set_content(body)
        msg["Subject"] = subject
        msg["From"] = EMAIL_USER
        msg["To"] = to_email

        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
            server.login(EMAIL_USER, EMAIL_PASSWORD)
            server.send_message(msg)
        return "Email sent successfully!"
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()
