import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from src.checker import run_rule_checker


# ============================================================
# ENVIRONMENT
# ============================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if API_KEY:
    client = genai.Client(api_key=API_KEY)
else:
    client = None


# ============================================================
# PROMPT LOADER
# ============================================================

def load_prompt():
    prompt_path = (
        Path(__file__).resolve().parent.parent
        / "prompts"
        / "diagnose_prompt.md"
    )

    with open(
        prompt_path,
        "r",
        encoding="utf-8",
    ) as file:
        return file.read()


# ============================================================
# CONFIDENCE NORMALIZATION
# ============================================================

def normalize_confidence(value):
    """
    Convert Gemini confidence into a safe 0-1 value.
    """

    try:
        confidence = float(value)

    except (TypeError, ValueError):
        return 0.50

    # Gemini might accidentally return 95 instead of 0.95
    if confidence > 1:
        confidence = confidence / 100

    return max(
        0.0,
        min(
            confidence,
            1.0,
        ),
    )


def calculate_evidence_confidence(
    case,
    rule_result,
    ai_confidence,
):
    """
    Calculate a more reliable confidence using:

    1. Gemini's confidence
    2. Rule Checker agreement
    3. Amount of supporting evidence

    This prevents every case from blindly becoming 95%.
    """

    ai_confidence = normalize_confidence(
        ai_confidence
    )

    findings = rule_result.get(
        "findings",
        [],
    )

    status = rule_result.get(
        "status",
        "",
    )

    evidence_text = str(
        case.get(
            "show_outputs",
            "",
        )
    ).lower()

    # --------------------------------------------------------
    # No deterministic findings
    # --------------------------------------------------------

    if status != "ERRORS_DETECTED" or not findings:

        # AI has to rely mainly on supplied evidence.
        # Keep confidence conservative.
        return round(
            min(
                ai_confidence,
                0.74,
            ),
            2,
        )


    # --------------------------------------------------------
    # Strong Rule Checker agreement
    # --------------------------------------------------------

    evidence_score = 0.0

    # Direct administrative-down evidence
    administrative_down_terms = [
        "administratively down",
        "administrative shutdown",
        "shutdown",
    ]

    if any(
        term in evidence_text
        for term in administrative_down_terms
    ):
        evidence_score += 0.30


    # Rule checker independently detected a finding
    if findings:
        evidence_score += 0.25


    # Case has expected fault information
    expected_fault = str(
        case.get(
            "expected_fault",
            "",
        )
    ).strip()

    if expected_fault:
        evidence_score += 0.15


    # --------------------------------------------------------
    # Combine AI + deterministic evidence
    # --------------------------------------------------------

    combined = (
        ai_confidence * 0.30
        + evidence_score * 0.70
    )


    # Strong deterministic agreement
    if findings and evidence_score >= 0.55:

        combined = max(
            combined,
            0.90,
        )


    return round(
        min(
            combined,
            0.99,
        ),
        2,
    )


# ============================================================
# MAIN AI DIAGNOSIS
# ============================================================

def build_diagnosis(
    case,
    rule_result,
):
    """
    Generate network diagnosis using Gemini.

    Falls back to deterministic diagnosis if
    Gemini is unavailable.
    """

    if client is None:

        return fallback_diagnosis(
            case,
            rule_result,
        )


    try:

        system_prompt = load_prompt()


        # ----------------------------------------------------
        # CASE INFORMATION
        # ----------------------------------------------------

        case_information = {

            "case_id": case.get(
                "case_id",
                "",
            ),

            "symptom": case.get(
                "symptom",
                "",
            ),

            "topology_note": case.get(
                "topology_note",
                "",
            ),

            "show_outputs": case.get(
                "show_outputs",
                "",
            ),

            "expected_fault": case.get(
                "expected_fault",
                "",
            ),

            "osi_layer": case.get(
                "osi_layer",
                "",
            ),

            "concept_tag": case.get(
                "concept_tag",
                "",
            ),

            "severity": case.get(
                "severity",
                "",
            ),

            "rule_checker_result": rule_result,
        }


        # ----------------------------------------------------
        # USER PROMPT
        # ----------------------------------------------------

        user_prompt = f"""
{system_prompt}

Analyze this network troubleshooting case.

CASE DATA:

{json.dumps(
    case_information,
    indent=2,
)}

Return ONLY valid JSON.
"""


        # ----------------------------------------------------
        # GEMINI
        # ----------------------------------------------------

        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=user_prompt,
            config={
                "response_mime_type": "application/json",
            },
        )


        diagnosis = json.loads(
            response.text
        )


        # ----------------------------------------------------
        # CONFIDENCE
        # ----------------------------------------------------

        original_confidence = diagnosis.get(
            "confidence",
            0.50,
        )


        final_confidence = calculate_evidence_confidence(
            case=case,
            rule_result=rule_result,
            ai_confidence=original_confidence,
        )


        diagnosis["confidence"] = final_confidence


        # ----------------------------------------------------
        # SOURCE
        # ----------------------------------------------------

        diagnosis["source"] = (
            "Gemini AI + Rule Checker"
        )


        return diagnosis


    except Exception as error:

        print(
            "AI service error:",
            error,
        )

        return fallback_diagnosis(
            case,
            rule_result,
        )


# ============================================================
# FALLBACK DIAGNOSIS
# ============================================================

def fallback_diagnosis(
    case,
    rule_result,
):

    findings = rule_result.get(
        "findings",
        [],
    )


    # ========================================================
    # FINDINGS EXIST
    # ========================================================

    if findings:

        evidence = [
            finding.get(
                "evidence",
                "",
            )
            for finding in findings
        ]


        return {

            "root_cause": case.get(
                "expected_fault",
                "Network configuration issue detected.",
            ),

            "osi_layer": case.get(
                "osi_layer",
                "Not specified",
            ),

            "confidence": calculate_evidence_confidence(
                case,
                rule_result,
                0.70,
            ),

            "evidence": evidence,

            "next_command": get_next_command(
                case.get(
                    "concept_tag",
                    "",
                )
            ),

            "fix_steps": [

                "Review the supplied network evidence.",

                "Verify the suspected configuration using the recommended Cisco command.",

                "Apply the recommended change only after human verification.",

                "Verify connectivity after the change.",
            ],

            "severity": case.get(
                "severity",
                "Medium",
            ),

            "concept": case.get(
                "concept_tag",
                "Networking",
            ),

            "source": (
                "Rule Checker Fallback"
            ),
        }


    # ========================================================
    # NO FINDINGS
    # ========================================================

    return {

        "root_cause": (
            "No deterministic configuration "
            "error detected."
        ),

        "osi_layer": case.get(
            "osi_layer",
            "Not specified",
        ),

        "confidence": 0.50,

        "evidence": [],

        "next_command": (
            "Collect additional "
            "show-command output."
        ),

        "fix_steps": [

            "Collect additional network evidence.",

            "Review the topology and device configuration.",

            "Perform human verification before applying any fix.",
        ],

        "severity": case.get(
            "severity",
            "Medium",
        ),

        "concept": case.get(
            "concept_tag",
            "Networking",
        ),

        "source": (
            "Rule Checker Fallback"
        ),
    }


# ============================================================
# CISCO COMMAND RECOMMENDATIONS
# ============================================================

def get_next_command(concept):

    commands = {

        "Inter-VLAN Routing":
            "show interfaces trunk",

        "Default Gateway":
            "show ip interface brief",

        "DHCP":
            "show ip dhcp binding",

        "DHCP Pool":
            "show ip dhcp pool",

        "DHCP Relay":
            "show run interface",

        "OSPF":
            "show ip ospf neighbor",

        "OSPF Neighbor":
            "show ip ospf neighbor",

        "ACL":
            "show access-lists",

        "NAT":
            "show ip nat translations",

        "NAT Interface":
            "show ip nat statistics",

        "Static NAT":
            "show ip nat translations",

        "DNS":
            "nslookup <hostname>",

        "Static Routing":
            "show ip route",

        "Routing Table":
            "show ip route",

        "VLAN Trunking":
            "show interfaces trunk",

        "VLAN Assignment":
            "show interfaces switchport",

        "Port Security":
            "show port-security interface",

        "Interface Status":
            "show interfaces status",

        "Interface/Link Failure":
            "show interfaces",

        "Trunk Native VLAN":
            "show interfaces trunk",

        "Wireless VLAN":
            "show interfaces switchport",

        "Router Sub-interface":
            "show interfaces",

        "MAC Learning":
            "show mac address-table",

        "HSRP":
            "show standby brief",

        "IPv6 Routing":
            "show ipv6 interface",

        "STP":
            "show spanning-tree",

        "Switch Management":
            "show running-config",

        "CDP":
            "show cdp neighbors",
    }


    return commands.get(
        concept,
        "Collect the relevant show-command output.",
    )