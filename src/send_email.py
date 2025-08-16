
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr


# Set your email credentials and details
def send_email(sender_name, sender_email, receiver_email, subject, body, smtp_server, smtp_port):
    try:
        message = MIMEMultipart()
        message["From"] = formataddr((sender_name, sender_email))  # Show name instead of just email
        message["To"] = receiver_email
        message["Subject"] = subject
        message.attach(MIMEText(body, "html"))  # Note the change to "html" here

        # Establish a secure connection with the SMTP server
        server = smtplib.SMTP(smtp_server, smtp_port)

        # Send the email
        server.sendmail(sender_email, receiver_email, message.as_string())
        server.quit()

        print("Email sent successfully!")
    except smtplib.SMTPRecipientsRefused:
        print(f"Failed to send email: {receiver_email} is an invalid recipient.")
    except smtplib.SMTPException as e:
        print(f"Failed to send email: {str(e)}")