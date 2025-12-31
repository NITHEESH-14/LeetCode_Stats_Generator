import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_email(receiver_email, html_content, sender_email, sender_password, subject="LeetCode Leaderboard Report"):
    """
    Sends an HTML email.

    Parameters:
        receiver_email: recipient email address
        html_content: HTML content of the email
        sender_email: sender Gmail address
        sender_password: Gmail App Password
        subject: email subject (default: "LeetCode Leaderboard Report")
    """

    # Create message
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = receiver_email

    # Attach HTML content
    msg.attach(MIMEText(html_content, "html"))

    # Connect to Gmail SMTP server
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, receiver_email, msg.as_string())

    print(f"✅ Email sent to {receiver_email}")
