# Post-quantum cryptography for AI agent approvals

`✅ VERIFIED ON THE INSTALLED BUILD` · Personal build · Selected workflows, not the whole platform

> On Jarvis, my personal AI agent platform, I replaced the classical signature that authorises an agent mission with an ML-DSA-65 digital signature from a hardware key, and required hybrid ML-KEM-768 key establishment on the connections that carry long-lived private data. This page says exactly which workflows are covered, how each was verified, and what is still classical.

| | |
| --- | --- |
| **My role** | Builder and decision-maker. I set the scope and acceptance criteria, chose the algorithms and libraries, generated and rotated the keys, performed the cutover and merged every change. |
| **Timeframe** | 5 to 8 December 2026, re-verified 10 December 2026 |
| **Standards** | NIST FIPS 204 (ML-DSA), NIST FIPS 203 (ML-KEM), RFC 10024 (hybrid key agreement for TLS 1.3) |
| **Stack** | Apple CryptoKit with a Secure Enclave key and Touch ID; Rust with rustls and aws-lc-rs; Swift; TypeScript; GitHub Actions on a self-hosted runner |

Designed web version: [bp2professional.github.io/ai-engineering-portfolio/work/post-quantum-cryptography/](https://bp2professional.github.io/ai-engineering-portfolio/work/post-quantum-cryptography/)

## 1. Summary

> **Two controls, kept separate.** A digital signature proves who authorised an AI agent to act and exactly what they approved. Key establishment keeps a connection private. I moved both to post-quantum cryptography (PQC) where Jarvis controls them, and wrote down everywhere it does not.

- **Digital signatures.** Every agent mission now runs only against an approval signed with ML-DSA-65, the Module-Lattice-Based Digital Signature Algorithm specified in NIST FIPS 204. The key lives in the Mac's Secure Enclave and needs a fingerprint for every signature.
- **Key establishment.** Connections that carry long-lived private data must agree their session keys with the TLS 1.3 hybrid group X25519MLKEM768, which combines classical X25519 with ML-KEM-768, the Module-Lattice-Based Key-Encapsulation Mechanism specified in NIST FIPS 203. If the other side cannot agree it, nothing is sent.
- **Evidence.** One real mission was approved, verified twice and executed under the new signature on the installed build. Seven attacks on the approval were each refused. The hybrid group was read from live connections, not assumed from configuration.
- **Limits.** Server identity, code signing and third-party clients are still classical. No FIPS validation, ASD ISM compliance or whole-platform protection is claimed.

## 2. Problem

Someone can copy encrypted traffic today and keep it. If a large enough quantum computer exists later, it could break the classical methods used to set up that connection and read the recording. Nobody knows the date. Traffic that has already been copied cannot be taken back, and upgrading apps, devices and suppliers takes time.

**Copied today → kept for years → read later.**

That risk falls on data that must stay private for years. On Jarvis that means my own messages, replies built from my private knowledge store, and evidence sent to a hosted model. So key establishment came first: recorded traffic is the part of this risk that already exists today.

Signatures are a different risk. A forged signature cannot unlock a recording, but it could authorise something new. On an agent platform the most valuable signature is the one that says *a human approved this mission*. That approval was a classical Ed25519 signature, so it was the second thing to move.

## 3. My role

I am the sole owner of Jarvis. On this work I was the builder and the decision-maker:

- **I set the scope.** I wrote the outcome and the acceptance criteria, including the rule that the work stays open, with no readiness claim, while any critical path I control is unprotected.
- **I made the design decisions.** Which algorithms and parameter sets, which libraries, where the signing key lives, how the cutover works, and what counts as evidence.
- **I held the keys.** I generated the signing key, installed its public half, performed the cutover, cancelled a fingerprint prompt on purpose to test the gate, and rotated the key. These steps are built so that software cannot do them for me.
- **I owned every merge.** Seventeen pull requests, each merged by me after its required checks passed.

AI coding agents wrote much of the code and ran the read-only checks, under an engineering protocol I wrote. A separate AI reviewer challenged both main designs before merge and returned "fix before merge" each time. I had every finding fixed with a test before I merged.

## 4. Architecture decision

The decision was to treat signatures, key establishment, server identity and storage as four separate questions, and to change only the ones that Jarvis controls and that the threat reaches.

```mermaid
flowchart LR
    subgraph AUTH["Authorisation: digital signatures, ML-DSA-65"]
        A{{"Approve and sign<br/>hardware key, fingerprint"}} --> B["Verify at the<br/>execution boundary"] --> C["Verify again before<br/>any credential is released"] --> D["Checkpoint the<br/>audit ledger"]
    end
    subgraph TLS["Transport: key establishment, X25519 with ML-KEM-768"]
        E["Phone to desktop"]
        F["Desktop to hosted providers"]
    end
    subgraph OLD["Unchanged, classical"]
        G["Server certificates, code signing,<br/>third-party clients"]
    end
    classDef human fill:#17365d,color:#fff,stroke:#17365d
    class A human
```

*Where the cryptography is applied. The dark step can only be taken by a human.*

| Decision | Why | Cost I accepted |
| --- | --- | --- |
| **Require the hybrid group, do not merely prefer it** | A preference downgrades silently. A requirement fails the handshake before any application data is written. | A provider that drops support breaks that route instead of weakening it. |
| **Hybrid, not ML-KEM alone** | It is what TLS 1.3 standardised and what servers support today, and the session stays safe if either half holds. | More complexity than a pure scheme, and a later move to one. |
| **One TLS policy in one module** | A test fails if any other module configures TLS, so a second, weaker policy cannot appear unnoticed. | A new cryptographic library dependency, which I approved explicitly. |
| **The signing key lives in hardware behind a fingerprint** | The guard is the key itself, not application code. Agents can ask for a signature and can never give one. | The platform's own ML-DSA implementation only, and one machine. |
| **The cutover is the presence of the new trust anchor** | From that moment every classical approval is refused before its signature is even read. The old anchor is set aside, so an older build can verify nothing. | No way back without a deliberate, visible act by me. |
| **ML-DSA-65 and ML-KEM-768** | ML-KEM-768 is the set in the hybrid group that TLS 1.3 standardises and that the provider endpoints accept. ML-DSA-65 sits at the same NIST security category, 3. Both are approved in the ASD Information Security Manual. | The manual prefers ML-DSA-87 and ML-KEM-1024. See remaining work. |
| **A client requiring a group is not evidence of it** | A route counts as verified only when the group is read from that connection on an installed build. | Some routes stay labelled "tested" until they are observed. |

## 5. Implemented workflow

### Mission approval, signed with ML-DSA-65

1. **Key generation.** I create the signing key inside the Secure Enclave. It cannot be exported, and every use needs a fresh fingerprint match from the fingers enrolled at that time.
2. **Trust anchor.** The public key is installed where only the machine's administrator can change it. A verifier refuses an anchor that anyone else could write.
3. **Statement.** Jarvis prepares one approval for one mission. It binds the mission's contract by digest, its scope, the tools it may use and its expiry. It is single use and names the key by fingerprint.
4. **Signing.** I review the statement and confirm with Touch ID. The signature is ML-DSA-65 with a context string, so a signature made for any other purpose does not verify here.
5. **Verification, twice.** The host verifies before a separate Execute action. A second, independent verifier checks again before a credential is released to the agent.
6. **Audit.** Each release is written to a hash-chained ledger, and the chain is checkpointed with ML-DSA-65 signatures.

> 🔒 **ANTI-BYPASS CONTROL: REDACTED**
> How single use, replay prevention and the binding between an approval and one exact mission are enforced is not published. What they guarantee is described here, and section 6 shows each one refusing an attack.

> 🔒 **SECRET AND CREDENTIAL HANDLING: REDACTED**
> Where keys, trust anchors and credentials live, which component may read them, and their identifiers are withheld. No key, fingerprint value or signature appears on this page.

### Transport, with hybrid ML-KEM-768 key establishment

- **Where Jarvis is the client.** Requests to hosted model, speech and data providers go through one client configuration that offers TLS 1.3 with X25519MLKEM768 and nothing else. Certificate and hostname checks are unchanged.
- **Where Jarvis is the server.** The link from my phone ends at the desktop app, which accepts only the hybrid group. This became the default after it was verified from three kinds of phone client.
- **When it cannot be agreed.** The request is not sent, and the refusal says what happened and that nothing left the machine.

### Where protection ends

| Property | State |
| --- | --- |
| Digital signatures on mission approvals and audit checkpoints | **Post-quantum:** ML-DSA-65 |
| Key establishment on the routes Jarvis controls | **Hybrid post-quantum:** X25519 with ML-KEM-768 |
| Server identity (certificates) | **Classical.** No public certificate authority issues post-quantum certificates yet. |
| Code signing, local identities, supplier tokens | **Classical.** Set by platforms and protocols I do not control. |
| Encryption at rest | **Unchanged.** Symmetric AES-256 with random keys and no public-key wrapping, so there was nothing to migrate. |
| The code a mission produces, and the app build | **Not covered.** The approval signature authorises a mission. It does not sign its output. |

## 6. Verification

Every claim carries one of three labels, and they are never merged: **merged** to the main branch, **tested in CI**, or **verified on the installed build**.

| | |
| --- | --- |
| **7 of 7** | attacks on a signed approval refused by the installed verifier |
| **1 mission** | approved, verified twice and executed under ML-DSA-65 on the installed build |
| **79 and 0** | phone handshakes that agreed the hybrid group, and that were served classically |
| **23 of 23** | requests on one provider route with the hybrid group read from the connection |

### The seven refusals

Run against the installed verifier and the real trust anchor on 6 December 2026, using the approval from the mission that had just run.

| Attack | Result |
| --- | --- |
| The statement is altered after signing | Refused: `approval_signature_invalid` |
| The mission contract digest is altered | Refused: `approval_signature_invalid` |
| The approval has expired | Refused: `approval_expired` |
| A spent approval is replayed | Refused: `approval_already_served` |
| A valid signature is presented over different bytes | Refused: `approval_signature_invalid` |
| The mission asks for a tool the approval does not cover | Refused: `approval_tools_exceed_approved` |
| A classical approval is presented after the cutover | Refused: `classical_approval_after_cutover` |

The first run of that drill reported a failure on the replay case. I stopped the acceptance, as the runbook requires. The cause was the drill, which was reading the wrong record of spent approvals. Enforcement was correct. I chose to fix the drill and leave enforcement untouched, a regression test was added that reproduces the failure, and the second run passed all seven.

### What else was observed on the installed build

- **The fingerprint gate.** I cancelled Touch ID on a prepared approval. Nothing was signed, no signature file existed and no audit record was written.
- **Rollback stays closed.** The verifier from before this work, pointed at the real trust anchors, could verify neither an old approval nor a new one.
- **Key rotation.** I retired the key and its anchor, enrolled a new one, and confirmed that the old approval no longer verified and that a new approval was accepted under the new key. An approval naming the retired key was refused in 31 milliseconds, before any fingerprint prompt.
- **Downgrade refusal.** A probe offering only classical X25519 to the phone link was refused at the handshake.

### Claim by claim

| Claim | Status |
| --- | --- |
| ML-DSA-65 signed mission approval, verified at the execution boundary and by a second verifier | ✅ Verified on the installed build |
| ML-DSA-65 signed audit checkpoints | ✅ Verified on the installed build. Rotation of the checkpoint key is tested in CI only. |
| Hybrid key establishment on the phone link, one hosted model route and one data route | ✅ Verified on the installed build. Group read from the connections. |
| Hybrid key establishment on the agent runtime's model calls | Required and working. The negotiated group has not yet been read from that connection. |
| Hybrid key establishment on speech and billing requests | Merged and tested in CI. Not yet observed on an installed build. |
| Whole-platform post-quantum protection | Not claimed |
| FIPS 140-3 validated cryptographic modules | Not claimed. The algorithms are those specified in FIPS 203 and FIPS 204. Module validation was not established. |
| ASD Information Security Manual compliance | Not claimed. No assessment was done. |
| Performance figures | Not claimed. There is no repeatable benchmark yet. |

### In CI

The approval boundary has its own suite that compiles the real verifier and attacks it with real ML-DSA-65 keys: tampering, expiry, replay of an identifier and of a nonce, a disallowed tool, a key that is not in the anchor, a wrong or missing context string, and an anchor that someone other than the administrator can write. The transport module has tests that a client requiring the hybrid group sends nothing to a classical-only server, and that certificate and hostname checks are preserved. On the approval boundary, each guard was removed in turn to prove that a test fails without it. On 10 December 2026 the 85 approval, installer and evidence tests passed again on the current main branch, inside a full CI run on a self-hosted macOS runner.

### Reproduce the public part yourself

Whether a public endpoint agrees the hybrid group can be checked by anyone with OpenSSL 3.5 or later:

```
openssl s_client -connect <host>:443 -tls1_3 -groups X25519MLKEM768
```

I ran this on 10 December 2026 against four public APIs that Jarvis depends on. Three agreed `X25519MLKEM768` and one refused the handshake. The three also accepted a classical-only offer, which is why the requirement has to be enforced by my client and cannot be left to the provider.

### How evidence is kept honest

Jarvis shows this work in a read-only view with four capabilities, five states and no score. An observation counts only on the build it was made on. It carries forward to a later build only when a digest shows that the code it covers is unchanged, and only for 45 days. In a comprehension check of that view, "verified" was read as "checked at some point", so the wording was changed to say plainly what was seen on an earlier build.

## 7. Remaining work

- **Larger parameter sets.** The ASD Information Security Manual (December 2026) approves ML-DSA-65 and ML-KEM-768, prefers ML-DSA-87 and ML-KEM-1024, and will not approve the smaller sets beyond 2030. Moving up is a planned change to the approval format and another cutover. The platform's cryptographic library already includes ML-DSA-87, untested here. Key establishment waits on servers: on 10 December 2026 the provider endpoints tested refused a hybrid group built on ML-KEM-1024.
- **Hybrid is a transition choice.** The same manual does not recommend hybrid schemes, though it permits them when one component is an approved algorithm. I chose hybrid because it is what TLS 1.3 standardised and what servers support. A pure scheme is the destination.
- **Server identity is classical** until post-quantum certificates exist in the public certificate system.
- **Routes not yet observed.** Two provider routes are merged and tested but not yet observed on an installed build, and one has no direct reading of its negotiated group.
- **Suppliers.** One supplier API refuses the hybrid group, and third-party clients negotiate for themselves. Each is in a dependency register with an interim control and a review date.
- **Signatures over outputs.** There is no post-quantum signature over build artifacts or the main evidence ledger. That design exists and is not built.
- **Trusted display.** A process running as me could raise its own fingerprint prompt with its own wording. What is displayed is what is signed only inside the administrator-installed signer.
- **Independent verification.** Observations were made by me working with an AI agent, on one machine. No third party has reviewed them.
- **Benchmarks.** Signing, verification and handshake cost have not been measured repeatably.

## 8. Standards and references

- [NIST FIPS 204, Module-Lattice-Based Digital Signature Standard](https://csrc.nist.gov/pubs/fips/204/final) (ML-DSA)
- [NIST FIPS 203, Module-Lattice-Based Key-Encapsulation Mechanism Standard](https://csrc.nist.gov/pubs/fips/203/final) (ML-KEM)
- [RFC 10024, Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3](https://www.rfc-editor.org/rfc/rfc10024.html) (X25519MLKEM768)
- [NIST IR 8547, Transition to Post-Quantum Cryptography Standards](https://csrc.nist.gov/pubs/ir/8547/final)
- [ASD Information Security Manual, Guidelines for cryptography](https://www.cyber.gov.au/ism/latest/guidelines-for-cryptography) (read at the December 2026 edition)
- [ASD, Planning for post-quantum cryptography](https://www.cyber.gov.au/publication/planning-for-post-quantum-cryptography)

Jarvis is a personal project, built outside work hours on my own equipment. It contains no employer data, configuration or intellectual property.
