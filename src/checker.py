import re


def run_rule_checker(case):
    """
    Deterministic rule-based checks for common Cisco network issues.
    Returns findings that can be used by the AI diagnostic engine.
    """

    text = " ".join([
        str(case.get("symptom", "")),
        str(case.get("topology_note", "")),
        str(case.get("show_outputs", "")),
        str(case.get("expected_fault", "")),
        str(case.get("concept_tag", ""))
    ]).lower()

    findings = []

    # 1. Interface administratively down
    if (
        "administratively down" in text
        or "shutdown" in text
        or "interface is down" in text
    ):
        findings.append({
            "type": "interface_status",
            "severity": "HIGH",
            "message": "A network interface or sub-interface may be administratively down.",
            "evidence": "Administrative shutdown/down condition detected in the case evidence."
        })

    # 2. VLAN problem
    if "vlan" in text:
        if (
            "not allowed" in text
            or "wrong access vlan" in text
            or "missing vlan" in text
            or "vlan mismatch" in text
            or "native vlan" in text
        ):
            findings.append({
                "type": "vlan_configuration",
                "severity": "HIGH",
                "message": "A VLAN configuration problem was detected.",
                "evidence": "The case contains VLAN assignment, allowed-list, or mismatch evidence."
            })

    # 3. DHCP problem
    if "dhcp" in text:
        if (
            "no bindings" in text
            or "apipa" in text
            or "helper-address" in text
            or "wrong" in text
            or "missing" in text
        ):
            findings.append({
                "type": "dhcp",
                "severity": "HIGH",
                "message": "A DHCP configuration or relay problem may exist.",
                "evidence": "DHCP-related failure evidence was detected."
            })

    # 4. Routing problem
    if (
        "no route" in text
        or "route is missing" in text
        or "no route to" in text
        or "remote subnet not present" in text
        or "wrong destination network" in text
    ):
        findings.append({
            "type": "routing",
            "severity": "HIGH",
            "message": "A routing-table or route configuration problem was detected.",
            "evidence": "The case indicates a missing or incorrect route."
        })

    # 5. OSPF problem
    if "ospf" in text:
        if (
            "no neighbors" in text
            or "init" in text
            or "not enabled" in text
        ):
            findings.append({
                "type": "ospf",
                "severity": "HIGH",
                "message": "An OSPF neighbor or configuration problem was detected.",
                "evidence": "OSPF neighbor/configuration evidence was found."
            })

    # 6. ACL problem
    if "acl" in text or "access-list" in text:
        if "deny" in text or "blocked" in text or "blocking" in text:
            findings.append({
                "type": "acl",
                "severity": "HIGH",
                "message": "An ACL may be blocking the required traffic.",
                "evidence": "ACL deny/block evidence was detected."
            })

    # 7. NAT problem
    if "nat" in text:
        if (
            "empty" in text
            or "missing" in text
            or "no static mapping" in text
            or "outside" in text
        ):
            findings.append({
                "type": "nat",
                "severity": "HIGH",
                "message": "A NAT configuration problem was detected.",
                "evidence": "NAT translation or interface configuration evidence was found."
            })

    # 8. DNS problem
    if "dns" in text:
        if (
            "resolution fails" in text
            or "wrong dns" in text
            or "server unavailable" in text
        ):
            findings.append({
                "type": "dns",
                "severity": "MEDIUM",
                "message": "A DNS configuration or resolution problem was detected.",
                "evidence": "DNS resolution/configuration evidence was found."
            })

    # 9. Port security
    if "port-security" in text or "port security" in text:
        if "violation" in text or "err-disabled" in text:
            findings.append({
                "type": "port_security",
                "severity": "HIGH",
                "message": "A port-security violation was detected.",
                "evidence": "Port-security violation or err-disabled state was found."
            })

    # 10. CDP
    if "cdp" in text:
        if "disabled" in text or "no entries" in text:
            findings.append({
                "type": "cdp",
                "severity": "LOW",
                "message": "CDP appears to be disabled or no neighbor is being discovered.",
                "evidence": "CDP status/neighbor evidence was found."
            })

    # 11. HSRP
    if "hsrp" in text:
        if "priority" in text or "preemption" in text:
            findings.append({
                "type": "hsrp",
                "severity": "MEDIUM",
                "message": "HSRP priority or preemption configuration may need review.",
                "evidence": "HSRP priority/preemption information was detected."
            })

    # 12. IPv6
    if "ipv6" in text:
        if "forwarding disabled" in text:
            findings.append({
                "type": "ipv6",
                "severity": "HIGH",
                "message": "IPv6 forwarding appears to be disabled.",
                "evidence": "The case explicitly reports disabled IPv6 forwarding."
            })

    # Remove duplicate findings by type
    unique_findings = []
    seen = set()

    for finding in findings:
        if finding["type"] not in seen:
            unique_findings.append(finding)
            seen.add(finding["type"])

    if unique_findings:
        return {
            "status": "ERRORS_DETECTED",
            "findings": unique_findings
        }

    return {
        "status": "NO_DETERMINISTIC_ERROR",
        "findings": []
    }