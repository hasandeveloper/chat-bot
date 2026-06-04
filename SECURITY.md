# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| latest (main) | ✅ |

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

If you discover a security vulnerability, please report it by emailing:

**hasanalitech@gmail.com**

Include as much detail as possible:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Any suggested fix (optional)

You will receive a response within **48 hours**. We ask that you give us reasonable time to address the issue before any public disclosure.

## Security Considerations for Self-Hosting

- **Never commit `.env`** — it contains API keys. It is listed in `.gitignore` and must stay untracked.
- **Redis** should not be exposed publicly. Use `REDIS_PASSWORD` in production.
- **CORS** — set `CORS_ORIGINS` to your specific frontend domain instead of `["*"]` in production.
- **Rate limiting** is enabled by default (60 req/min per IP). Adjust `RateLimitMiddleware` settings in [main.py](main.py) for your traffic needs.
- **LLM API keys** (OpenAI, Anthropic, Groq) should be rotated regularly and scoped to minimum required permissions.
