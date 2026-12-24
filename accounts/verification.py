import secrets
from datetime import timedelta

from django.contrib.auth.hashers import check_password, make_password
from django.core.mail import send_mail
from django.utils import timezone


def send_code(user):
    now = timezone.now()
    if user.email_code_expires and user.email_code_expires - now > timedelta(minutes=9):
        return False
    code = f'{secrets.randbelow(1000000):06d}'
    user.email_code = make_password(code)
    user.email_code_expires = now + timedelta(minutes=10)
    user.email_code_attempts = 0
    user.save(update_fields=['email_code', 'email_code_expires', 'email_code_attempts'])
    send_mail('Your SajiloShram code', f'Your code is {code}. It expires in 10 minutes.',
              None, [user.email])
    return True


def check_code(user, code):
    if (not user.email_code_expires
            or timezone.now() > user.email_code_expires
            or user.email_code_attempts >= 5):
        return False
    if not check_password(code, user.email_code):
        user.email_code_attempts += 1
        user.save(update_fields=['email_code_attempts'])
        return False
    user.email_check_required = False
    user.email_code = ''
    user.save(update_fields=['email_check_required', 'email_code'])
    return True
