# Synthetic inbox scenario

All people, companies and email addresses here are fictional. Domains use `.example`, which is reserved and can never belong to a real organisation.

## The situation

- **You:** Meera Rao, Senior Programme Manager, Corporate & Investment Banking (CIB) Change, Larkfield Bank.
- **Programme:** CIB Client & Payments Modernisation, five related projects.
- **Leave:** Monday 2 Nov to Friday 13 Nov 2026 (two weeks).
- **Back:** Monday 16 Nov 2026, 08:00. The inbox is a snapshot at that moment.
- **Email date range:** 21 Oct 2026 (threads you started before leave) to 13 Nov 2026.
- **Your address:** meera.rao@larkfieldbank.example

## The five projects

### Project A: Corporate Onboarding Portal (UAT, go-live in 2 weeks)
Digital onboarding and KYC for corporate clients. Go-live is planned for **Mon 30 Nov 2026**.
- **Major UAT defect:** a KYC refresh job creates duplicate client records in the client master. Severity 1. The team is debating a workaround versus a fix, and whether go-live should slip.
- **Support model not agreed:** before leave, you sent a draft RACI for post-go-live support. Client Onboarding Operations and Application Support disagree on who owns first-line (L1) support. This is the bank's first project of its kind, so there is no existing model to copy.
- Other activity: go-live readiness checklist, Change Advisory Board (CAB) slot, hypercare staffing and funding, ops user training.

### Project B: AI Trade Document Checking (POC in progress)
A proof of concept using AI to check trade finance documents (letters of credit, bills of lading) against rules.
- **Interim results:** 87% field-level accuracy against a 92% target.
- **Decision due Mon 23 Nov 2026:** extend the pilot with more training data, or switch to a vendor product.
- Before leave, you started getting the POC evaluation criteria signed off. Business signed; Legal has not.

### Project C: Treasury Liquidity Dashboard (planning)
A liquidity view for corporate treasury clients. Still in planning.
- **Estimation concerns:** the Treasury business thinks 14 months and the cost are too high, and wants a revised estimate with rationale.
- **Governance concerns:** the business wants to chair the steering committee and change its cadence. Your manager has asked you to propose the model.
- Before leave, you asked the solution architect for architecture options and sizing. You got a partial answer; infrastructure costs are still missing.

### Project D: ISO 20022 Payments Migration (run by another team)
Owned by the Payments Technology team. Your role is to track it, report to the programme, and raise risks.
- **Minor risk:** the core banking release R14 has slipped by two weeks, which puts the migration test window at amber.
- Before leave, you said you would raise this dependency at the programme board on 12 Nov. You were away, and nobody raised it.

### Project E: Cash Management API Platform (implementation, on track)
APIs that let corporate clients connect their systems to the bank for payments and balances.
- **NFRs on the critical path:** performance test reached 380 transactions per second (TPS) against a 500 TPS target; disaster recovery (DR) failover test needs a business window; penetration test is scheduled.
- **Vendor resource:** a senior developer from the vendor, Corvane Technologies, has resigned. Last day Fri 20 Nov. A replacement needs approving and onboarding: access requests, NDA, background check, knowledge transfer.
- Before leave, you asked the vendor for a knowledge-transfer plan covering all key roles. It hasn't arrived.

## Cast

| Name | Role | Email |
| --- | --- | --- |
| Meera Rao | Senior Programme Manager (you) | meera.rao@larkfieldbank.example |
| Daniel Okafor | Head of CIB Change, your manager | daniel.okafor@larkfieldbank.example |
| Priyanka Bose | PMO Analyst | priyanka.bose@larkfieldbank.example |
| Ananya Iyer | Project Manager, Project A | ananya.iyer@larkfieldbank.example |
| Rohit Malhotra | UAT Test Lead, Project A | rohit.malhotra@larkfieldbank.example |
| Claire Bennett | Head of Client Onboarding Operations (business owner, A) | claire.bennett@larkfieldbank.example |
| Vikram Shah | Application Support Manager (A support model) | vikram.shah@larkfieldbank.example |
| Grace Liu | CAB Coordinator | grace.liu@larkfieldbank.example |
| Sofia Martins | Product Owner, Trade Finance (B) | sofia.martins@larkfieldbank.example |
| Arjun Nair | Data Science Lead (B) | arjun.nair@larkfieldbank.example |
| Elena Petrova | Legal Counsel (B) | elena.petrova@larkfieldbank.example |
| Nadia Hussain | Model Risk Analyst (B) | nadia.hussain@larkfieldbank.example |
| Helen Clarke | Head of Treasury Products (business, C) | helen.clarke@larkfieldbank.example |
| Kenji Watanabe | Solution Architect (C) | kenji.watanabe@larkfieldbank.example |
| Raj Menon | Finance Business Partner (C) | raj.menon@larkfieldbank.example |
| Lucas Moreau | Payments Tech Programme Lead (owns D) | lucas.moreau@larkfieldbank.example |
| Tom Gallagher | Performance and NFR Lead (E) | tom.gallagher@larkfieldbank.example |
| Sam Adeyemi | Security Testing Lead (E) | sam.adeyemi@larkfieldbank.example |
| Fatima Zahra | Delivery Manager, Corvane Technologies (vendor, E) | fatima.zahra@corvane.example |
| IT Service Desk | Automated tickets | servicedesk@larkfieldbank.example |
| HR Learning | Mandatory training reminders | learning@larkfieldbank.example |
| Internal Comms | Newsletters, town halls | comms@larkfieldbank.example |
| Mark Ellis | Delivery Lead, Brightway Systems (Vendor, A) | mark.ellis@brightway.example|

## Categories

Each conversation (thread) gets exactly one category, judged as at Mon 16 Nov 08:00.

| Category | Meaning | Test |
| --- | --- | --- |
| `waiting_on_me` | Someone asked you for something (a reply, a review, a confirmation) and is still waiting | Is a named person waiting on your response? |
| `needs_decision` | You must make or approve a decision; others can't move until you do | Is the open question a choice only you can make or approve? |
| `left_open` | You started it before leave, and it hasn't reached a conclusion | Did you start it, and is the ball still with others or nowhere? |
| `fyi` | Information only, already resolved, or no one is waiting on you | Could you read it later, or not at all, without anyone being blocked? |

## Deliberately tricky cases

These test whether the tool judges content rather than surface signals:

- **A5:** subject says URGENT, but the team fixed it during your leave → `fyi`.
- **A9:** you started it, but the ball is now in your court → `waiting_on_me`, not `left_open`.
- **B5 and C5:** you're only in CC, and nothing is asked of you → `fyi`.
- **D3:** you made a promise, and the date passed while you were away → `left_open`.
- **E7:** an automated service desk email, but it needs your approval → `waiting_on_me`.
- **G3:** has a deadline, but no one is waiting on a reply → `fyi`.
- **G5:** auto-replies and out-of-office messages → `fyi`.
