# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""``verify_recaptcha``: the siteverify call (mocked) has a timeout, and an unreachable verifier refuses the token."""

from unittest.mock import MagicMock, patch

import pytest
import requests
from django.http import HttpResponse
from django.test import RequestFactory
from django_utils.api.exceptions import ValidationError

from django_captcha.models.service import Service
from django_captcha.output.decorators import verify_recaptcha

POST = "django_captcha.output.decorators.requests.post"
SECRET = "test-secret"


@verify_recaptcha
def _view(request):
    return HttpResponse("ok")


def _request(with_token: bool = True):
    headers = {"HTTP_X_RECAPTCHA_TOKEN": "client-token"} if with_token else {}
    return RequestFactory().post("/form/", **headers)


def _answer(body: object) -> MagicMock:
    response = MagicMock()
    response.json.return_value = body
    return response


@pytest.fixture
def service(db):
    return Service.objects.create(secret_key=SECRET)  # noqa: S106


def test_verified_token_runs_the_view(service):
    with patch(POST, return_value=_answer({"success": True})):
        assert _view(_request()).content == b"ok"


def test_siteverify_is_called_with_the_default_timeout(service):
    with patch(POST, return_value=_answer({"success": True})) as post:
        _view(_request())

    assert post.call_args.kwargs["timeout"] == 5


@pytest.mark.parametrize("error", [requests.Timeout("slow"), requests.ConnectionError("down")])
def test_unreachable_verifier_refuses_the_token(service, error):
    view = MagicMock()

    with patch(POST, side_effect=error), pytest.raises(ValidationError) as refused:
        verify_recaptcha(view)(_request())

    assert refused.value.data == "Invalid CAPTCHA token"
    view.assert_not_called()


def test_unreadable_answer_refuses_the_token(service):
    response = MagicMock()
    response.json.side_effect = requests.JSONDecodeError("bad", "", 0)

    with patch(POST, return_value=response), pytest.raises(ValidationError):
        _view(_request())


@pytest.mark.parametrize("body", [{"success": False}, {}, ["success"]])
def test_rejected_token_is_refused(service, body):
    with patch(POST, return_value=_answer(body)), pytest.raises(ValidationError):
        _view(_request())


def test_missing_token_is_refused_without_a_call(service):
    with patch(POST) as post, pytest.raises(ValidationError):
        _view(_request(with_token=False))

    post.assert_not_called()


def test_no_active_service_runs_the_view_unchecked(db):
    Service.objects.create(secret_key=SECRET, is_active=False)  # noqa: S106

    with patch(POST) as post:
        assert _view(_request(with_token=False)).content == b"ok"

    post.assert_not_called()
