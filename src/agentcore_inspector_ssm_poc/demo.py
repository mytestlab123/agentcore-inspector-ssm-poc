"""Run the local synthetic POC workflow."""

import json

from .coordinator import RemediationCoordinator


def main() -> None:
    result = RemediationCoordinator().run("FINDING_01")
    print(json.dumps(result.model_dump(mode="json"), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
