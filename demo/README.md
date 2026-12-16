# Hosted workflow preview

This intentionally narrow public demo uses the published FixByte service-status module and a dedicated MongoDB database. It is **not** the complete React/FastAPI repair-shop system.

Visitors receive five synthetic orders and can create up to ten more from fixed catalogs. Status changes, quotes, example payment accounting and delivery are stored in isolated MongoDB sessions. Tracking, QR, printable demo receipts and CSV exports work with synthetic data. The Emerald Glass-inspired interface includes dashboard, service orders, customers, devices, finance, inventory, reports and settings. Inventory, extra customer list entries, staff and settings are browser-session simulations and reset on reload. No real accounts, free-text customer forms, file uploads, external messages, AI services or actual payments are exposed.

The dedicated `preview_sessions` collection stores only synthetic records, hashed session IDs and random tracking codes; sessions expire after 45 minutes. A separate TTL collection limits new sessions to 200 per UTC day, with at most 60 status updates per session. These limits reduce resource usage; this is not a comprehensive abuse or security audit.

## Render
- Docker runtime, root Dockerfile, Free tier.
- Set `FIXBYTE_ENABLE_DEMO=true`, `DB_NAME=fixbyte_community`, `MONGO_URL` (secret), and `PUBLIC_APP_URL` to the assigned HTTPS URL.
- Health check: `/api/health`. Add the service's actual outbound IP ranges to MongoDB Atlas Network Access; never expose the Atlas password or set a public admin account.
- The demo does not use JWT_SECRET, MFA keys, SMTP, storage, or AI configuration.
- Keep this service separate from all real customer data.

The full local Community application is a separate release candidate awaiting dependency/rights review and full end-to-end validation.
