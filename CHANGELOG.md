# Changelog

## 2.0.1 — 2026-11-29

- The app is listed in the module registry: its AppConfig sets `is_volkanos = True`, so django-munin's
  `GET /api/munin/v2/` reports it under the key `captcha`. Before, the registry left it out although it was installed.
  Its label there and in the Django admin is "Captcha" (was "Django_Captcha").
- The siteverify request has a timeout: new setting `CAPTCHA_VERIFY_TIMEOUT` (seconds, default `5`). A timeout, a
  connection error or an answer that is not JSON counts as a failed verification: the view does not run and the
  request is refused with "Invalid CAPTCHA token", as for `success: false` (was: an unbounded wait, or a server
  error). The failure is logged as a warning with the error type.
