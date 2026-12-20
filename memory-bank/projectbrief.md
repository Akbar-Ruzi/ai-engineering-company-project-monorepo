# Project Brief: HealthCore

> **Memory bank: business context.** Read this at the start of every session (see `AGENTS.md`).
> **Source of truth:** [`BRIEFING.md`](../BRIEFING.md). Every fact and number here comes from it, except §7, which comes from the supplier briefing [`docs/suppliers/supplier-directory-briefing.md`](../docs/suppliers/supplier-directory-briefing.md). If they disagree, the briefing wins: fix this file, never the briefing.
> Technical context (stack, folders, decisions) lives in [`techContext.md`](./techContext.md). Current status lives in [`progress.md`](./progress.md).

---

## 1. The company

| Fact | Value |
|---|---|
| Name | HealthCore |
| Sector | Outpatient healthcare services |
| Founded | 2011, Austin, Texas |
| Clinics | **12**: 9 in the US (Texas, Florida, Georgia) + 3 in the UK (London, Manchester) |
| Services | Primary care, specialist consultations, chronic disease management, preventive health programmes |
| Employees | ~**200** (~120 of them clinical staff) |
| Annual revenue | ~**$28 million** |
| Brand promise | Accessible, high-quality care: same-day bookings, extended hours, bilingual staff in US markets |
| CEO | Dr. Sandra Okonkwo, a physician. Evidence-driven, and sceptical of technology that doesn't solve a real problem |

**Our team:** we are **HealthCore Digital**, the internal unit created by the CEO to build the systems, workflows, and intelligent tools that let HealthCore operate as a modern healthcare provider: *safe, efficient, and genuinely centred on the patient.*

---

## 2. The core problem

The clinical work is strong, but the infrastructure under it has not kept pace with growth:

- **No shared systems.** Each clinic has its own processes and patient records. The US and UK use **two different EHR platforms** that cannot talk to each other.
- **No unified data.** There is no shared data layer, no telemetry, and no centralised logging. Leadership gets weekly reports that are formatted differently, sometimes contradictory, and several days old.
- **Manual operations.** Bookings are taken by phone (US) or at a front desk (UK). Billing in the UK uses a spreadsheet. Compliance training and CME hours are tracked on spreadsheets.
- **Regulated data.** Patient data is protected by law, so errors can harm real patients, not just cost money.

> The CEO cannot answer *"what is our no-show rate across the network this week?"* without making phone calls.

---

## 3. Departments: problems, KPIs, and needs

### 🏥 Clinical Operations — Dr. Marcus Reid (Director, ~120 clinical staff)
- **Problem:** two EHRs that don't communicate; patient history doesn't follow the patient across locations or the US–UK boundary.
- **Metric:** clinical staff spend **35 min/day** on documentation that AI could assist with.
- **What they need:** a unified patient record API that surfaces data from both EHR systems; AI-assisted clinical documentation to reduce administrative time; cross-location patient history visibility; and a clinical operations dashboard showing appointment volume, patient flow, and documentation time by location.

### 🗓️ Patient Experience and Access — Priya Nair (Manager, London)
- **Problem:** no shared online booking system and no proactive outreach to prevent missed appointments.
- **KPI:** a **22% no-show rate**, costing ~**$1.8 million per year** in lost appointment slots.
- **What they need:** a unified online booking platform for both markets; an intelligent appointment reminder system with SMS/email/app notifications; a no-show prediction model that flags high-risk appointments for proactive contact; and a patient experience dashboard tracking booking rates, no-shows, and patient satisfaction by location.

### 💰 Revenue Cycle and Billing — Tom Callahan (Manager)
- **Problem:** US claims are submitted manually with inconsistent coding across locations. UK billing (private pay + a small NHS contract) is managed separately. There is no unified view of either.
- **KPI:** a US claims **denial rate of 14%**, against an industry average of **5–8%**. The collection rate is unknown without phone calls.
- **What they need:** an AI-assisted claims review system that flags high-risk submissions before they go out; automated coding suggestions based on clinical notes; a unified billing dashboard showing US and UK revenue streams in real time; denial pattern analysis to identify systematic issues; and automated follow-up workflows for denied or unpaid claims.

### 🔒 Compliance and Data Governance — Claire Whitfield (Manager)
- **Problem:** two legal frameworks (**HIPAA** in the US, **UK GDPR** in the UK). Access logs are kept separately in each EHR, audit trails are incomplete, and patient data requests are compiled by hand.
- **Note:** Claire's team is small, but her authority is significant. Any system HealthCore builds or adopts must be evaluated through this lens.
- **What they need:** a centralised compliance monitoring dashboard showing data access patterns across both jurisdictions; automated audit trail consolidation; a patient data request automation tool that compiles records from all systems; and a compliance risk scoring system that flags potential violations before they become breaches.

### 👥 People and Workforce — Diane Foster (Manager)
- **Problem:** 200 employees across 12 locations in two countries, each with different employment law. Onboarding is manual, and CME hours are recorded on a spreadsheet.
- **KPI:** clinical roles take **47 days** to fill, nearly **20 days** longer than industry benchmarks.
- **What they need:** an internal HR portal for holiday requests, absence management, and policy queries; an automated clinical onboarding flow with credential verification checklists; a CME tracking system with automatic expiry alerts; an HR KPI dashboard tracking time-to-hire, turnover, and absenteeism by location and role; and an HR chatbot that answers common employee questions.

### 💻 Technology — James Osei (CTO, 6-person team in Austin)
- **Problem:** a patchwork of legacy systems: two EHR platforms, a US billing system, a UK billing spreadsheet, phone-based US scheduling, and manual UK diaries. There is no shared data layer, telemetry, or centralised logging, so failures are reported by clinics calling in.
- **What they need:** a HealthCore central API that unifies patient, appointment, billing, and staff data across both EHR systems; real-time telemetry and monitoring from all 12 locations; a data pipeline feeding clinical, operations, and finance dashboards; automated health checks with alerts; and technical documentation indexed for semantic search.

### 📊 Executive Leadership — Dr. Sandra Okonkwo (CEO)
- **Problem:** she runs a $28M, two-country network without a unified dashboard, on reports that are days old.
- **What she needs:** a unified executive dashboard with real-time KPIs from all departments (appointment volume, no-show rate, claims denial rate, revenue by location, patient satisfaction); an automatically generated weekly report delivered **every Monday at 7am**; threshold alerts for critical metrics; and a natural-language AI assistant she can query directly.

---

## 4. Key KPIs and metrics at a glance

| KPI / metric | Current value | Owner | Source |
|---|---|---|---|
| No-show rate | 22% (~$1.8M/yr lost) | Priya Nair | BRIEFING.md |
| US claims denial rate | 14% (industry avg 5–8%) | Tom Callahan | BRIEFING.md |
| Clinical documentation time | 35 min/day per clinician | Dr. Marcus Reid | BRIEFING.md |
| Time to hire (clinical roles) | 47 days (~20 over benchmark) | Diane Foster | BRIEFING.md |
| Collection rate | Unknown (no unified view) | Tom Callahan | BRIEFING.md |
| Patient satisfaction | Not given in the briefing | Priya Nair | — |

Do not invent values for KPIs that the briefing does not give.

---

## 5. Business constraints (apply to every piece of work)

1. **Patient data is protected by law:** HIPAA in the US, UK GDPR in the UK. Every system that handles patient data must be evaluated against **both**.
2. **Two countries, two of everything:** two EHRs, two billing models (US insurance/Medicare/Medicaid vs UK private pay + NHS contract), and two employment law frameworks. Solutions must work across both markets.
3. **Errors have real consequences.** In healthcare, mistakes can affect real patients, not just efficiency.
4. **Solve real problems.** The CEO is sceptical of technology that doesn't solve one. Every feature should trace back to a problem or need in Section 3.

---

## 6. Project goals

- **HealthCore Digital (long term):** deliver the department needs listed in Section 3, step by step, across the course milestones.
- **Current milestone (AI-driven Engineering):** set up the agent infrastructure (this memory bank, `AGENTS.md`, `.agents/rules/`, `.agents/skills/`) so AI coding agents can work in the monorepo safely and consistently **before** any product features are built. Status is tracked in [`progress.md`](./progress.md).

---

## 7. Supplier Directory (milestone 09: Lightweight Storage API)

**Source:** [`docs/suppliers/supplier-directory-briefing.md`](../docs/suppliers/supplier-directory-briefing.md), copied word for word from the 4Geeks supplier briefing. The field list, the 10 valid categories, and the 15 seed suppliers are there; don't copy them here.

**Who asked, and why.** Requested by **Diane Foster** (VP of People) and **Claire Whitfield** (Chief Compliance Officer); tech lead **James Osei** (CTO). Each department keeps its own supplier list in separate spreadsheets. Claire also needs to see every technology supplier, to check it has signed the required compliance agreement (**BAA** in the USA, **DPA** in the UK). The directory is one central registry for both needs.

**Business rules:**

1. **Currency by country:** USA → `USD`, UK → `GBP`. The API rejects any other combination.
2. **Compliance agreement:** optional, but suppliers in `clinical_software`, `it_infrastructure`, `patient_communication` or `billing_and_coding_software` *should* have one recorded. This is the responsibility of whoever registers the supplier, **not** an API validation.
3. **Rate traceability:** every change to `monthly_rate` records `updated_at`. Claire uses it in audits to show that cost changes are traceable.
4. **Suspension, not deletion:** suppliers are never removed, only suspended. An audit may ask which suppliers were used in a given period.
5. **Allowed values:** `monthly_rate` > 0; `status` is `active` or `suspended`; at least 1 category, each from the briefing's list of 10.

**What Diane and Claire must be able to do** (the directory page): see all suppliers with category, monthly rate, compliance agreement and status; filter by country and by category; tell active from suspended at a glance; register a supplier from a form; update a monthly rate and see the change straight away; activate or suspend a supplier from each row.

How these rules are implemented (validation, soft delete, storage) is in [`techContext.md`](./techContext.md) §1 (D8–D11).
