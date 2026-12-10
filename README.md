
# Security Modernization and Incident Readiness Blueprint for Luntiang Basket Philippines, Inc.

> **Course:** Information Assurance and Security 2 (`NTC_PC13`) — Case 4  
> **Institution:** National Teachers College (BSIT 3.3)  
> **Adviser:** Prof. Jay Vee L. Capiral  
> **Date:** December 2026  

---

## Overview

This repository houses the technical artifacts, network configurations, security policies, sandbox validation logs, and B2C storefront reference prototype developed for the **Security Modernization and Incident Readiness Blueprint for Luntiang Basket Philippines, Inc.**

Luntiang Basket Philippines, Inc. is a community-supported agriculture and sustainable grocery distributor operating across a **Manila Corporate Headquarters** (Quiapo, Manila) and a **Regional Fulfillment Warehouse** (Calamba, Laguna) with **85 full-time personnel** across five functional units. This blueprint transforms an unsegmented, unmonitored flat network (`192.168.1.0/24`) into a resilient, micro-segmented enterprise architecture aligned with **ISO/IEC 27001:2022**, **NIST SP 800-53 Rev. 5**, **CIS Controls v8**, **RA 10173 (Data Privacy Act of 2012)**, **NPC Circular 16-03**, and **RA 10175 (Cybercrime Prevention Act of 2012)**.

---

## Enterprise Architecture & Technical Stack

### 1. Six-VLAN Micro-Segmented Network (OPNsense 24.x NGFW)
Inter-VLAN traffic is governed by stateful packet inspection and default-deny Access Control Lists (ACLs):

| VLAN ID | Segment Name | Subnet | Gateway | Primary Scope & Assets |
| :--- | :--- | :--- | :--- | :--- |
| **VLAN 10** | Management | `10.10.10.0/24` | `10.10.10.1` | Hypervisors, OPNsense Web GUI, Core Switches, OpenVAS |
| **VLAN 20** | Admin & Finance | `10.10.20.0/24` | `10.10.20.1` | Executive, Accounting, HR, and Procurement Workstations |
| **VLAN 30** | Warehouse & Logistics | `10.10.30.0/24` | `10.10.30.1` | Packing Terminals, Barcode Scanners, Cold-Storage IoT Sensors |
| **VLAN 40** | Customer Care | `10.10.40.0/24` | `10.10.40.1` | Customer Support Agents & E-Commerce Operations |
| **VLAN 50** | Servers & DMZ | `10.10.50.0/24` | `10.10.50.1` | Samba AD DC, PostgreSQL 16, Wazuh SIEM, TrueNAS ZFS Storage |
| **VLAN 99** | Guest & Visitor | `10.10.99.0/24` | `10.10.99.1` | Isolated Visitor Wi-Fi (Zero internal subnet access) |

### 2. Core Open-Source Security Stack
* **Perimeter & Routing:** OPNsense 24.x Next-Generation Firewall
* **Identity & Access Management:** Samba Active Directory Domain Controller (Least-Privilege RBAC + Google Authenticator TOTP MFA)
* **SIEM & Telemetry:** Wazuh 4.x Manager, Indexer, and HIDS Agents (with Discord/Slack SecOps Webhook alerts)
* **Vulnerability Management:** OpenVAS (Greenbone Community Edition) prioritized via CVSS v3.1 & EPSS
* **Database & Data Protection:** PostgreSQL 16 + Automated 3-2-1 Backup Pipeline (Local RAID-Z2 ZFS NAS + Off-Site Immutable WORM S3)
* **Storefront Reference Prototype:** HTML5, Tailwind CSS, and Vanilla JavaScript (Client-side Web Crypto SHA-256 hashing, reactive basket drawer, and checkout workflow)

---

## Sandbox Validation Benchmarks (`TC-01` – `TC-04`)

All offensive simulations, telemetry tests, and disaster recovery drills were executed inside an isolated, host-only **Proxmox VE** virtual sandbox using synthetic datasets:

| Test ID | Validation Scenario | Target Benchmark | Observed Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Inter-VLAN Lateral Containment (`Nmap -sS` sweep from VLAN 30 to VLAN 20/50) | 100% unauthorized packet drop | 100% lateral packets dropped (0.8 ms latency) | ✅ PASSED |
| **TC-02** | Samba AD RBAC & Mandatory TOTP MFA Enforcement | Immediate denial of unauthorized share/login | `NT_STATUS_ACCESS_DENIED` & TOTP challenge enforced | ✅ PASSED |
| **TC-03** | Wazuh SIEM Brute-Force Detection (`Hydra` 50 SSH attempts) | Real-time rule match & webhook alert | Detected in **1.8s** (Rule 5712); Webhook alert in **11.4s** | ✅ PASSED |
| **TC-04** | Cold Bare-Metal PostgreSQL 16 Disaster Recovery Restoration | RTO `< 4 Hours` \| RPO `< 1 Hour` | Full recovery in **14m 32s** with **0 data loss** | ✅ PASSED |

---

## Running the Storefront Reference Prototype
```markdown
1. Clone the repository:
```bash
git clone [https://github.com/](https://github.com/)<your-org>/luntiang-basket-security-blueprint.git
cd luntiang-basket-security-blueprint/prototype/storefront

```


2. Open `index.html` directly in any modern web browser (or serve via a local static server such as `npx serve .` or VS Code Live Server).
3. Browse the **Fresh Produce**, **Pantry Staples**, and **Eco-Home** catalog, test the slide-over basket drawer, and inspect client-side Web Crypto SHA-256 password hashing in the account modal.

---

## Research Team & Role Matrix (BSIT 3.3)

| Member | Assigned Role | Core Deliverables |
| --- | --- | --- |
| **Ismael Haven Caday** | Project Manager / Governance Lead | Project governance, RA 10173/10175 compliance mapping, 12-week WBS, Year-1 budget (PHP 923,163) |
| **Jean Claude Balugay** | Physical Security & Risk Analyst | Baseline scored risk register (`R-01`–`R-10`), HQ MDF & Laguna IDF physical security designs |
| **Reokim Amparado** | Personnel Security Officer | Least-privilege RBAC matrix, MFA policies, SETA curriculum, onboarding/offboarding SOPs |
| **Caryl Yasmin Ebuenga** | Security Implementation Engineer | OPNsense NGFW setup, 6-VLAN segmentation, B2C storefront reference prototype |
| **Lee Endrey Alpas** | SOC & Recovery Lead | Wazuh SIEM correlation pipeline, OpenVAS scanning, 3-2-1 immutable backups & DRP drills |
| **Edzer Queeny Avelino Manalo** | Documentation & QA Lead | Manuscript QA, APA 7th verification, exhibit indexing, panel audit logs |

---

## Ethical & Legal Disclaimer

All penetration tests, vulnerability scans, brute-force simulations, and recovery benchmarks documented in this project were conducted strictly within an **isolated, host-only offline virtual sandbox environment** using synthetically generated test records. No offensive tools were ever executed against live commercial infrastructure, in full compliance with **RA 10173**, **RA 10175**, the **ACM/IEEE Code of Ethics**, and the **National Teachers College TANGLAW** institutional values.

```

```
