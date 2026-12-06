# Contributing

Thanks for helping improve Hack Location. Small fixes, clearer documentation,
and well-scoped utilities are welcome.

## Get started

1. Fork [usamadanbaiwa/hack-location](https://github.com/usamadanbaiwa/hack-location).
2. Clone your fork and create a branch for your change.
3. Use Python 3.10 or newer and create a virtual environment.
4. Run `python -m pip install -e .` from the repository root.
5. Run `python -m unittest discover -s tests -v` before and after your changes.

For larger features, open an issue describing the problem and proposed behavior
before starting implementation. Report vulnerabilities through [SECURITY.md](SECURITY.md).

## Working on the code

- Keep CLI behavior in `hack_location/cli.py`, provider logic in `client.py`, and
  reusable input/network helpers in `utils.py`.
- Prefer the standard library and explain any proposed runtime dependency.
- Use four-space indentation, descriptive names, and small functions.
- Validate input before network requests. Keep HTTPS verification enabled and
  use finite HTTP timeouts.
- Keep offline commands offline. Avoid hidden telemetry, shell execution,
  destructive self-updaters, and unrelated system changes.
- Preserve clear errors, JSON output, and documented exit codes.
- Mock HTTP and DNS in tests. Cover failure cases as well as expected results.
- Update help text, README examples, and the changelog when behavior changes.
- Do not commit real lookup reports, credentials, or personal data.

## Pull requests

Explain the problem, what changes for users, and how you tested it. Include
sample CLI output when relevant. Keep each pull request focused and call out
breaking behavior. The Windows/Linux CI checks should pass before merge.

By contributing, you acknowledge that the repository currently has no selected
license. Discuss licensing questions with the maintainer before substantial work.
