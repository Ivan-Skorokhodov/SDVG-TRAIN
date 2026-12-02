# Medusa external Oracle — интеграция с SDVG Core 0.8.0

Контракт-источник: `Davidmasle/sdvg@b12ba8e1:docs/dev3_security_remediation/MEDUSA_EXTERNAL_ORACLE_CONTRACT.md`.
Второй lifecycle, acceptance store или альтернативная Oracle-архитектура **не вводятся**.

## 1. Wrapper

`medusa_external_wrapper.py <plan.json> <after_dir>`

- controller-owned Python wrapper;
- проверяет `evaluator.manifest_sha256`, `candidate.commit/tree`,
  `candidate.build_manifest` и dist manifest;
- запускает v5 process-separated Oracle;
- печатает ровно одну JSON-строку на obligation:
  `{"obligation_id": "...", "verdict": "PASS|FAIL|ERROR", "observed": {...}}`.

Кандидат не выбирает wrapper, план, evaluator, digest, обязательства или verdict.

## 2. Plan schema

```json
{
  "schema": "sdvg.medusa-oracle-plan/1",
  "evaluator": {"root": "/opt/sdvg-oracles/medusa_v6", "manifest_sha256": "…"},
  "candidate": {
    "repo": "/opt/sdvg-candidate/medusa-scoped",
    "ref": "<commit-or-ref>",
    "package": "/opt/sdvg-builds/<id>/packages",
    "commit": "…", "tree": "…", "build_manifest": {"payment": {"sha256": "…"}, "core-flows": {"sha256": "…"}}
  },
  "app_root": "/opt/sdvg-medusa-runtime",
  "out": "/opt/sdvg-runs/<id>",
  "runtime_memory_max": "12G",
  "timeout_seconds": 1800,
  "obligations": {
    "17865-concurrent": {"kind": "concurrent"},
    "17865-idempotent": {"kind": "idempotent"},
    "17865-failure": {"kind": "failure"},
    "17865-genuine": {"kind": "genuine"},
    "17865-guest": {"kind": "guest"}
  }
}
```

## 3. OracleSpec.execution

```json
{
  "kind": "medusa-application",
  "authority_class": "INDEPENDENT_BEHAVIORAL",
  "authoritative": true,
  "independent": true,
  "argv": [
    "python3",
    "/opt/sdvg-oracles/medusa_external_wrapper.py",
    "/opt/sdvg-oracles/medusa-plan.json",
    "{after_dir}"
  ],
  "cwd": "{after_dir}",
  "timeout_seconds": 1800,
  "script_digests": [
    {"path": "/opt/sdvg-oracles/medusa_external_wrapper.py", "sha256": "…"},
    {"path": "/opt/sdvg-oracles/medusa-plan.json", "sha256": "…"}
  ]
}
```

`authority_class=DIAGNOSTIC_ONLY` для Medusa wrapper не допускается.
`enforcement_tier=OS_ENFORCED` фиксируется по bwrap-исполнению candidate app.

## 4. Per-obligation mapping

Wrapper обязан эмитить отдельное наблюдение на каждое объявленное
`OracleSpec.obligation`; один общий PASS на весь Medusa-run не допускается.
`observed` содержит `kind`, `pass`, `failures`, `candidate_commit`,
`candidate_tree`, `execution_status`.

## 5. Границы

- hidden expectations/plan/observer state не попадают в candidate workspace;
- candidate не имеет observer socket, admin/provider capability, evaluator creds;
- результат wrapper — evidence, не permission; acceptance — отдельный
  `AcceptanceDecision` и isolation evidence;
- `LocalObligationOracle` не используется для Medusa напрямую; wrapper —
  осознанная граница по контракту.

## 6. Текущий статус

- wrapper: implemented;
- per-obligation results: positive 5/5 PASS; baseline concurrent FAIL;
  мутанты отклонены;
- tamper evaluator/build manifest → ERROR;
- `HOST_IDENTITY_ISOLATION_VERIFIED=false` (BLOCKED_EXTERNAL);
- `UNTRUSTED_MODEL_EXECUTION_READY=false` (same-UID + in-band residual).


## 7. Final v6.1 digests

- Evaluator manifest: `0aade2fcb7191204146e5983333f76059fbc9beea4fdcd0ad5656fd57b2cdd57`.
- Output root: `after_dir/medusa-oracle` (`verdict.json`, `child.*`, `wrapper.*`).
- Plan/script digest authority: Core `OracleSpec.execution.script_digests`; the
  wrapper additionally verifies evaluator, candidate commit/tree and build
  manifests. A mismatched evaluator/build manifest yields `ERROR` on every
  obligation.


## 8. v7 digests and hardening

- Evaluator manifest: `6eb94a1a2f3dd62b09b59dec0c343027d3f3769bd2398a8758dfe150a99cfa49`.
- Output root: `after_dir/medusa-oracle`.
- Candidate build: `build_candidate.py` v7 runs inside bwrap; source audit rejects
  symlinks; controller tsconfig ignores candidate outDir; dist copied via safe_export;
  runtime package.json is the trusted baseline.
- Candidate mount: `/app` contains only app host/config/provider/jest/preload and
  read-only node_modules; supervisor/observer/wrapper are not mounted.
- Tamper evaluator/build manifest -> ERROR on all obligations.


## 9. v9 digests and evidence integrity

- Evaluator manifest: `657c4cb0d81720cad6e557d92156157d60a4d6368175dc284f64ca9bcc3f07bd`.
- Output root: `after_dir/medusa-oracle`.
- DB: per-run PostgreSQL container, `--network none`, scram-sha-256, app role
  only; postgres/eval passwords supervisor-only; `COPY TO PROGRAM` denied.
- DB isolation control from the exact app mount: 8/8 PASS.
- Shipped build-escape control is schema /8 with FSMONITOR_DISABLED: 6/6 PASS.
- Direct package control (dist + root symlink): 2/2 PASS.
- Evidence/v9 is regenerated from the same evaluator manifest used by wrapper plans.
- Build: bwrap, source audit, controller tsconfig, safe_export, baseline
  package.json, fsmonitor disabled; build escape 6/6, direct package 1/1.
- Mount: narrow `/app`, no supervisor/observer/wrapper; real-mount 9/9.
