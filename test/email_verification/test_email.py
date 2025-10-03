import pytest
from contextlib import nullcontext as does_not_raise
from src.verification_email.service import EmailService

@pytest.mark.parametrize(
    'email, expectation',
    [('kolm-danil@mail.ru', does_not_raise() ),
     ('kolmdanilgmail.com', pytest.raises(Exception) )]
)
def test_send_email(email, expectation):
    with expectation:
        email_service = EmailService()
        email_service.send_email(to_email=email,subject='Test email',body='Message send success')