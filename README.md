# FixByte Community

**Open-source repair shop workflow and customer tracking software.**

FixByte Community aims to make digital service management accessible to independent repair shops and small technical service businesses, without requiring expensive enterprise software.

[**Try the live interactive demo**](https://fixbyte-community.onrender.com/) · [Documentation](demo/README.md) · [Roadmap](ROADMAP.md) · [Report an issue](https://github.com/Kagan377/fixbyte-community/issues)

> The hosted preview uses synthetic data. No registration or real payment is required. Free hosting may take a minute to start after inactivity.

## Why FixByte?

Independent repair businesses often manage service orders, customer approvals, repair progress and payments across paper records, spreadsheets and separate messaging tools. FixByte brings these workflows together and gives customers a transparent, QR-enabled way to follow their repair progress.

The Community edition is intended to provide an accessible, self-hostable foundation that small businesses and developers can adapt to their needs.

## Project background and maintainer

FixByte was founded and is maintained by **Ali Kağan Yüksel** ([@Kagan377](https://github.com/Kagan377)), a Computer Engineering undergraduate at Gazi University, Türkiye.

The original FixByte project participated in Emergent's 2026 [Building Türkiye challenge](https://emergent.sh/ai-contests/building-turkiye). Its selection among the top 100 was [publicly announced by the maintainer](https://tr.linkedin.com/posts/ali-ka%C4%9Fan-y%C3%BCksel-7b3255412_buildingt%C3%BCrkiye-emergent-activity-7505677287552548865-uIo9); the maintainer subsequently reports a top-ten finish. The latter placement has not yet been linked to an independent public results page.

FixByte Community builds on that earlier product, with a dedicated open-source repository launched in December 2026. The commercial edition remains separate and private.

## Explore the live demo

| Area | Available in the hosted preview |
| --- | --- |
| Dashboard | Operational summary, workflow statistics and quick actions |
| Service orders | Create synthetic repair orders, search, filter, update status and mark delivery |
| Customers and devices | Sample customer lists, service history and device views |
| Finance | Quotes, approval, simulated payment accounting and remaining balances |
| Tracking | Public customer tracking pages and QR codes |
| Reporting | CSV exports and printable sample receipts/reports |
| Inventory and settings | Browser-session simulations of stock movements, team and business settings |

Service creation, status changes, quotes, simulated payments and delivery are stored in isolated, short-lived MongoDB sessions. Inventory, extra customer entries, staff and business settings are browser-session simulations and reset when reloaded. No real accounts, personal-data forms, external messaging, uploads or payments are exposed.

The preview is inspired by the original Emerald Glass interface; it is not the complete original React application.

## Technology and development

- Python / FastAPI and MongoDB for the hosted preview.
- Dependency-free, reusable Python repair status and workflow helpers.
- Responsive JavaScript interface with dark and light themes.
- Docker deployment and GitHub Actions unit, database integration and container build tests.
- AGPL-3.0-only licensing for the published Community source.

See [CI results](https://github.com/Kagan377/fixbyte-community/actions) and [deployment instructions](demo/README.md).

### Run the workflow unit tests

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

## Roadmap and open-source development goals

As an independent student-led project, FixByte Community aims to use development resources efficiently and maintain a useful, reliable open-source codebase. Additional access to coding agents such as Codex would support the following concrete work:

- Separate and publish the full standalone Community application after security and third-party rights review.
- Expand automated tests for authentication, tenant isolation, repair workflows and customer-facing tracking.
- Review vulnerabilities, dependency updates and privacy protections.
- Improve reproducible Docker installation, CI, release automation and contributor documentation.
- Extend accessibility, localization and maintainability, and incorporate feedback from repair businesses and contributors.

The project is in active early development. Full application deployment, commercial feature separation and comprehensive security validation remain pending. We do not claim production readiness, established adoption or existing sponsorship.

## Contributing

Bug reports, documentation improvements, workflow tests, accessibility and localization contributions are welcome.

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md) and [ROADMAP.md](ROADMAP.md).

## License

The published Community source is licensed under the [GNU Affero General Public License v3.0](LICENSE) (AGPL-3.0-only). The license applies to this repository, not the separate private commercial edition. Additional application files and assets require third-party rights and license compatibility review before publication.
