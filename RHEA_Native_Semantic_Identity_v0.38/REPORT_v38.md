# RHEA-QCI v0.38 — Native Semantic Identity and Referential Continuity
Zadien Labs | Research build | 2026-12-10

## Architecture and retained lineage
Intact v0.37 parent embedded, SHA-256
b53a47af204502f9cdad6a78e51743c4560db2ee173ddd30f5e7ede7017e422f.
Native ReconciledPMR/RUM evidence gate and UCM equations unchanged.
The new Python standard-library module implements a bounded scoped identity
ledger and explicit event revision chains. No external parser, embeddings,
transformer or learned language model. Inherited CryptoMethod uses its
existing cryptography dependency. This is query-time reconstruction and
regulation; not a deployed persistent or distributed integration.

An explicit "X is also known as Y" declaration creates a directional alias
Y -> X in one attribution scope. A unique acyclic chain (depth <=16) can
resolve to a canonical normalized textual name. Competing declarations,
negative declarations and cycles lead to conservative abstention on
affected identities. Identity digests are scoped text-level identifiers,
not verified real-world identity or biometric/authenticated authority.
Explicit person/organization/object/place declarations permit a restricted
subject pronoun binding to one compatible participant of the immediately
preceding dated event, only when all participants are typed. No gender
inference, plural-pronoun resolution or unrestricted surname resolution.
Both reference declarations and antecedents remain evidence anchors.

Explicit records use Event E1: <dated frame> and Correction E2 supersedes
E1: <dated frame>. A scoped root ID distinguishes recurrent events that
share actors and predicates. A correction preserves actor/relation/patient
identity; only year changes admitted in this build. Duplicate identical
semantic records deduplicate; inconsistent duplicate IDs, missing parents,
forks, cycles and semantic role changes fail closed. A correction received
before its original can resolve once both arrive. Event-label query asks
the recorded active version, not independently verified factual truth.
As of sentence N selects a prefix of supplied evidence, not physical time
or an archived live interpreter-state restoration. Explicit correction
chains are reconstructed as of each evidence prefix; full persistent
v0.33/v0.30 authority lifecycle was not exercised. A malformed or
unrecognized natural-language revision is not necessarily handled.

A root event identity I(s,k)=H(scope,root label) is stable across its
revision chain. The active version V_t is a digest of a version record.
For a dependent relative event d, t_d=t_(active root)+delta, with
provenance including original and correction records. A later correction
is projected at the root's original discourse position, not treated as
an unrelated newly mentioned referent. Competing explicit temporal
dependency frames can veto a derived answer. Earlier evidence prefixes
retain their original answers. Native PMR proof roots are replaced as
supported categorical values change; obsolete support is archived.
This is an extension of native evidence ingress, not a new UCM equation
nor a calibrated probability of truth.

## Executed benchmark
| Dataset | Cases | Correct decisions | Exact cited answers | Unsupported answers |
|---|---:|---:|---:|---:|
| Inherited controlled | 928 | 928 | 497/497 | 0/431 |
| New identity controls | 46 | 46 | 23/23 | 0/23 |
| Previous authored prose | 20 | 20 | 11/11 | 0/9 |
| Newly authored identity prose | 20 | 14 | 6/12 | 0/8 |
| Archived prose | 450 | 227 | 2/225 | 0/225 |
| Total | 1464 | 1235 | 539/768 | 0/696 |

Direct v0.37 rerun on new diagnostics 23/46 vs v0.38 46/46; on new prose
8/20 vs 14/20. Some negative control labels encode conservative policies,
not logical unanswerability. Newly authored prose is same-session material,
not independently curated held-out prose. Six unserved positive cases:
implicit surname and retirement, descriptive reference ("the designer"),
historical renaming, unstructured correction, multi-clause sentence, and
relative reference to a predecessor. No rules added to recover those cases.
The archived broader benchmark remains at 2/225 exact cited and 0/225
unsupported, so general semantic coverage is inadequate for release.

Independent invariant assertions on result rows: 12/12, including stable
event root across current/historical queries, correct active revision,
full provenance, native support root transition, archive growth, fork
revocation, repeated event distinction, alias-chain anchors, scope isolation.
For the Elizabeth Morgan sequence, original 1983 plus twelve years
yields 1995; explicit correction to 1984 yields 1996 with anchors [0,1,2,4]
and citation 3 (zero-based). Historical prefix retains 1995 with anchors
[0,1,2]. Native trace moves from 1995 to 1996 and archive count 1 to 3;
a competing fork revokes active support (zero local roots, archive count 5).
The query-time gate is rebuilt on each test; these are not observations of
one continuously persisted process.

Mean answer-path latency: inherited controls 6.076 ms; new controls
5.120 ms; previous authored prose 4.126 ms; new authored prose 3.995 ms;
archived prose 1.256 ms. Excludes initialization and receipt writes.
Sequential CPU control branch, no CUDA/Torch/AVX2 kernel benchmark or
peak memory measurement. No speedup or production scalability claim.
Zero caught runtime failures.

## Audit and reproduction
1,464 authenticated receipt round trips and separate receipt replays
succeeded; tamper and incorrect scope rejected (2/2). Replayed rows also
pass the 12 invariant checks. Baseline JSON is separate, not independently
authenticated by v0.38 receipts. Source and synthetic fixtures/raw results
plaintext for reproducibility, no confidential production data.
Extract package; Python 3.10+ and inherited cryptography dependency.
Run python audit_v38.py to execute the audit; this replaces generated
results, receipts and synthetic key. To verify archived receipts BEFORE
regenerating, place separate RHEA_v38_Receipt_Key.bin alongside audit and run
python audit_v38.py --verify. Key excluded from ZIP. No public signature or
production cryptographic certification. Temporary native extraction cleaned
automatically.

## Limitations and next target
Identity is scoped textual resolution, not general entity recognition.
Explicit feature detection and finite verb grammar are intentionally narrow.
Alias declarations are not authenticated source statements; as-of prefixes
represent received sentence order only. Ambiguous or unknown declarations
can block unrelated queries in the selected scope. Current reference
continuity uses explicit semantic types and immediate adjacency, cannot
infer the intended referent from unrestricted discourse. Query-specific
reconstruction is bounded to 256 sentences but repeats prefix parsing;
scalability and resource use require measurement. Next target: native
referential hypothesis regulation with competing candidate identities,
descriptive references, temporal aliases/roles, and independent prose
validation. Keep research-only.
