# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

from pathlib import Path

from django.conf import settings

BASE_DIR = Path(__file__).resolve().parent.parent
BASE_URL = getattr(settings, "API_BASE_URL", "api").strip("/")


CAPTCHA_TOKEN_HEADER_NAME = getattr(settings, "CAPTCHA_TOKEN_HEADER_NAME", "X-Recaptcha-Token")
CAPTCHA_URL = getattr(settings, "CAPTCHA_URL", "https://www.google.com/recaptcha/api/siteverify")
CAPTCHA_VERIFY_TIMEOUT = getattr(settings, "CAPTCHA_VERIFY_TIMEOUT", 5)  # seconds, siteverify request
