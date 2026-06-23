import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from config import EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECEIVER, EXCEL_FILE
from utils.error_handler import logger


# ============================================
# EMAIL ALERT SYSTEM
# Price drop hone par client ko email aayegi
# ============================================

def send_price_alert(product_name, old_price, new_price, url):
    """Price drop alert email bhejo"""

    drop_percent = ((old_price - new_price) / old_price) * 100

    subject = f" Price Drop Alert! {product_name} - {drop_percent:.1f}% OFF"

    # HTML Email - Professional dikhta hai
    body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">

        <div style="background: #ff6b35; padding: 20px; border-radius: 10px 10px 0 0;">
            <h1 style="color: white; margin: 0;"> Price Drop Alert!</h1>
        </div>

        <div style="background: #f9f9f9; padding: 20px; border: 1px solid #ddd;">
            <h2 style="color: #333;">{product_name}</h2>

            <table style="width: 100%; border-collapse: collapse;">
                <tr>
                    <td style="padding: 10px; background: #ffebee; border-radius: 5px;">
                        <strong>Old Price:</strong>
                        <span style="text-decoration: line-through; color: #999;">${old_price:.2f}</span>
                    </td>
                </tr>
                <tr><td style="height: 10px;"></td></tr>
                <tr>
                    <td style="padding: 10px; background: #e8f5e9; border-radius: 5px;">
                        <strong>New Price:</strong>
                        <span style="color: #2e7d32; font-size: 24px; font-weight: bold;">${new_price:.2f}</span>
                    </td>
                </tr>
                <tr><td style="height: 10px;"></td></tr>
                <tr>
                    <td style="padding: 10px; background: #fff3e0; border-radius: 5px;">
                        <strong>You Save:</strong>
                        <span style="color: #e65100; font-size: 20px;">${old_price - new_price:.2f} ({drop_percent:.1f}% OFF)</span>
                    </td>
                </tr>
            </table>

            <br>
            <a href="{url}"
               style="background: #ff6b35; color: white; padding: 12px 24px;
                      text-decoration: none; border-radius: 5px; display: inline-block;">
                🛒 Buy Now on Amazon
            </a>
        </div>

        <div style="padding: 10px; text-align: center; color: #999; font-size: 12px;">
            Sent by Amazon Price Tracker
        </div>
    </body>
    </html>
    """

    _send_email(subject, body, attach_excel=True)


def send_daily_report(products_data):
    """Rozana ka summary report bhejo"""

    subject = f" Daily Price Report - {len(products_data)} Products Tracked"

    rows = ""
    for p in products_data:
        color = "#e8f5e9" if p.get('target_reached') else "#ffffff"
        rows += f"""
        <tr style="background: {color};">
            <td style="padding: 8px; border: 1px solid #ddd;">{p['name']}</td>
            <td style="padding: 8px; border: 1px solid #ddd;">${p['price']:.2f}</td>
            <td style="padding: 8px; border: 1px solid #ddd;">{p.get('rating', 'N/A')}</td>
            <td style="padding: 8px; border: 1px solid #ddd;">{p.get('availability', 'N/A')}</td>
        </tr>
        """

    body = f"""
    <html>
    <body style="font-family: Arial, sans-serif;">
        <h2> Daily Price Report</h2>
        <table style="width: 100%; border-collapse: collapse;">
            <thead>
                <tr style="background: #333; color: white;">
                    <th style="padding: 10px;">Product</th>
                    <th style="padding: 10px;">Price</th>
                    <th style="padding: 10px;">Rating</th>
                    <th style="padding: 10px;">Status</th>
                </tr>
            </thead>
            <tbody>{rows}</tbody>
        </table>
        <p style="color: #666;">Full report attached as Excel file.</p>
    </body>
    </html>
    """

    _send_email(subject, body, attach_excel=True)


def _send_email(subject, body, attach_excel=False):
    """Email actually bhejo"""
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = EMAIL_SENDER
        msg['To'] = EMAIL_RECEIVER

        msg.attach(MIMEText(body, 'html'))

        # Excel attach karo
        if attach_excel and os.path.exists(EXCEL_FILE):
            with open(EXCEL_FILE, 'rb') as f:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename="price_report.xlsx"')
                msg.attach(part)

        # Gmail se bhejo
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())

        logger.info(f"Email sent: {subject}")

    except smtplib.SMTPAuthenticationError:
        logger.error("EMAIL ERROR: Gmail login fail! App Password check karo")
        logger.info("Fix: Google Account > Security > App Passwords > Generate")

    except smtplib.SMTPException as e:
        logger.error(f"EMAIL ERROR: {e}")

    except Exception as e:
        logger.error(f"Unexpected email error: {e}")
