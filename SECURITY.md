# Security Policy

## Supported versions

Only the latest released version receives security fixes.

## Reporting a vulnerability

Please do **not** open a public issue. Use GitHub's private vulnerability reporting
(the "Security" tab, then "Report a vulnerability"), or email almustafizbappy@gmail.com.

Include the affected version, steps to reproduce and the impact. Expect a first reply
within about a week.

## Notes for users

- Report files and web pages are untrusted input.
- `ReportAnalyzer(url=...)` fetches whatever address it is given. If you pass user-supplied
  URLs from a server, validate them first to avoid server-side request forgery.
