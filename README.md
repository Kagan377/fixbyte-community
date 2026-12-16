# FixByte Community

Early development preview of a community-oriented repair shop management and customer tracking project, derived from FixByte 2.0.

## Available now

A dependency-free Python module for repair workflow status labels, grouping, progress and transition presentation. This is a reusable part of the existing FixByte application, not the complete web application or an authorization engine.

### Run the tests

Python 3.11 or later:

```bash
git clone https://github.com/Kagan377/fixbyte-community.git
cd fixbyte-community
python -m unittest discover -s tests -v
```

### Example

```python
from fixbyte_community.service_status import decorate

statuses = [
    {"name": "Teslim alındı", "order": 0},
    {"name": "Onarım devam ediyor", "order": 1},
    {"name": "Teslime hazır", "order": 2},
]
print(decorate({"status": "Onarım devam ediyor"}, statuses))
```

## Hosted demo preview

A limited interactive preview is available in the `demo/` directory. It uses the service-status module and a dedicated MongoDB database for short-lived synthetic sessions. It supports viewing and updating sample service statuses, public tracking and QR codes without registration. See [deployment instructions](demo/README.md). Live hosting and integration validation are pending; it is not the complete repair-shop application.

## Planned application

Repair orders, basic customer management, customer-facing QR tracking and printable service receipts. Full application deployment, commercial feature separation and security validation are still pending. The commercial repository remains separate and private.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md) and [ROADMAP.md](ROADMAP.md).

## Licensing and status

The current Community source is licensed under [GNU AGPL v3.0](LICENSE) (AGPL-3.0-only). This license applies to the published Community code, not the separate private commercial edition. Additional application files and assets require a third-party rights and license compatibility review before publication. No full application release, production readiness, adoption figures or external sponsorship are claimed.
