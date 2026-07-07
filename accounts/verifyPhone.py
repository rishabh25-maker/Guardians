import os
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from decouple import config

def get_client():
    if config('TESTING', default=False, cast=bool):
        from unittest.mock import MagicMock
        return MagicMock()
    return Client(config('TWILIO_ACCOUNT_SID'), config('TWILIO_AUTH_TOKEN'))

client = get_client()

def get_verify():
    if config('TESTING', default=False, cast=bool):
        from unittest.mock import MagicMock
        return MagicMock()
    return client.verify.services(config('TWILIO_VERIFY_SERVICE_SID'))

verify = get_verify()


def send(phone):
    verify.verifications.create(to=phone, channel='sms')

def check(phone, code):
    if config('TESTING', default=False, cast=bool):
        return code == '123456'
    try:
        result = verify.verification_checks.create(to=phone, code=code)
    except TwilioRestException:
        print('no')
        return False
    return result.status == 'approved'
