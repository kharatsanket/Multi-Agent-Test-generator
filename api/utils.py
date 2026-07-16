def expand_domain_plan(domains: dict) -> list[str]:
    plan = []

    for domain, count in domains.items():
        plan.extend([domain] * count)

    return plan


def expand_difficulty_plan(total: int, mix: dict) -> list[str]:
    plan = []

    for difficulty, count in mix.items():
        plan.extend([difficulty] * count)

    if len(plan) != total:
        raise ValueError(
            f"Difficulty count ({len(plan)}) must equal total questions ({total})"
        )

    return plan