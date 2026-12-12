# EP-11 — Pack identity, exchange and traceability

**Status:** FINISHED. VR-00 and VL-00 through VL-06 are done. Evidence: `impl/VR-00.md` and `impl/VL-00.md` through `impl/VL-06.md`.

## Goal

Enable Curbpack to exchange, modify and verify Packs and Requirements across organizations while preserving identity, provenance and traceability from Requirements through Claims to Check results.

Curbpack verifies and reports technical facts. The publisher is responsible for the content, modifications and declared origin. Release decisions belong to the organization using the results.

## Principles

- **Identity:** Packs and Requirements have namespace-qualified identities.
- **Origin:** A publisher declares the source of copied objects and takes responsibility for that declaration.
- **Ownership:** Editing a Pack from another namespace requires explicit acceptance of responsibility for a new local copy.
- **Status:** Review status is a declaration, independent of signature validity.
- **Signatures:** Object signatures and verified signed Git commits provide authentication. A Pack can be signed with unsigned Requirements.
- **Exchange:** Export and Import preserve Packs v2 content and signatures. Neither requires all Requirements to be signed.
- **Traceability:** Claims reference exact Requirement payloads; Run Results preserve the Claim and Requirement relationships.
- **Claim impact:** Requirement changes expose affected Claims for explicit review, rebinding or Discovery. Existing Claims and historical results are never silently modified.
- **Review:** Historical objects can be resolved by identity and digest, including through local Git history.
- **Reporting:** Curbcheck executes configured Checks and reports findings independently. Release policy may evaluate those findings separately.

Packs v2 files remain the system of record. Git provides file history. A separate versions database is not required.

## User journey

```text
Extract source ──┐
                 ├── Requirements workspace
Import Pack ZIP ─┘         │
                           ├── Compare / Apply / Edit
                           │     └── Requirement changed?
                           │           └── Show affected Claims
                           │                 ├── Review / Rebind
                           │                 ├── Discovery
                           │                 └── Later
                           ├── Sign Requirement or Pack
                           └── Export Pack ZIP

Edit foreign Pack
    └── Confirm ownership
          └── Local Pack copy with origin

Requirement
    └── Claim (Requirement identity + digest)
          └── Checks
                └── Run Result
                      └── Review
                            └── Resolve historical chain
```

## Stories

| ID | User goal | Depends on |
|---|---|---|
| [VR-00](stories/done/VR-00-verification-methods.md) | Consistent signature verification and non-blocking export | — |
| [VL-00](stories/done/VL-00-Introduce-namespaces.md) | Namespace, origin and status contracts | VR-00 |
| [VL-01](stories/done/VL-01-fork-pack-req-at-edit.md) | Take ownership when editing a foreign Pack | VL-00 |
| [VL-02](stories/done/VL-02-import-export.md) | Import and export Packs as ZIP through the Requirements workflow | VL-01 |
| [VL-03](stories/done/VL-03-Review-changes-in-form.md) | Review Requirement changes in a form instead of JSON diff | VL-02 |
| [VL-04](stories/done/VL-04-Bind-claims-to-req.md) | Bind Claims to exact Requirement identities and digests | VL-00 |
| [VL-05](stories/done/VL-05-Claims-to-req-resolve.md) | Resolve historical Requirement–Claim–Check chains for Review | VL-04 |
| [VL-06](stories/done/VL-06-review-aff-claims-at-req-chng.md) | Show affected Claims after Requirement changes; offer Review, Rebind or Discovery | VL-01, VL-03, VL-04 |

## Placement

New functionality follows the target architecture's component ownership, headless backend, and Pydantic models of the approved Packs v2 contracts. Component ownership is defined in [CURBPACK_ARCHITECTURE.md](../../02-modularize-studio/CURBPACK_ARCHITECTURE.md) and `docs/arch/ARCHITECTURE.md`.

New pages are written in TypeScript under the owning component's `pages/` directory. The existing HTTP server is a thin adapter until FastAPI is introduced. Existing Python pages may be changed only where required to expose this epic's functionality. No new business logic is added to Python pages.

This placement does not change any story's behavior or acceptance criteria.

VR-00 and VL-00 establish the contracts that those Pydantic models implement, subject to each story's stated dependencies. Export ZIP extends completed EP-01 PE-11; VL-02 takes precedence for the new exchange workflow without rewriting that completed story.

Contract changes update human-approved `docs/reference/packs2.md` and the corresponding `docs/reference/workspace.md`; Pydantic implements the normative contracts and JSON Schema is generated. Reconcile `docs/agile/DECISIONS.md` when decisions change.

Each story defines its own behavior and Given/When/Then acceptance criteria. This epic establishes their shared purpose and execution order, not a second set of requirements.

## Epic acceptance

The epic is complete when all listed stories are accepted and their automated tests pass, with existing supported workflows preserved.

## Relation to existing functionality

Existing Extract, Compare, Apply, signing, Claims, Discovery, curbcheck and Review implementations are reused and extended through the applicable stories.

The former EP-11 stories covering persistent update queues, a separate Publish lifecycle and a SQLite versions index have been retired.

Git remains responsible for repository history; Curbpack is responsible for identifying, verifying and reporting the objects and relationships used in its workflows.