# Platform standards

Reference conventions for self-service ingestion and governed data products on a shared data fabric.

## Naming conventions

| Asset | Pattern | Example |
|-------|---------|---------|
| Pipeline ID | `{domain}_{entity}_{layer}` | `insurance_claims_bronze` |
| Airflow DAG | `ingest__{domain}__{pipeline_id}` | `ingest__insurance_finance__insurance_claims_bronze` |
| Bronze table | `bronze_{domain}.{entity}` | `bronze_insurance.claims` |
| Silver table | `silver_{domain}.{entity}` | `silver_insurance.claims` |
| Gold data product | `gold_{domain}.{product}` | `gold_insurance.claims_kpi` |

## Layer responsibilities

- **Bronze**: raw or lightly typed landing, schema-on-read, retention aligned to source contracts.
- **Silver**: conformed entities, PII handling, deduplication, business keys enforced.
- **Gold**: curated data products exposed to BI, APIs, and downstream ML features.

## Deployment checklist

1. Pipeline spec reviewed by domain owner and platform team.
2. DDL generated and peer-reviewed (`DDLGenerator`).
3. Data contract linked (schema, SLA, PII classification).
4. DAG deployed to non-prod; integration tests green.
5. Observability hooks enabled (task duration, row counts, freshness).
6. Promotion approved via change record; prod deploy during agreed window.

## Release practices

- Use immutable pipeline specs stored in version control.
- Tag releases with semantic versions for platform libraries.
- Roll back by redeploying the previous spec hash, not manual hotfixes.
- Document breaking schema changes in the data contract changelog.

## PII and GDPR

- Declare `pii_fields` in every ingestion spec touching personal data.
- Hash or tokenise PII before silver layer unless contract explicitly allows otherwise.
- Apply column-level access in the consumption layer (SQL engine / catalog RBAC).
