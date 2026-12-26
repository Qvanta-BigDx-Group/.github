# Security

Qvanta® builds quantum-safe security software. Treat this organization accordingly.

## Reporting a vulnerability

Do **not** open a public GitHub issue for security reports.

Email [security@qvanta.io](mailto:security@qvanta.io), or use the reporting path on [qvanta.io/company#security](https://qvanta.io/company#security). QVNT reports go through [token.qvanta.io/security](https://token.qvanta.io/security). Product help for the BigΔx™ apps is on [bigdx.co/support](https://bigdx.co/support). QVNT help is on [token.qvanta.io/support](https://token.qvanta.io/support).

Please include:
- Affected product or repository (if known)
- Description and impact
- Steps to reproduce or a proof-of-concept (if safe to share)
- Your contact details for follow-up

We will acknowledge receipt and coordinate disclosure.

## Secrets and credentials

- Never commit API keys, tokens, private keys, `.env` files, or customer data.
- Prefer GitHub Actions secrets / org secrets for CI.
- Rotate any credential that may have been exposed.

## Supported surfaces

Security updates are delivered through Qvanta product channels and private repositories maintained by `@Qvanta-BigDx-Group/qvanta-team`.

Public reporting files: [qvanta.io/.well-known/security.txt](https://qvanta.io/.well-known/security.txt)
