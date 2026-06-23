import smtplib
from email.message import EmailMessage
from database import get_setting

def send_email_notification(post, matched_keyword):
    """
    Sends an email notification via SMTP with the content of the matched post,
    fetching credentials from the database.
    """
    sender_email = get_setting('SENDER_EMAIL')
    sender_password = get_setting('SENDER_PASSWORD')
    recipient_email = get_setting('RECIPIENT_EMAIL')
    smtp_server = get_setting('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(get_setting('SMTP_PORT', 587))
    
    if not all([sender_email, sender_password, recipient_email]):
        print("Cannot send email: Missing email credentials or recipient in database.")
        return False
        
    try:
        msg = EmailMessage()
        msg['Subject'] = f"🚨 ALERT: Trump Truth Social Post matched keyword '{matched_keyword}'"
        msg['From'] = sender_email
        msg['To'] = recipient_email
        
        body = f"""
A new post by @realDonaldTrump on Truth Social matched your keyword: "{matched_keyword}"

Post URL: {post.get('url', 'N/A')}

Post Content:
--------------------------------------------------------------------------------
{post.get('text', 'No content extractable.')}
--------------------------------------------------------------------------------

This is an automated notification.
"""
        msg.set_content(body)

        print(f"Sending email alert to {recipient_email}...")
        
        # Connect to SMTP server and send email
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Secure the connection
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        
        print("Email sent successfully!")
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False

if __name__ == "__main__":
    # Test email sending (requires valid DB config)
    print("This will only work if valid SMTP credentials are in the SQLite DB")
    # send_email_notification({"text": "Test post", "url": "http://test.com"}, "test")
