# Multi-Tenant Architecture for a Healthcare Payer Platform

> **Context:** A Blue Cross / Blue Shield–style health plan platform that serves members, employer groups, brokers, and partner/provider organizations. It runs across web portals, mobile apps, partner APIs, and white-labeled sites.
> **Audience:** Architects, engineering leads, security and compliance reviewers.
> **Status:** Reference architecture (draft)

---

## 1. Purpose and Scope

This document describes the techniques, strategies, and reference architecture for building a **multi-tenant** healthcare platform. It covers:

- **Tenancy models:** what a "tenant" is in a payer ecosystem and how tenants are isolated.
- **Application and code:** tenant context propagation, configuration, and feature flags.
- **API:** tenant resolution, authorization, rate limiting, and versioning.
- **Database:** isolation models, row-level security, encryption, and migrations.
- **Blob storage:** documents, EOBs, ID cards, and clinical attachments.
- **Compliance:** HIPAA, HITRUST, CMS Interoperability (FHIR), SOC 2, and state regulations.
- **C4 diagrams:** Level 1 (System Context) and Level 2 (Container).

---

## 2. Defining "Tenant" in a BCBS Ecosystem

The BCBS model is a federation of independent licensees (plans) that share brands and some infrastructure, such as BlueCard for out-of-area claims. Tenancy is therefore **hierarchical**, not flat.

```
Platform (Operator)
└── Plan / Licensee Tenant          e.g. "BCBS of State A", "BCBS of State B"
    ├── Line of Business             Commercial, Medicare Advantage, Medicaid, ACA/Exchange, FEP
    ├── Employer Group Tenant        ASO / fully-insured employer groups (white-label portals)
    ├── Partner Organization         TPAs, PBMs, brokers, vendors (dental, vision, behavioral)
    └── Provider Organization        Health systems, IPAs, clinics, individual practitioners
        └── Facility / Practice → Practitioner (NPI)
```

| Tenant Type | Examples | Isolation Need | Typical Model |
|---|---|---|---|
| **Plan / Licensee** | BCBS State A, State B | **Very high.** Separate legal entity, own data and contracts | Silo (dedicated DB/account) |
| **Line of Business** | Medicare Advantage, Medicaid | High. Different regulations (CMS, state Medicaid) | Schema or DB per LOB inside the plan |
| **Employer Group** | ACME Corp (ASO) | Medium. Branding, benefit config, reporting | Pool (shared DB, `tenant_id` + RLS) |
| **Partner Org** | PBM, TPA, broker agency | Medium–high. Scoped data sharing through BAAs | Pool plus scoped API grants |
| **Provider Org** | Health system, clinic | Medium. Sees only its own patients and claims | Pool plus relationship-based access |

**Key principle:** a *tenant* (data ownership boundary) is not the same as an *actor* (who is logged in). A provider user acts **across** tenant data only through explicit relationships (attribution, treatment, authorization). That cross-tenant access is always mediated and audited.

---

## 3. Tenancy Models and Strategy

### 3.1 The Three Classic Models

| Model | Description | Pros | Cons | Use For |
|---|---|---|---|---|
| **Silo** | Dedicated stack (account/subscription, DB, keys) per tenant | Strongest isolation, per-tenant compliance scope, noisy-neighbor free | Highest cost, operational sprawl | Plan/Licensee, government LOBs (Medicaid/FEP) |
| **Bridge** | Shared compute, separate DB/schema per tenant | Good isolation, simpler per-tenant restore and export | Migration fan-out, connection pooling complexity | LOB within a plan, large employer groups |
| **Pool** | Shared compute + shared DB, `tenant_id` discriminator | Cheapest, simplest ops, easy cross-tenant analytics | Isolation relies on code/RLS, noisy-neighbor risk | Employer groups, brokers, provider orgs, config data |

### 3.2 Recommended Hybrid: "Cell-Based Tiered Tenancy"

- **Cells:** each **plan/licensee** gets its own *cell*, a deployment stamp with its own cloud account/subscription, VPC, KMS keys, databases, and storage. This limits the blast radius of an incident or breach to one legal entity.
- **Within a cell:** employer groups, partners, and provider orgs are **pooled**, with row-level security and tenant-scoped encryption keys.
- **Tier promotion:** a pooled tenant (for example, a very large ASO employer) can be **promoted** to bridge (dedicated schema/DB) through a documented migration playbook. No code changes are needed because the data access layer is tenant-aware.
- **Global control plane:** tenant registry, identity federation, routing, billing/metering, and deployment orchestration run centrally, and they **never hold PHI**.

```
          ┌───────────────────── Control Plane (no PHI) ─────────────────────┐
          │ Tenant Registry · Routing · IdP Federation · Metering · CI/CD    │
          └───────────────┬───────────────────────┬──────────────────────────┘
                          │                       │
                ┌─────────▼────────┐    ┌─────────▼────────┐
                │ Cell: Plan A     │    │ Cell: Plan B     │   ... N cells
                │ (own account,    │    │ (own account,    │
                │  KMS, DBs, blob) │    │  KMS, DBs, blob) │
                │ pooled employers │    │ pooled employers │
                │ + providers      │    │ + providers      │
                └──────────────────┘    └──────────────────┘
```

---

## 4. C4 Level 1: System Context

```mermaid
C4Context
    title System Context: Multi-Tenant Health Plan Platform

    Person(member, "Member / Subscriber", "Views benefits, claims, ID cards, finds care, pays premiums")
    Person(employer, "Employer Group Admin", "Manages enrollment, eligibility, and reporting for their group")
    Person(broker, "Broker / Agent", "Quotes, sells, and services group and individual plans")
    Person(provider, "Provider / Practice Staff", "Checks eligibility, submits prior auths, views claims and remits")
    Person(planops, "Plan Operations Staff", "Care management, customer service, claims ops, tenant admins")

    Enterprise_Boundary(platform, "Health Plan Digital Platform") {
        System(hp, "Multi-Tenant Health Plan Platform", "Portals, mobile apps, APIs, and white-label sites serving multiple plans, LOBs, employers, partners, and providers")
    }

    System_Ext(idp, "Identity Providers", "Plan IdPs, employer SSO (SAML/OIDC), provider credentialing, ID proofing")
    System_Ext(core, "Core Admin System", "Claims adjudication, enrollment, billing (e.g. Facets, QNXT, HealthEdge)")
    System_Ext(bluecard, "BlueCard / Inter-Plan Network", "Out-of-area claims and eligibility between licensees")
    System_Ext(pbm, "PBM & Specialty Vendors", "Pharmacy, dental, vision, behavioral health")
    System_Ext(clearinghouse, "EDI Clearinghouse", "X12 270/271, 276/277, 278, 834, 835, 837")
    System_Ext(hie, "HIEs / EHRs / TEFCA", "Clinical data exchange via FHIR and CCD")
    System_Ext(cms, "CMS & State Agencies", "Interoperability, Medicare/Medicaid reporting, price transparency")
    System_Ext(payments, "Payment Processor", "Premium payments, HSA/FSA")
    System_Ext(tpapps, "Third-Party Apps", "Member-authorized apps via Patient Access API (SMART on FHIR)")

    Rel(member, hp, "Uses", "HTTPS / Mobile")
    Rel(employer, hp, "Administers group", "HTTPS")
    Rel(broker, hp, "Quotes and services", "HTTPS")
    Rel(provider, hp, "Eligibility, PA, claims", "HTTPS / FHIR / X12")
    Rel(planops, hp, "Operates", "HTTPS (internal)")

    Rel(hp, idp, "Federates authentication", "OIDC / SAML")
    Rel(hp, core, "Reads/writes claims, eligibility, enrollment", "API / events / batch")
    Rel(hp, bluecard, "Inter-plan eligibility and claims", "X12 / API")
    Rel(hp, pbm, "Benefits and accumulators", "API / SFTP")
    Rel(hp, clearinghouse, "EDI transactions", "X12 over AS2/SFTP")
    Rel(hp, hie, "Clinical exchange", "FHIR R4 / CCD")
    Rel(hp, cms, "Regulatory reporting and APIs", "FHIR / files")
    Rel(hp, payments, "Processes payments", "Tokenized API")
    Rel(tpapps, hp, "Member-consented data access", "SMART on FHIR / OAuth2")
```

**Context notes**

- The platform is the **system of engagement**. The core admin system stays the **system of record** for claims and enrollment.
- Each plan cell may integrate with a *different* core admin system. Adapters are chosen per tenant through configuration.
- Third-party app access (CMS-0057-F, the 21st Century Cures Act) is member-consented and scoped to that member's tenant.

---

## 5. C4 Level 2: Container

```mermaid
C4Container
    title Container Diagram: Multi-Tenant Health Plan Platform (single plan cell + control plane)

    Person(member, "Member")
    Person(provider, "Provider Staff")
    Person(employer, "Employer / Broker")
    System_Ext(tpapps, "Third-Party Apps")
    System_Ext(idp, "External IdPs")
    System_Ext(core, "Core Admin System")
    System_Ext(edi, "Clearinghouse / BlueCard")

    Boundary(cp, "Global Control Plane (no PHI)") {
        Container(registry, "Tenant Registry", "Service + Postgres", "Tenant hierarchy, tier, cell location, branding, feature flags, key refs")
        Container(ciam, "Identity Broker (CIAM)", "OIDC/SAML broker", "Federates IdPs, issues tenant-scoped tokens, MFA, ID proofing")
        Container(router, "Global Edge & Router", "CDN + WAF + Edge Functions", "Resolves tenant from host/path/token, routes to the correct cell")
        Container(metering, "Metering & Billing", "Service", "Per-tenant usage, cost allocation")
    }

    Boundary(cell, "Plan Cell (dedicated account / subscription)") {
        Container(web, "Web Portals (Micro-frontends)", "Angular/React SSR", "Member, Provider, Employer, Broker, and white-label sites; runtime theming per tenant")
        Container(mobile, "Mobile BFF", "Node/TypeScript", "Backend-for-frontend for iOS/Android apps")
        Container(gw, "API Gateway", "Kong / Apigee / APIM", "AuthN, tenant claim validation, rate limits per tenant, API products")
        Container(fhir, "FHIR Interop Service", "FHIR R4 server", "Patient Access, Provider Directory, Payer-to-Payer, Prior Auth (Da Vinci)")
        Container(domain, "Domain Services", "Containerized microservices", "Eligibility, Benefits, Claims, Prior Auth, Care Mgmt, Provider Directory, Enrollment")
        Container(authz, "Authorization Service", "OPA / Cedar / ReBAC", "Policy decisions: tenant, role, relationship, consent, 42 CFR Part 2")
        Container(integration, "Integration Hub", "Event bus + adapters", "Core admin, EDI (X12), vendor feeds; per-tenant adapter selection")
        ContainerDb(oltp, "Operational DB", "PostgreSQL (RLS)", "Pooled tenants with tenant_id + RLS; bridge tenants on dedicated schema/DB")
        ContainerDb(docdb, "Document / Cache", "Redis + Document store", "Sessions and read models; tenant-prefixed keys")
        ContainerDb(blob, "Blob Storage", "S3 / Azure Blob / GCS", "EOBs, ID cards, attachments, uploads; per-tenant prefix + KMS key")
        ContainerDb(lake, "Analytics Lakehouse", "Delta/Iceberg + Warehouse", "Tenant-partitioned, de-identified marts, HEDIS/Stars")
        Container(audit, "Audit & SIEM Pipeline", "Immutable log store", "PHI access logs, disclosures accounting, tamper-evident")
        Container(kms, "Key Management", "Cloud KMS / HSM", "Per-tenant data keys (envelope encryption), BYOK for plans")
    }

    Rel(member, router, "HTTPS")
    Rel(provider, router, "HTTPS")
    Rel(employer, router, "HTTPS")
    Rel(tpapps, gw, "SMART on FHIR")
    Rel(router, web, "Routes by tenant")
    Rel(router, mobile, "Routes by tenant")
    Rel(router, ciam, "Login")
    Rel(ciam, idp, "Federates")
    Rel(router, registry, "Tenant lookup (cached)")
    Rel(web, gw, "API calls with tenant-scoped JWT")
    Rel(mobile, gw, "API calls with tenant-scoped JWT")
    Rel(gw, domain, "mTLS")
    Rel(gw, fhir, "mTLS")
    Rel(domain, authz, "Policy check")
    Rel(fhir, authz, "Policy check")
    Rel(domain, oltp, "SQL with SET app.tenant_id")
    Rel(domain, docdb, "Tenant-prefixed keys")
    Rel(domain, blob, "Pre-signed, tenant-scoped URLs")
    Rel(domain, integration, "Events / commands")
    Rel(integration, core, "API / batch")
    Rel(integration, edi, "X12")
    Rel(oltp, lake, "CDC, partitioned by tenant")
    Rel(domain, audit, "PHI access events")
    Rel(blob, kms, "Envelope encryption")
    Rel(oltp, kms, "TDE + column encryption")
    Rel(gw, metering, "Usage events")
```

---

## 6. Tenant Resolution and Context Propagation (Code)

### 6.1 Resolution Order

The tenant is resolved **once at the edge** and then **verified at every hop**. Nothing downstream trusts a tenant value supplied by the client.

| Order | Source | Example | Used For |
|---|---|---|---|
| 1 | **Hostname** | `members.bcbs-statea.com`, `acme.benefits.bcbs-statea.com` | Branding, pre-login routing |
| 2 | **Path prefix** | `/t/acme/...` | Shared domains, partner portals |
| 3 | **Token claim** (authoritative) | `tid`, `plan_id`, `lob`, `org_id` in the JWT | All data access after login |
| 4 | **mTLS client cert / API key** | Partner system-to-system calls | B2B and EDI APIs |

**Rule:** after authentication, the **token claim wins**. If the hostname tenant and the token tenant differ, reject the request with 403 and log a security event.

### 6.2 Tenant Context Object

```typescript
// Carried through every request, message, and job
export interface TenantContext {
  planId: string;            // licensee (cell) id
  tenantId: string;          // leaf tenant: employer group, partner, or provider org
  tenantPath: string[];      // ['plan-a', 'commercial', 'employer-acme']
  lob: 'COMMERCIAL' | 'MA' | 'MEDICAID' | 'ACA' | 'FEP';
  tier: 'POOL' | 'BRIDGE' | 'SILO';
  dataResidency: string;     // e.g. 'us-east'
  actor: {
    sub: string;
    type: 'MEMBER' | 'PROVIDER' | 'EMPLOYER_ADMIN' | 'BROKER' | 'PLAN_STAFF' | 'SYSTEM';
    orgId?: string;          // provider/partner org of the actor
    npi?: string;
    delegatedFor?: string;   // proxy / personal representative
  };
  consentScopes: string[];   // e.g. ['patient/*.read', 'part2:none']
  correlationId: string;
}
```

### 6.3 Propagation Techniques

- **HTTP:** a middleware validates the JWT, builds `TenantContext`, and stores it in async-local storage (`AsyncLocalStorage` in Node, `ScopedValue`/MDC in Java, `AsyncLocal<T>` in .NET).
- **Outbound calls:** forward the **original token**, or use token exchange (RFC 8693) for a downscoped token. Never forward bare `X-Tenant-Id` headers between trust zones.
- **Messaging:** every event envelope carries `tenantId`, `planId`, and `correlationId` as headers. Consumers rebuild the context and **reject events without one**.
- **Background jobs:** schedulers fan out **per tenant** and set context before each unit of work. There are no "all tenants" queries in job code paths.
- **Logging/tracing:** `tenant_id` goes on every log line and span (OpenTelemetry baggage). PHI never goes in logs.

```typescript
// Express/NestJS-style middleware (illustrative)
export function tenantContextMiddleware(registry: TenantRegistry) {
  return async (req, res, next) => {
    const claims = await verifyJwt(req.headers.authorization);   // signature, aud, exp
    const hostTenant = await registry.resolveByHost(req.hostname); // cached
    if (hostTenant && hostTenant.planId !== claims.plan_id) {
      securityEvents.emit('TENANT_MISMATCH', { host: req.hostname, sub: claims.sub });
      return res.status(403).end();
    }
    const tenant = await registry.get(claims.tid);                // tier, residency, flags
    const ctx: TenantContext = buildContext(claims, tenant, req);
    tenantStore.run(ctx, next);                                    // AsyncLocalStorage
  };
}
```

### 6.4 Tenant-Aware Configuration and Customization

Tenants are customized with **configuration, not code forks**.

| Concern | Technique |
|---|---|
| Branding / white-label | Design tokens (CSS variables) and logos loaded from the tenant registry at SSR time. Co-branding rules for BCBSA trademark compliance |
| Content | Headless CMS with per-tenant content spaces and inheritance: platform → plan → employer |
| Benefits & rules | Rules engine / decision tables keyed by `plan + lob + group + effective date` |
| Features | Feature flags evaluated with `tenantPath` targeting (LaunchDarkly, OpenFeature) |
| Integrations | Adapter registry: `tenant → { coreAdmin: 'facets-v5', pbm: 'vendor-x' }` |
| Localization / accessibility | Per-tenant locale sets (Section 1557 language access). WCAG 2.2 AA baseline for all tenants |

**Anti-pattern:** `if (tenantId === 'acme') { ... }` in code. Put every per-tenant difference behind configuration, flags, or strategy/adapter interfaces.

---

## 7. API Architecture

### 7.1 API Surfaces

| Surface | Consumers | Standard | Tenancy Enforcement |
|---|---|---|---|
| **Experience APIs / BFFs** | Web and mobile portals | REST/GraphQL | JWT `tid` + RLS |
| **FHIR APIs** | Third-party apps, providers, other payers | FHIR R4, US Core, CARIN BB, Da Vinci PDex/PAS/CRD/DTR | SMART scopes + member/patient compartment |
| **Partner APIs** | TPAs, PBMs, brokers, employers | REST + OAuth2 client credentials / mTLS | Client ↔ tenant binding in the registry |
| **EDI** | Clearinghouses, BlueCard | X12 5010 | Trading-partner agreement → tenant mapping |
| **Internal APIs** | Service to service | gRPC/REST over mTLS (service mesh) | Propagated token + policy checks |

### 7.2 Gateway Responsibilities

1. **Authenticate:** validate the JWT/mTLS and reject tokens not issued for this cell (`aud`/`iss` per cell).
2. **Bind tenant:** make sure the API client is registered to the tenant it is calling.
3. **Rate limit and quota per tenant:** token bucket keyed by `tenantId + clientId`. Tiered plans prevent noisy neighbors.
4. **Schema validation:** OpenAPI / FHIR profile validation at the edge.
5. **Meter:** emit usage events for chargeback.
6. **Strip spoofable headers:** drop any inbound `X-Tenant-*` headers and re-inject them from verified claims.

### 7.3 Authorization Model (Beyond RBAC)

Healthcare access is **relationship- and consent-driven**. Layer the checks:

```
Decision = TenantBoundary  AND  Role(RBAC)  AND  Relationship(ReBAC)  AND  Consent  AND  SensitiveDataRules
```

| Layer | Example |
|---|---|
| Tenant boundary | A user in employer `acme` cannot reach data of employer `globex` |
| RBAC | `provider_billing` can view remits but not clinical notes |
| ReBAC | A provider can view member X only if a treatment/attribution relationship or an active PA exists |
| Consent | The member opted out of HIE sharing; a proxy has a personal-representative grant for a minor |
| Sensitive data | 42 CFR Part 2 (SUD), behavioral health, HIV, reproductive health, and adolescent confidentiality (state law) |

Use a policy engine (OPA/Rego, AWS Cedar, or OpenFGA/SpiceDB for ReBAC) as a **central, versioned, tested** decision point. Enforcement happens in the services.

```rego
# OPA (illustrative): provider claim access
allow {
  input.actor.type == "PROVIDER"
  input.resource.tenant_path[0] == input.actor.plan_id
  input.resource.billing_npi == input.actor.npi
  not sensitive_restricted
}
sensitive_restricted {
  input.resource.part2 == true
  not input.consent.part2_disclosure[input.actor.org_id]
}
```

### 7.4 Versioning and Tenant Rollout

- Use URI or header versioning (`/v2/claims`). FHIR APIs are versioned by IG version.
- Use **ring-based rollout per tenant:** internal tenant → pilot employer → one plan cell → all cells.
- Each tenant can pin an API version for a deprecation window defined in partner contracts.

---

## 8. Database Architecture

### 8.1 Isolation Patterns by Tier

| Tier | Physical Layout | Tenant Enforcement | Backup/Restore |
|---|---|---|---|
| **Pool** | Shared tables, `tenant_id` column | Postgres **RLS** + app filters + composite keys | Point-in-time restore for the whole DB. Per-tenant restore through logical export |
| **Bridge** | Schema-per-tenant or DB-per-tenant on a shared cluster | Connection routing by `search_path`/DB. RLS still enabled as defense in depth | Per-tenant logical backups |
| **Silo** | Dedicated cluster in the plan's cell | Network + IAM + separate KMS key | Fully independent |

### 8.2 Pooled Schema Design

```sql
-- Every PHI table carries tenant keys; tenant_id leads composite PKs/indexes
CREATE TABLE claim (
  tenant_id     uuid        NOT NULL,
  plan_id       uuid        NOT NULL,
  claim_id      uuid        NOT NULL,
  member_id     uuid        NOT NULL,
  billing_npi   varchar(10),
  lob           varchar(16) NOT NULL,
  service_from  date        NOT NULL,
  status        varchar(20) NOT NULL,
  is_part2      boolean     NOT NULL DEFAULT false,
  payload_enc   bytea,                       -- app-level encrypted sensitive fields
  created_at    timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, claim_id),
  FOREIGN KEY (tenant_id, member_id) REFERENCES member (tenant_id, member_id)
) PARTITION BY LIST (plan_id);

ALTER TABLE claim ENABLE ROW LEVEL SECURITY;
ALTER TABLE claim FORCE ROW LEVEL SECURITY;          -- applies to table owner too

CREATE POLICY tenant_isolation ON claim
  USING      (tenant_id = current_setting('app.tenant_id')::uuid)
  WITH CHECK (tenant_id = current_setting('app.tenant_id')::uuid);
```

```typescript
// Data access layer: every transaction sets tenant context; the pool role has no BYPASSRLS
await db.transaction(async (tx) => {
  await tx.raw(`SELECT set_config('app.tenant_id', ?, true)`, [ctx.tenantId]); // tx-local
  return tx('claim').where({ member_id: memberId });
});
```

**Guardrails**

- The application DB role is **not** the table owner and has **no `BYPASSRLS`**. Migrations run under a separate role.
- Use **composite foreign keys** that include `tenant_id`, so a row can never reference another tenant's row.
- Always use `set_config(..., true)` (transaction-local) so pooled connections (PgBouncer) cannot leak context.
- Automated tests prove that a query run with tenant A's context **returns zero rows** of tenant B's data. These tests run in CI for every table.
- Hierarchical tenants: store a `tenant_path` (ltree) where a plan-staff role needs access "to all employers under Plan A".

### 8.3 Cross-Tenant and Provider Access

Providers span many members and employer groups. Do **not** give them a broad tenant scope. Instead:

- Maintain an **access relationship table** (`provider_org ↔ member ↔ relationship ↔ valid_from/to`), fed by attribution, claims, PA, and panel data.
- Serve provider views from a **provider-scoped read model**, projected from events, containing only fields the provider is entitled to see.
- Log every cross-tenant read to the audit pipeline with the justification (relationship id).

### 8.4 Encryption

| Layer | Technique |
|---|---|
| At rest | TDE / storage encryption with a **per-cell CMK**. BYOK/HYOK available to plans that require it |
| Field level | Envelope encryption of high-sensitivity fields (SSN, Part 2 data, clinical notes) with **per-tenant data keys** |
| Searchable identifiers | Deterministic encryption or keyed hashes (HMAC) for exact-match lookups (member ID, SSN last-4) |
| In transit | TLS 1.2+ everywhere, mTLS inside the mesh |
| Crypto-shredding | Destroying a tenant's data key makes its data unrecoverable, which supports contract termination and offboarding |

### 8.5 Migrations at Scale

- **Expand → migrate → contract:** backward-compatible schema changes only.
- Migration orchestrator fans out across **cells and bridge tenants** with canaries, per-tenant status tracking, and pause/resume.
- Enforce a tenant-aware lint in CI: new tables must have `tenant_id`, RLS enabled, and a tenant-leading index.

### 8.6 Analytics and Reporting

- CDC (Debezium / native) streams into a lakehouse **partitioned by `plan_id/tenant_id`**.
- Employer reporting uses **de-identified or limited datasets** (HIPAA Safe Harbor / Expert Determination) unless the plan sponsor has a documented, permitted purpose.
- Warehouse row access policies (Snowflake/BigQuery/Databricks Unity Catalog) mirror the operational RLS.
- Cross-plan analytics (for example, BCBSA-level) use **only** aggregated or de-identified data under data-use agreements.

---

## 9. Blob Storage Architecture

### 9.1 What Gets Stored

EOBs, ID card images, prior-auth attachments (clinical documents), appeals and grievances, member uploads (receipts, forms), provider contracts, 834/835/837 EDI archives, and price-transparency files (public).

### 9.2 Layout and Isolation

| Tier | Layout |
|---|---|
| Pool | One bucket/container per **cell + data class**. Key prefix `/{tenantId}/{domain}/{yyyy}/{mm}/{objectId}` |
| Bridge | Dedicated bucket/container per tenant |
| Silo | Dedicated storage account in the plan's cell |
| Public (MRF / price transparency) | Separate account with **no PHI**, served through CDN |

```
s3://planA-phi-docs-prod/
  ├── 3f9a…(tenant acme)/eob/2026/09/0b1c….pdf
  ├── 3f9a…(tenant acme)/pa-attachments/2026/09/77de….pdf
  └── 8c21…(tenant globex)/id-cards/2026/09/aa90….png
```

### 9.3 Controls

- **Object keys are opaque** (UUIDs). No member names, member IDs, or other PHI in keys or metadata.
- **Per-tenant encryption keys:** SSE-KMS with the tenant's key (or a bucket key per tenant for bridge/silo). The key policy only allows the cell's service roles.
- **Access only through pre-signed URLs** (S3 pre-signed, Azure user-delegation SAS, GCS signed URLs):
  - Generated by the domain service **after** the authorization check.
  - Short TTL (≤ 5 minutes) and scoped to a single object and a single verb.
  - Download events are written to the audit log.
- **IAM conditions** restrict service roles by prefix (for example, `s3:prefix` = `${aws:PrincipalTag/tenant}/*`, via ABAC session tags from token exchange).
- **Upload pipeline:** quarantine bucket → malware scan → content-type validation → optional OCR/classification (detects Part 2 or behavioral health documents) → promote to the tenant prefix.
- **Retention and legal hold:** lifecycle policies per data class. Examples: 10 years for Medicare Advantage records (CMS), state-specific medical record rules, and object lock (WORM) for audit and EDI archives.
- **Replication:** cross-region replication inside the **same residency boundary**, using the same per-tenant keys.
- **Offboarding:** delete the prefix and bucket, or crypto-shred the tenant key, and produce a certificate of destruction.

---

## 10. Security, Privacy, and Compliance

| Requirement | Architectural Response |
|---|---|
| **HIPAA Privacy/Security Rules** | Minimum-necessary via ABAC/ReBAC, audit controls, encryption, BAAs with every subprocessor |
| **HITRUST CSF / SOC 2 Type II** | Per-cell control evidence, IaC-enforced baselines, continuous compliance scanning |
| **42 CFR Part 2** | Data segmentation (`is_part2` flags, security labels on FHIR resources), consent-gated disclosure, redisclosure notices |
| **CMS Interoperability & Prior Auth (CMS-0057-F)** | FHIR Patient Access, Provider Access, Payer-to-Payer, and Prior Auth APIs per plan/LOB tenant |
| **State privacy / minors' confidentiality** | Policy rules parameterized per plan and state |
| **Accounting of disclosures** | Immutable audit store queryable by member, retained ≥ 6 years |
| **Breach containment** | Cell isolation plus per-tenant keys narrow the scope of any notification |
| **Identity assurance** | NIST 800-63 IAL2/AAL2 for members and providers, phishing-resistant MFA for staff |

**Audit event schema (minimum)**

```json
{
  "ts": "2026-09-24T14:03:11Z",
  "cell": "plan-a",
  "tenant_id": "acme",
  "actor": { "sub": "u-123", "type": "PROVIDER", "org_id": "hs-9", "npi": "1234567890" },
  "action": "READ",
  "resource": { "type": "Claim", "id": "c-555", "member_ref": "hash:ab12…" },
  "basis": { "relationship_id": "rel-77", "purpose": "TREATMENT" },
  "decision": "PERMIT",
  "policy_version": "authz-2026.09.2",
  "correlation_id": "f0e1…"
}
```

---

## 11. Operations and Observability

- **Tenant-aware observability:** SLOs, error budgets, and dashboards sliced by `plan_id`/`tenant_id`. Alert when a single tenant consumes more than X% of shared capacity.
- **Noisy-neighbor controls:** per-tenant rate limits, queue partitioning, DB statement timeouts, and workload isolation (separate worker pools for large tenants and batch EDI).
- **Tenant lifecycle automation**, all through the control plane and fully codified (IaC, GitOps):
  1. *Onboard:* registry entry → keys → IdP federation → branding → config → smoke tests.
  2. *Promote tier:* pool → bridge through logical replication and cutover.
  3. *Offboard:* data export (FHIR bulk / flat files) → retention hold → crypto-shred → attestation.
- **DR:** per-cell RPO/RTO targets (for example, RPO ≤ 15 min, RTO ≤ 4 h for member-facing services). DR runs in-region-pair within residency limits, and each cell is tested independently.
- **Cost allocation:** tag every resource with `cell` and `tenant` (where dedicated). Metered usage attributes pooled costs.

---

## 12. Testing Strategy for Tenant Isolation

| Test Type | What It Proves |
|---|---|
| **RLS contract tests** | Every table returns 0 rows under a foreign tenant context, and writes with the wrong `tenant_id` fail |
| **API tenancy fuzzing** | Swapping IDs across tenants (IDOR) always yields 403/404 |
| **Policy unit tests** | OPA/Cedar policies are tested against a matrix of actor × relationship × consent × sensitivity |
| **Blob access tests** | Pre-signed URLs cannot be reused across objects or tenants and expire correctly |
| **Chaos / noisy neighbor** | Load on tenant A does not breach tenant B's SLOs |
| **Pen tests / red team** | Tenant-escape scenarios are included in annual HITRUST and pen-test scope |
| **Synthetic data** | Non-production uses synthetic members (e.g. Synthea), never production PHI |

---

## 13. Decision Summary

| Decision | Choice | Rationale |
|---|---|---|
| Top-level isolation | **Cell per plan/licensee** | Separate legal entities, contracts, and breach scope |
| Intra-cell isolation | **Pool with RLS**, promotable to bridge | Cost efficiency for thousands of employer/provider orgs |
| Tenant source of truth | **Signed token claims**, verified per hop | Prevents header spoofing and confused-deputy attacks |
| Authorization | **Central policy engine (RBAC + ReBAC + consent)** | Healthcare access is relationship- and consent-based |
| Encryption | **Per-cell CMK + per-tenant data keys** | Crypto-shredding, BYOK, limited blast radius |
| Blob access | **Pre-signed, short-lived, post-authorization URLs** | No direct bucket access and full auditability |
| Customization | **Configuration, flags, and adapters, never forks** | One codebase and predictable releases |
| Interop | **FHIR R4 + X12 per tenant** | CMS mandates and the BlueCard ecosystem |

---

## 14. Glossary

- **ASO:** Administrative Services Only (self-funded employer; the plan administers but the employer bears the risk).
- **BlueCard:** BCBSA inter-plan program for processing out-of-area claims.
- **Cell / deployment stamp:** an independently deployable, isolated copy of the platform stack.
- **LOB:** Line of Business (Commercial, Medicare Advantage, Medicaid, ACA, FEP).
- **RLS:** Row-Level Security.
- **ReBAC:** Relationship-Based Access Control.
- **SMART on FHIR:** an OAuth2 profile for healthcare app authorization.
- **Part 2:** 42 CFR Part 2, federal confidentiality rules for substance use disorder records.
