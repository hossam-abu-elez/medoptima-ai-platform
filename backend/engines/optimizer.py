import random, math

TREATMENTS = {}

def _fitness(combo, budget):
    cost = sum(d["c"] for d in combo)

    eff = 1 - math.prod(max(0, 1 - d["e"]) for d in combo)

    side = sum(d["s"] for d in combo) / len(combo) if combo else 0

    budget_ok = 1.0 if cost <= budget else max(0, 1 - (cost - budget) / (budget + 1))

    return (eff * 0.55) + ((1 - side) * 0.25) + (budget_ok * 0.20)


def run_ga(disease: str, budget: int, generations: int = 80, pop_size: int = 50):

    pool = TREATMENTS.get(disease, TREATMENTS.get("Gastroenteritis", []))

    if not pool:
        pool = [{"n": "Supportive care", "c": 10, "e": 0.65, "s": 0.05, "cls": "Supp"}]

    def rnd():
        return random.sample(pool, random.randint(1, min(3, len(pool))))

    population = [rnd() for _ in range(pop_size)]
    convergence = []

    for _ in range(generations):

        scored = sorted(population, key=lambda c: _fitness(c, budget), reverse=True)

        if not scored:
            break

        convergence.append(round(_fitness(scored[0], budget), 4))

        elite = scored[: max(2, pop_size // 5)]

        children = []

        while len(children) < pop_size - len(elite):

            p1, p2 = random.sample(elite, 2)

            cut = random.randint(0, min(len(p1), len(p2)))

            child = p1[:cut] + p2[cut:]

            # remove duplicates by name
            seen = set()
            child = [t for t in child if not (t["n"] in seen or seen.add(t["n"]))]

            if not child:
                child = rnd()

            if random.random() < 0.15:
                child.append(random.choice(pool))

            children.append(child[:3])  # limit size

        population = elite + children

    population = sorted(population, key=lambda c: _fitness(c, budget), reverse=True)

    best = population[0]

    bud_plan = min(
        (c for c in population if sum(t["c"] for t in c) <= budget),
        default=min(pool, key=lambda t: t["c"]),
        key=lambda c: _fitness(c, budget) if isinstance(c, list) else 0
    )

    adv_plan = sorted(pool, key=lambda t: t["e"], reverse=True)[:3]

    def summary(combo, label, badge):
        eff_val = 1 - math.prod(max(0, 1 - t["e"]) for t in combo)

        return {
            "label": label,
            "badge": badge,
            "drugs": [{"name": t["n"], "class": t["cls"], "cost": t["c"]} for t in combo],
            "total_cost": sum(t["c"] for t in combo),
            "efficacy": round(eff_val * 100, 2),
            "side_effect_risk": round(sum(t["s"] for t in combo) / len(combo) * 100, 2),
            "fitness": round(_fitness(combo, budget), 4),
        }

    return {
        "plans": [
            summary(best, "GA-Optimized Plan", "Optimal"),
            summary(bud_plan, "Budget-Friendly Plan", "Budget"),
            summary(adv_plan, "Advanced Protocol", "Advanced"),
        ],
        "generations_run": generations,
        "convergence": convergence[::10],
        "best_fitness": round(_fitness(best, budget), 4),
    }