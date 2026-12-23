"""Small builders so each test states only what it changes."""


def attr(value="x", confidence=0.9, evidence="seen on the tag"):
    return {"value": value, "confidence": confidence, "evidence": evidence}


def good_facts():
    return {
        "category": attr("wallet"),
        "brand": attr(None, 0.0, None),
        "colour": attr("black", 0.95, "black leather"),
        "material": attr("leather", 0.7, "grain visible"),
        "size": attr(None, 0.0, None),
        "condition": "good",
        "condition_confidence": 0.6,
        "defects": ["small scratch on one corner"],
    }
