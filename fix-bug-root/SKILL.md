---
name: fix-bug-root
description: Diagnose a failure and verify its cause. Skip implementation-only requests with an agreed remedy.
---

# Fix Bug Root

## Diagnosis and verification

Choose the shortest reliable investigation. Record expected and observed behavior, impact and reproduction or the strongest available evidence. Trace the failing state across relevant callers and contracts. Test competing explanations and state unresolved uncertainty.

Identify the violated invariant and its owner. A local defect can have a local remedy. Check related paths before proposing wider changes. Preserve valid behavior and avoid masking the failure with silent defaults, sleeps, blind retries or weakened tests.

For diagnosis alone, propose a discriminating regression check. When implementation is authorized, reproduce before the fix where possible, verify the same case afterwards and check neighboring behavior. Report any untested path.

## Reporting

Explain the trigger, causal evidence, affected paths, proposed remedy and regression result. Identify temporary mitigations and residual risk explicitly.
