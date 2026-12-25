# Security Model and Limitations

CompilerCraft is an educational compiler demonstration, not a hardened multi-tenant code execution service.

## Current safeguards

- The application interprets a deliberately small language; it does not call a shell, invoke Python `eval`/ `exec`, or execute submitted source as native code.
- The compile endpoint rejects empty input and caps source text at 20,000 characters.
- The interpreter caps each `while` loop at 1,000 iterations, nested loop depth at 32, and function call depth at 64.
- Function calls use isolated local frames; caller-local variables are not implicitly exposed to called functions.
- The frontend escapes source-derived values before inserting them into HTML output.
- Unexpected server exceptions are logged server-side and return a generic client error.

## Deployment guidance

- Keep debug mode disabled in production.
- Use HTTPS at the hosting layer.
- Do not place credentials, API keys or private data in source code or screenshots.
- Apply provider-level request limits and abuse protection before exposing the compile endpoint to untrusted high-volume traffic.
- Review dependency updates and pin production dependencies deliberately.

## Important limitation

The current service does not implement authentication, per-user quotas, persistent user projects or a formal sandbox for arbitrary third-party code. The supported language is interpreted by application code and is intentionally limited. Do not market the application as a secure general-purpose online code runner.
