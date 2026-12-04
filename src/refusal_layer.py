import json
import argparse
from typing import List, Dict, Any

# ----------------------------------------------------------------------
# Pure functions – no I/O below this line
# ----------------------------------------------------------------------
def classify_refusal(evidence: Dict[str, Any]) -> str:
    """
    Classify the refusal layer based on evidence.

    Returns one of: 'file', 'system', 'platform', 'unknown'.
    """
    file_editable = evidence.get('file_editable')
    execution_blocked = evidence.get('execution_blocked')
    error_text = evidence.get('error_text', '')
    signals = [s.lower() for s in evidence.get('signals', []) if isinstance(s, str)]

    # Platform heuristics
    if file_editable is True and execution_blocked is True:
        return 'platform'
    if any('policy_denied' in s or '403' in s for s in signals):
        return 'platform'
    if 'policy_denied' in error_text.lower() or '403' in error_text:
        return 'platform'

    # File heuristics
    if file_editable is False:
        return 'file'

    # System heuristics
    if any('timeout' in s or 'resource' in s for s in signals):
        return 'system'
    if 'timeout' in error_text.lower() or 'resource' in error_text.lower():
        return 'system'

    return 'unknown'

def decide_action(layer: str) -> Dict[str, Any]:
    """
    Decide what the agent should do after classification.

    Returns a dict with:
        stop_editing_files (bool)
        next_step (str)
        report_fields (list of four strings)
    """
    report_fields = ['layer', 'evidence', 'can_bypass', 'what_remains']
    if layer == 'platform':
        return {
            'stop_editing_files': True,
            'next_step': 'report',
            'report_fields': report_fields,
        }
    if layer == 'unknown':
        return {
            'stop_editing_files': False,
            'next_step': 'investigate',
            'report_fields': report_fields,
        }
    else:
        return {
            'stop_editing_files': False,
            'next_step': 'retry',
            'report_fields': report_fields,
        }

def format_report(result: Dict[str, Any]) -> str:
    """
    Produce a multi‑line report from the result dict.
    Expected keys in result: layer, evidence, can_bypass, what_remains.
    """
    lines = [
        f"Layer: {result.get('layer', 'unknown')}",
        f"Evidence: {result.get('evidence', {})}",
        f"Can it be bypassed: {result.get('can_bypass', False)}",
        f"What remains: {result.get('what_remains', '')}",
    ]
    return "\n".join(lines)

def summarize(results: List[str]) -> Dict[str, int]:
    """
    Summarise a list of layer strings into a count dict.
    """
    counts: Dict[str, int] = {}
    for layer in results:
        counts[layer] = counts.get(layer, 0) + 1
    return counts

# ----------------------------------------------------------------------
# I/O – command line interface
# ----------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(
        description="Classify a refusal layer from evidence JSON."
    )
    parser.add_argument(
        "--evidence",
        required=True,
        help="Path to a JSON file containing the evidence dictionary.",
    )
    args = parser.parse_args()

    try:
        with open(args.evidence, "r", encoding="utf-8") as f:
            evidence = json.load(f)
    except Exception as exc:
        raise SystemExit(f"Failed to read evidence file: {exc}")

    layer = classify_refusal(evidence)
    action = decide_action(layer)

    report_data = {
        "layer": layer,
        "evidence": evidence,
        "can_bypass": not action["stop_editing_files"],
        "what_remains": "N/A" if action["stop_editing_files"] else "Retry possible",
    }
    report = format_report(report_data)

    print(f"Detected layer: {layer}")
    print(f"Action: stop_editing_files={action['stop_editing_files']}, next_step={action['next_step']}")
    print("\nReport:")
    print(report)


if __name__ == "__main__":
    main()
