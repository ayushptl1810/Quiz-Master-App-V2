from flask_mail import Mail, Message

mail = Mail()
def init_mail(app):
    mail.init_app(app)

def send_email(to, subject, body, attachments=None):
    from app import app  
    msg = Message(subject, recipients=[to], body=body, sender=app.config.get('MAIL_USERNAME'))
    if attachments:
        for filename, data in attachments:
            msg.attach(filename, 'text/csv', data)
    mail.send(msg)
