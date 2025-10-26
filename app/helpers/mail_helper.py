from flask import render_template
from config import configuration
from app.api_functions.sendgrid import ApiSendGrid


class MailHelper(object):
    def __init__(self):
        self.site_path = configuration.SITE_PATH

    def send_contact_info(self, name, email, message):
        subject = "University Seekers - Contact Information"
        html_body = render_template("mail/contact.html",
                                    name=name,
                                    email=email,
                                    message=message,
                                    site_path=self.site_path)

        return ApiSendGrid().send_email(email=configuration.SENDGRID_CONTACT_EMAIL, subject=subject, body=html_body)
