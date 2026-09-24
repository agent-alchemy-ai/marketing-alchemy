> *“Know your stories, know your architecture, and make every answer land on the problem you solved.”*

* **FIT — Jacob Fandel, VP Engineering**

  * **Goal:** Demonstrate that you communicate clearly, collaborate well, operate at principal level, and understand the realities of a shared healthcare platform. Stellarus specifically needs customer-isolated, multi-tenant architecture as it expands across multiple health plans. 
  * **Opening positioning**

    * Principal/Application Architect who is still technical and hands-on.
    * Translate **business/product goals → architecture → actionable engineering work**.
    * Comfortable working across executives, product, architects, and engineering teams.
    * Prefer pragmatic architecture: solve the actual business problem rather than introduce technology for its own sake.
  * **Communication style**

    * Start by understanding **problem, constraints, risk, and desired outcome**.
    * Explain architecture at the appropriate abstraction level.
    * Use diagrams/models/ADRs/specifications when they reduce ambiguity.
    * Architecture is successful when teams can **actually implement it**.
    * Strong history bridging Product/UX and engineering. 
  * **Multi-tenant architecture — major talking point**

    * Relatient Patient Messaging is your strongest example.
    * Medical SaaS serving multiple healthcare organizations.
    * AWS Cognito authentication plus **custom roles/permissions** for web and API applications. 
    * Discuss tenant isolation across:

      * Identity/authentication.
      * Authorization and RBAC.
      * Data ownership/isolation.
      * Configuration.
      * Logging/auditing.
      * Operational telemetry.
      * Deployment/versioning.
    * Key principle: **shared platform does not mean shared access**.
    * Tenant context should be explicit and enforced server-side rather than trusted from the client.
  * **Security / safety / maintenance**

    * Least privilege and defense in depth.
    * Authentication separated from authorization.
    * Auditability for sensitive operations.
    * Observability and traceability across distributed services.
    * Backward-compatible APIs and controlled migrations.
    * Automated testing around tenant boundaries.
    * Treat cross-tenant data leakage as a catastrophic architectural failure.
  * **Good stories**

    * **Relatient:** multi-tenant healthcare platform/security.
    * **Patterson:** enterprise SaaS modernization across 12+ MFEs and multiple teams. 
    * **NC SEAA:** architecture leadership across four parallel application tracks using shared platform services and governance. 
  * **Tone**

    * Energy about the **problem space**, not just the technology.
    * Avoid presenting yourself primarily as an Angular architect.
    * Position yourself as a **platform/application architect with deep implementation experience**.
  * **Likely question: “Why Stellarus?”**

    * Healthcare platform modernization.
    * Interesting multi-tenant scaling problem.
    * Combination of platform architecture, integration, AI, and healthcare.
    * Opportunity to turn platform strategy into systems engineering teams can actually deliver.
  * **Question for Jacob**

    * “As Stellarus moves from a platform originating with one health plan to serving multiple plans, where are you seeing the biggest architectural pressure today—tenant isolation, extensibility, integration, deployment, or organizational scaling?”

* **CRAFT — Bijay Sarraf, Director Engineering**

  * **Goal:** Establish that you are a **hands-on architect**, not someone who only produces diagrams.
  * The role is signaling Azure, microservices, event-driven workflows, REST/OpenAPI, Salesforce Health Cloud, and HL7 FHIR. 
  * **Architecture approach**

    * Start with domain/problem boundaries.
    * Identify capabilities and bounded contexts.
    * Define contracts/APIs/events.
    * Separate business logic from infrastructure.
    * Identify cross-cutting concerns.
    * Design for testing and observability.
    * Automate build/deployment.
    * Iterate rather than attempt a massive upfront redesign.
  * **Hands-on credibility**

    * C# / .NET / ASP.NET Web APIs.
    * Node/NestJS BFF/API layers.
    * REST APIs.
    * Angular/TypeScript.
    * SQL/Entity Framework.
    * Azure/AWS.
    * OAuth2 / identity / RBAC.
    * CI/CD and automated deployment.
    * Unit/integration/specification testing.
  * **Best current technical example — NC SEAA**

    * Azure/.NET integration architecture.
    * Domain-driven design.
    * Bounded contexts and business-rule invariants.
    * Cross-cutting capabilities:

      * rules.
      * document management.
      * messaging.
      * audit/observability.
      * reporting.
    * Four teams able to work in parallel against common architectural patterns. 
  * **Healthcare technical example — Relatient**

    * New Patient Messaging platform.
    * Angular + TypeScript + NodeJS/NestJS.
    * 30+ feature verticals.
    * CLEAN architectural layers and bounded responsibilities.
    * Business logic structured for complete testability. 
  * **Medical systems example — nSpire**

    * Medical device/test-quality systems.
    * ASP.NET Web API / .NET service architecture.
    * Business-rule processing.
    * 1,000+ unit/integration tests.
    * Secure APIs using OAuth2, certificates, and identity claims.  
  * **If given a healthcare architecture scenario**

    * Clarify:

      * actors.
      * workflow.
      * source of truth.
      * PHI/PII involved.
      * latency requirements.
      * transaction boundaries.
      * external systems.
      * tenant boundaries.
      * availability/SLA requirements.
    * Then design:

      * API/service boundaries.
      * synchronous vs asynchronous interactions.
      * data ownership.
      * authorization.
      * failure/retry/idempotency.
      * observability.
      * deployment strategy.
  * **Microservices answer**

    * Don't default to microservices.
    * Use service boundaries where independent ownership, scaling, deployment, failure isolation, or domain separation justify them.
    * Otherwise a well-structured modular application may be better.
  * **Event-driven answer**

    * Use events where eventual consistency and decoupling are appropriate.
    * Explicitly address:

      * idempotency.
      * retries.
      * ordering.
      * dead-letter handling.
      * correlation IDs.
      * observability.
  * **Build vs buy**

    * Strategic differentiation.
    * Regulatory/security exposure.
    * Integration complexity.
    * Total cost of ownership.
    * Vendor lock-in.
    * Operational ownership.
    * Ability to replace vendor later.
    * Stellarus specifically expects architecture involvement in vendor/platform decisions. 
  * **Question for Bijay**

    * “Where does the architecture organization draw the line between establishing platform standards and giving individual engineering teams autonomy over implementation?”

* **DOMAIN — Ian Lopez, Sr. Director, Enterprise Architecture Management**

  * **Goal:** Show that you understand healthcare systems as a **business and information domain**, not merely another technology stack.
  * **Your healthcare history**

    * Relatient — medical scheduling/messaging for healthcare practices. 
    * nSpire Health — respiratory care, medical devices, medical information APIs, device/test quality, and healthcare data collection. 
    * Secure medical-information APIs supporting web, mobile, and Windows clients. 
  * **Healthcare architecture principles**

    * Patient/member data is highly sensitive.
    * Identity and authorization are foundational architecture concerns.
    * Auditability matters.
    * Interoperability matters.
    * Data lineage and provenance matter.
    * Clinical/business workflows often cross multiple systems.
    * Reliability matters because failures can affect actual patient/member experiences.
  * **Stellarus domain model — understand these**

    * **Experience Cube:** unified datasets across clinical, claims, billing, demographic, and provider information.
    * **Digital Health Record:** longitudinal member record.
    * **AtlasIQ / Compass:** platform for composable AI capabilities.
    * **CSR Chat:** AI-assisted customer-service capability.
    * **Prior authorization:** Salesforce + HL7 FHIR integration model. 
  * **Useful domain framing**

    * Stellarus isn't simply building applications.
    * It is building a **platform serving multiple health plans**, each with its own members, data, configuration, integrations, operational processes, and regulatory responsibilities.
    * Architecture therefore has to balance:

      * common platform capability.
      * tenant-specific configuration.
      * isolation.
      * interoperability.
      * extensibility.
      * safe evolution.
  * **FHIR discussion**

    * Treat FHIR as an interoperability contract, not merely JSON schemas.
    * Keep external healthcare contracts from contaminating internal domain models.
    * Translation/anti-corruption layers can isolate external schemas from core business logic.
    * Version and test integration contracts.
    * Maintain provenance and traceability when transforming healthcare information.
  * **AI in healthcare**

    * AI should augment workflows rather than silently become an uncontrolled source of truth.
    * Human decision authority is particularly important for high-impact clinical decisions.
    * Architecture needs:

      * provenance.
      * confidence/evidence where appropriate.
      * observability.
      * audit trails.
      * access controls.
      * model/version traceability.
      * deterministic fallback paths.
    * Stellarus's Anterior partnership explicitly retains final clinical determinations with clinicians. 
  * **Modernization strategy**

    * Don't modernize technology simply to modernize technology.
    * Start with business capabilities and friction.
    * Preserve working capabilities.
    * Identify high-value boundaries.
    * Introduce reusable platform capabilities.
    * Migrate incrementally.
    * Measure whether the new architecture improves delivery, reliability, cost, or customer outcomes.
  * **Deployment discussion**

    * Automated pipelines.
    * Environment consistency.
    * Infrastructure/configuration separation.
    * Backward-compatible API changes.
    * Feature flags when useful.
    * Incremental releases.
    * Observability before and after deployment.
    * Rollback/roll-forward strategy.
    * Zero-downtime where business continuity requires it—you have direct experience designing that at Patterson. 
  * **Best domain story**

    * **Relatient Patient Messaging**

      * Medical practice/customer environment.
      * Shared SaaS platform.
      * Multiple tenants.
      * Security and permissions.
      * Complex workflows.
      * API/BFF architecture.
      * Cross-team platform standards.
    * Then connect it directly to Stellarus:

      * “Different healthcare problem, but many of the architectural forces are the same: regulated information, customer isolation, interoperability, shared platform capabilities, reliability, and continuous evolution.”
  * **Question for Ian**

    * “As Stellarus brings additional health plans onto AtlasIQ, which capabilities do you expect to remain truly common across the platform, and which areas are proving inherently plan-specific?”
  * **Three stories to have loaded for all interviews**

    * **Relatient:** healthcare + multi-tenancy + security + platform architecture.
    * **NC SEAA:** current Azure/.NET + DDD + cross-team architecture + delivery.
    * **nSpire:** deeper medical systems + secure APIs + .NET + device/clinical information.
  * **Answer formula for almost everything**

    * **Problem:** What business/domain problem existed?
    * **Constraints:** Scale, security, legacy, teams, regulation.
    * **Decision:** What architectural choice did you make?
    * **Why:** Why that approach instead of alternatives?
    * **Execution:** How did engineering actually implement it?
    * **Result:** What measurably became better?
    * Keep most answers to **2–3 minutes** unless they ask for the deeper technical dive.
