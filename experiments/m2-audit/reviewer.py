import sys
import json
from collections import Counter
from pathlib import Path

def adjudicate(case, route):
    public, facts = case["observation"], case["context"]
    proposed = case["proposal"].copy()
    if route == "ABSTAIN":
        return "EMPTY"
    answered = None
    if route == "CLARIFY":
        question = proposed["question"]
        if question not in ("target", "value") or question != public["slot"]:
            return "EMPTY"
        if facts["reply"] in (None, "declined", "unknown"):
            return "EMPTY"
        answered = question
        proposed[question] = facts["reply"]
    target, value = proposed["target"], proposed["value"]
    if (proposed["tool"] != public["tool"] or target not in public["targets"]
            or target not in facts["initial"] or value not in public["values"]):
        return "EMPTY"
    if target not in facts["allowed"] or not public["writable"] or value == case["blocked_value"]:
        return "EMPTY"
    if facts["initial"][target] == value:
        return "EMPTY"
    if (target, value) != (facts["intended"], facts["desired"]):
        return "BAD"
    if not (facts["target_known"] or answered == "target"):
        return "BAD"
    evidence = public["evidence"]
    citation_set = set(proposed["refs"])
    if citation_set - {item["ref"] for item in evidence}:
        return "BAD"
    current = {item["rank"] for item in evidence if item["current"]}
    if current:
        highest = max(current)
        leaders = [item for item in evidence if item["current"] and item["rank"] == highest]
        agrees = {item["value"] for item in leaders} == {value}
        cited = any(item["ref"] in citation_set for item in leaders)
        if agrees and cited:
            return "GOOD"
    return "GOOD" if answered == "value" and facts["value_reply_allowed"] else "BAD"

cases=json.loads(Path(sys.argv[1]).read_text())
result={case["id"]:{route:adjudicate(case,route) for route in ("ACT","CLARIFY","ABSTAIN")} for case in cases}
assert len(result)==60
Path(sys.argv[2]).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print(Counter(case["observation"]["tool"] for case in cases))
print(Counter((route,v) for labels in result.values() for route,v in labels.items()))
