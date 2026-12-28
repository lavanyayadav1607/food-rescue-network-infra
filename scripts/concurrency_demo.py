"""2026-12-28 · Exit nonzero on any result other than one durable winner."""

import _path  # noqa: F401 - 2026-12-28 · expose project imports for direct execution
from app.services.lab import race
import json

if __name__ == "__main__":
    result = race()
    print(json.dumps(result, indent=2))
    assert sum(r["result"] == "Committed" for r in result["rows"]) == 1
    assert len(result["final"]) == 1 and result["final"][0]["status"] == "CLAIMED"
