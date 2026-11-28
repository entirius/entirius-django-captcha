# Changelog

## Unreleased

- The siteverify request has a timeout: new setting `CAPTCHA_VERIFY_TIMEOUT` (seconds, default `5`). A timeout, a
  connection error or an answer that is not JSON counts as a failed verification: the view does not run and the
  request is refused with "Invalid CAPTCHA token", as for `success: false` (was: an unbounded wait, or a server
  error). The failure is logged as a warning with the error type.
