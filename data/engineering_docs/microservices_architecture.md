# MICROSERVICES ARCHITECTURE & API GATEWAY SPEC

## ARCHITECTURE OVERVIEW
The engineering platform is built using a decoupled microservices architecture with a central API Gateway routing requests to Auth, Billing, and Notification services.
Services communicate asynchronously via NATS JetStream messaging and use Redis for distributed caching.

## TROUBLESHOOTING & MONITORING
Metrics are exported via Prometheus endpoints and visualized in Grafana dashboards.
Database connections use PgBouncer connection pooling capped at 200 max connections per service instance.
