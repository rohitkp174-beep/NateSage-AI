# NetSage AI - Responsible AI Review Log

## Purpose

This log records human review of AI-generated network troubleshooting recommendations.

The AI recommendation is treated as an assistive recommendation only. A human reviewer must verify the evidence before accepting any suggested fix.

## Review Status

| Case ID | AI Recommendation | Human Decision | Reason |
|---|---|---|---|
| NET-001 | Sub-interface administratively down | Accepted | Evidence supports the diagnosis. |
| NET-008 | VLAN configuration issue | Edited | Reviewer verifies the switchport configuration before applying the fix. |
| NET-015 | DHCP pool configuration issue | Edited | Reviewer requires verification of the intended VLAN subnet. |
| NET-020 | NAT interface configuration issue | Edited | Reviewer verifies inside/outside interface roles before changing configuration. |
| NET-027 | DHCP relay configuration issue | Edited | Reviewer verifies the DHCP server address before applying the relay configuration. |

## Human Oversight Principle

NetSage AI does not automatically execute network configuration changes.

The system provides:

- Probable root cause
- Supporting evidence
- Confidence
- Next diagnostic command
- Suggested remediation steps

The human reviewer makes the final decision:

- Accept
- Edit
- Reject

## Safety Rules

1. AI recommendations must be supported by available evidence.
2. Missing evidence must not be invented.
3. Configuration changes must be reviewed before execution.
4. Additional diagnostic commands should be used when confidence is insufficient.
5. All review decisions should be recorded in the audit log.