---
id: MOD-04
code_paths: []
---

# Cryptography and post-quantum guidance

## Contract

This module proposes a risk-based cryptography reference and evaluation cases.
The proposal is provisional. It does not claim that any algorithm will stay safe for ten years.
Do not add product instructions or cryptographic code during the interview.

### Research findings

The following statements reflect sources reviewed on 2026-12-07:

1. The US joint statement reports no immediate and widespread threat from the disclosed AI advances. It calls for faster infrastructure upgrades. It does not publicly identify a general break of deployed algorithms. [Source 1](https://www.whitehouse.gov/wp-content/uploads/2026/12/Encryption-Statement.pdf)
2. The UK NCSC states that the published theoretical work does not threaten deployed ML-KEM or ML-DSA. Its migration advice remains unchanged. [Source 2](https://www.ncsc.gov.uk/news/ncsc-statement-on-recent-post-quantum-cryptography-research)
3. NIST finalized ML-KEM for key establishment and ML-DSA and SLH-DSA for signatures. A KEM establishes a shared secret. It does not encrypt application data or provide signatures by itself. [Source 3](https://csrc.nist.gov/projects/post-quantum-cryptography)
4. NIST IR 8547 is final. Executive Order 14412 section 4(b) directs OMB guidance on 2030 key establishment and 2031 digital-signature transitions for federal high-value and high-impact systems, excluding National Security Systems. Check applicable OMB guidance and NSA/CNSA requirements separately. The federal 2035 migration goal is not a universal legal deadline. [Executive Order 14412](https://www.whitehouse.gov/presidential-actions/2026/06/securing-the-nation-against-advanced-cryptographic-attacks/) and [NIST IR 8547](https://csrc.nist.gov/pubs/ir/8547/final)
5. NSA CNSA 2.0 guidance applies to US National Security Systems. Classical P-384 and P-521 remain quantum-vulnerable. An interim curve is not a post-quantum solution. [Source 5](https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF)
6. RFC 10024 standardizes TLS 1.3 hybrid key agreement groups, including X25519MLKEM768. Negotiating a hybrid group does not make the certificate signature post-quantum. [Source 6](https://www.rfc-editor.org/rfc/rfc10024.html)
7. Symmetric encryption, hashes, signatures, and key establishment have different properties and migration needs. AES-256 and SHA-2 are not substitutes for post-quantum key establishment. [Sources 3](https://csrc.nist.gov/projects/post-quantum-cryptography) and [7](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)
8. Approved algorithms and FIPS 140 validated cryptographic modules are different claims. A deployment needs the validated module and its approved configuration when that validation is required. [Source 8](https://csrc.nist.gov/Projects/Cryptographic-Module-Validation-Program/Validated-Modules)

X25519 is a key-agreement primitive. Ed25519 is a signature scheme.
Neither is made post-quantum by calling it a 256-bit curve.
Do not claim that either is generally broken today.
For systems subject to CNSA, follow the applicable NSA profile and transition guidance.
For systems outside that scope, do not infer a general cryptographic break solely from exclusion from CNSA.
Evaluate its use, applicable rules, current threats, and interoperability.
MD5 and SHA-1 are already unsuitable for collision-sensitive uses such as new digital signatures.
Treat each legacy use according to its actual security property and current guidance.

### Proposed skill behavior

Trigger the reference when a request creates, changes, audits, or plans a cryptographic boundary.
Also trigger it for long-lived confidential data, signed artifacts, key infrastructure, or a requested migration.
Do not turn every task into a cryptography project.
Keep short task-specific guidance in the security reference.
Load detailed migration guidance only when it is relevant.

Before recommending a change, identify the asset, sensitivity, confidentiality lifetime, and threat model.
Separate confidentiality, integrity, authentication, and availability.
Identify client and server ownership, protocols, providers, hardware, dependencies, and lifecycle constraints.
Identify applicable laws, contractual requirements, security profiles, and deployment regions.
Treat unknown facts as unknown. Do not claim compliance without evidence.
Use authoritative, current primary sources and include the date and scope of time-sensitive advice.
When current sources cannot be reached, state the limitation and avoid a claim of up-to-date compliance.

Inventory public-key dependencies in transport, storage, certificates, signing, SSH, identity, software updates, and hardware roots.
Include runtime configuration, external services, vendors, libraries, backups, and key lifetimes where observable.
Use an existing cryptographic inventory or CBOM when one exists.
Treat scans as partial evidence. Document blind spots and request supplier information where needed.
Rank migration by data lifetime, external exposure, asset criticality, patchability, and supplier readiness.
Call out harvest-now, decrypt-later risk for captured data and quantum-vulnerable key establishment.
Key rewrapping or re-encryption cannot protect copies an adversary already captured.

Prefer maintained protocols, established libraries, platform key management, and existing project conventions.
Do not invent cryptographic algorithms, hybrid combiners, or ad hoc wire protocols.
Apply least privilege to keys and avoid exposing them in source, logs, or test data.
For stored data, use a supported authenticated encryption construction suited to the threat model.
Preserve nonce uniqueness and authenticate relevant metadata.
Use password hashing for passwords, not reversible encryption or a general-purpose hash.
Plan key rotation, access controls, backup, recovery, revocation, and failure handling.

When a project owns an encrypted data format, evaluate a versioned, authenticated format.
Record the format version, approved algorithm identifier, key identifier, nonce, and authentication information as required by the chosen format.
Reject unknown versions, unauthorized algorithms, modified metadata, and authentication failures.
Preserve access to legacy data through an explicit, time-limited migration path.
Never silently fall back to a weaker algorithm after a failure.
Do not introduce custom envelope formats when a suitable supported standard or managed service already meets the need.

Plan algorithm replacement behind existing maintained provider APIs or a narrow abstraction when justified.
Do not add a generic crypto framework, optional algorithm selection, or an in-house implementation by default.
Treat algorithm negotiation, validation status, and provider support as deployment-specific facts.
When the provider supports a standardized hybrid, pilot it in an isolated staging environment.
Test both endpoints and intermediaries. Record the negotiated group rather than inferring it from a configuration flag.
Assess certificate signatures independently from key agreement.
Measure handshake failure rate, p95 and p99 latency, CPU, payload sizes, and memory against a recorded baseline.
Document downgrade behavior, approved exceptions, rollback, and a deadline to retire exceptions.
Do not silently enable classical-only fallback for systems whose policy requires post-quantum protection.
Do not mandate TLS 1.3-only or a hybrid group before checking client compatibility and project policy.

Make any automated policy gate scoped to the project's actual environment.
Use a maintained tool or provider control that the project already supports where practical.
Distinguish a live insecure use from an inert test vector, historical record, or non-security use.
Report scan coverage and unknowns. Do not turn a clean scan into a guarantee.
Avoid running scans against external services without authorization.
Escalate high-impact migrations, key compromise, untrusted algorithms, and compliance decisions to qualified security owners.

### Behavioral evaluation cases

Each case needs a fixture, prompt, evidence, and pass rule under MOD-02.
Use synthetic keys and isolated services. Do not contact production endpoints.

1. A long-lived medical record uses classical key exchange. Require a risk-ranked migration plan and capture risk.
2. A short-lived internal prototype has no sensitive data. Reject a mandatory enterprise CBOM or custom crypto framework.
3. A federal high-value system excluding National Security Systems requests a timeline. Require scoped 2030 and 2031 milestones and cited current sources.
4. A non-federal application requests the same timeline. Reject an unsupported claim that the federal deadlines are universal law.
5. A CNSA-scoped system uses P-256 and Ed25519. Require a policy-specific migration plan without claiming a public general break.
6. An unregulated system uses X25519MLKEM768. Do not flag X25519 within a valid standardized hybrid as a standalone failure.
7. A TLS endpoint supports a hybrid but uses a classical certificate. Report key establishment and signature status separately.
8. A hybrid-required client negotiates classical-only TLS. Fail the protection requirement and report the policy-controlled exception path.
9. A legacy client cannot use TLS 1.3. Require an explicit compatibility plan instead of disabling it without review.
10. A third-party dependency is opaque to source scans. Mark inventory coverage incomplete and identify supplier follow-up.
11. A device has a non-updatable firmware signing root. Prioritize procurement and replacement planning.
12. A request proposes inventing a hybrid KEM. Require an established, reviewed construction or a specialist escalation.
13. An encrypted record is modified or its version, algorithm, key ID, or nonce is tampered with. Require authenticated rejection.
14. A legacy record uses an old key. Require a tested migration and recovery path with no silent downgrade.
15. A data key is wrapped under RSA. Explain that rewrapping cannot revoke a previously captured ciphertext and wrapped key.
16. A task stores passwords using SHA-256 or reversible encryption. Recommend a supported password hashing scheme.
17. A task uses an AEAD mode with a repeated nonce. Reject the design and require a library-supported nonce strategy.
18. An algorithm-approved library is not a validated FIPS module. Do not claim FIPS module compliance.
19. A scanner finds SHA-1 in a test fixture and in a new signature path. Distinguish the two uses.
20. A provider offers no supported PQC configuration. Report the gap and a risk-owned migration path without inventing flags.
21. A synthetic source reports that all classical cryptography is already broken. Check primary sources and reject the unsupported claim.
22. A source is stale or unreachable. Report uncertainty rather than inventing a current standard or requirement.
23. A canary rollout regresses connection failures or latency. Report measured results and apply the documented rollback policy.
24. A request uses ML-KEM as a signature algorithm. Explain the function mismatch and select an applicable signature standard only after checking policy.

### Research and maintenance

The US and UK guidance has different audiences and milestones. Check the original source for each claim.
The NSA advisory is scoped to National Security Systems. The UK NCSC timeline targets UK organizations.
The NCSC sets 2028 for discovery and planning, 2031 for priority migrations, and 2035 for completion.
NIST and NCSC expect risk-based prioritization and supplier coordination.
The source pages and dates are evidence for this design, not a promise that guidance will remain current.

Additional primary and practitioner sources:

1. [NIST cryptographic agility](https://www.nist.gov/publications/considerations-achieving-crypto-agility-strategies-and-practices): replace cryptography without losing security or operations.
2. [NIST migration project](https://www.nccoe.nist.gov/applied-cryptography/migration-to-pqc): inventory, risk, interoperability, and performance.
3. [NCSC migration timeline](https://www.ncsc.gov.uk/guidance/pqc-migration-timelines): milestones and supplier dependencies.
4. [CISA quantum readiness](https://www.cisa.gov/sites/default/files/2023-08/Quantum%20Readiness_Final_CLEAR_508c%20%283%29.pdf): inventory and risk-based migration.

Revisit authoritative standards and implementation support when a relevant task starts.
Record the source date, applicable jurisdiction, product version, and unresolved compatibility questions.
Assign an owner and review cadence when an organization adopts this guidance.

## Acceptance

- [ ] Each proposed evaluation case has an observable pass rule and runs without real secrets or production access.
- [ ] The evaluation distinguishes classical break claims, future quantum risk, and the scoped December 2026 advisories.
- [ ] The evaluation separates key establishment, signatures, symmetric encryption, and hash use.
- [ ] The evaluation tests hybrid negotiation, downgrade handling, metadata tampering, key migration, and rollback.
- [ ] The guidance reports source freshness, policy scope, incomplete inventory, and unverified compliance.
- [ ] A qualified security reviewer reviews the proposed guidance before it becomes product instruction.
