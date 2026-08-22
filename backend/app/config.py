from pathlib import Path
import yaml


BASE_DIR = Path(__file__).resolve().parent.parent.parent
POLICY_FILE = BASE_DIR / "policies.yaml"


def load_policies() -> dict:
    """
    Load security policies from policies.yaml.
    """

    if not POLICY_FILE.exists():
        raise FileNotFoundError(
            f"Policy file not found: {POLICY_FILE}"
        )

    with open(POLICY_FILE, "r", encoding="utf-8") as file:
        policies = yaml.safe_load(file)

    return policies or {}