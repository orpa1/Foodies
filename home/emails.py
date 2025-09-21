
from django.core.mail import send_mail
import random
from django.conf import settings
from .models import User

def send_otp_via_email(email):
    try:
        user_obj = User.objects.get(email=email)
    except User.DoesNotExist:
        return  # or raise an error / handle it

    otp = str(random.randint(1000, 9999))  # convert to string
    user_obj.otp = otp
    user_obj.save()

    subject = 'Your account verification email'
    message = f"Hello,\n\nYour OTP for Foodies account verification is {otp}.\nThis OTP is valid for 5 minutes.\n\nNever share it with anyone.\n\n- Foodies Team"

    email_from = settings.EMAIL_HOST_USER  # your sending email
    send_mail(subject, message, email_from, [email])
