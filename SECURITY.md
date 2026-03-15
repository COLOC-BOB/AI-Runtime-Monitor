# Security Policy

## Supported Versions

AI Runtime Monitor is an early-stage open-source project. Security fixes are applied to the latest version on the main branch.

| Version | Supported |
|--------|-----------|
| main   | yes       |
| older releases | no |

Users are encouraged to stay up to date with the latest release.

---

## Reporting a Vulnerability

If you discover a security vulnerability, please **do not open a public issue**.

Instead, report it privately using one of the following methods:

- Open a **private security advisory** on GitHub
- Contact the maintainers directly via email (to be defined in repository settings)

When reporting a vulnerability include:

- description of the vulnerability
- steps to reproduce
- potential impact
- possible mitigation if known

Providing a minimal proof-of-concept is helpful but not required.

---

## Responsible Disclosure

Please allow maintainers reasonable time to investigate and fix the issue before publicly disclosing it.

Typical process:

1. vulnerability report received
2. investigation and confirmation
3. fix developed
4. patch released
5. coordinated disclosure

---

## Scope

Security concerns may include but are not limited to:

- unauthorized access to traces or data
- bypass of API key authentication
- privilege escalation in admin endpoints
- data leakage through ingestion or capture modes
- vulnerabilities in SDK instrumentation

---

## Security Considerations for Deployment

When deploying AI Runtime Monitor:

- protect the **admin endpoints** behind a reverse proxy
- set a strong `ADMIN_API_KEY`
- restrict database access to the backend container
- avoid exposing the database directly to the internet
- rotate project API keys if compromise is suspected

---

## Security Updates

Security fixes will be documented in the project's **CHANGELOG.md**.

Users should upgrade to the latest version when a security patch is released.
