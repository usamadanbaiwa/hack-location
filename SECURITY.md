# Security

Security fixes target the current code on the default branch. Older versions
are not maintained; use the current CLI rather than the legacy updater.

## Reporting a vulnerability

Do not post secrets, personal IP/location reports, or exploit details in public
issues. If GitHub's **Report a vulnerability** option is enabled, use the
repository's Security tab to submit a private report:

[Repository security](https://github.com/usamadanbaiwa/hack-location/security)

If private reporting is unavailable, open a minimal issue asking the maintainer
for a private reporting channel, without disclosing vulnerability details.

Include the affected version, operating system and Python version, impact,
minimal reproduction steps, and a suggested fix if available. Use synthetic
or redacted data. Response times are not guaranteed.

## Data handling

Explicit geolocation requests send the chosen public IP to `https://ipwho.is/`;
the provider also sees the caller's public egress IP. DNS resolution uses the
system resolver. `inspect` and `subnet` operate locally. The application stores
no reports unless `--output` is supplied and does not overwrite existing files.

Review exported reports before sharing. External provider responses should
always be treated as untrusted data.
