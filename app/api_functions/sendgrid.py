from app.helpers.models import Empty
from app import configuration, logger
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail


class ApiSendGrid(object):
    def __init__(self):
        self.api_key = configuration.SENDGRID_API_KEY
        self.from_email = configuration.SENDGRID_FROM_EMAIL

    def send_email(self, email, subject, body):
        response = Empty()

        try:
            message = Mail(from_email=self.from_email, to_emails=email, subject=subject, html_content=body)
            sg = SendGridAPIClient(api_key=self.api_key)
            mail_response = sg.send(message)

            if str(mail_response.status_code).startswith("2"):
                response.status = True
            else:
                response.status = False
        except Exception as e:
            response.status = False
            logger.error("ApiSendGrid().send_email error: " + str(e))

        return response
