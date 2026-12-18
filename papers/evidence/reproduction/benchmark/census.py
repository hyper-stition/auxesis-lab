"""Recompute only the root decisions, information witnesses and maintenance policies used in the paper."""
import json
import math

from efe_bench.benchmark import benchmark_cases, benchmark_planners
from efe_bench.evaluate import evaluate
from efe_bench.metrics import action_metrics
from efe_bench.planners import BayesOptimalPlanner, EFEPlanner


def main():
    cases = benchmark_cases()
    bayes = BayesOptimalPlanner()
    canonical = EFEPlanner(beta=1.)
    positive = actions = agree = proxy_cases = 0
    regrets = []; proxy_ig_errors = []; proxy_evsi = []
    example = {}
    for case in cases:
        m = case.model
        q = [bayes.action_value(m, m.initial_belief, j, m.planning_horizon) for j in range(len(m.actions))]
        advantage = max(q[j] for j in case.sensing_actions) - max(v for j, v in enumerate(q) if j not in case.sensing_actions)
        positive += advantage > 1e-10
        actions += len(q)
        if case.family == 'proxy_relevance' and not dict(case.parameters)['target_correlation']:
            a = m.actions.index('inspect_proxy')
            metrics = action_metrics(m, m.initial_belief, a, m.planning_horizon, bayes)
            proxy_ig_errors.append(abs(metrics.information_gain-math.log(dict(case.parameters)['cardinality'])))
            proxy_evsi.append(abs(metrics.evsi)); proxy_cases += 1
        if case.case_id == 'cost_accuracy-000':
            for i, a in enumerate(m.actions):
                metrics = action_metrics(m, m.initial_belief, i, m.planning_horizon, bayes)
                example[a] = dict(ig=metrics.information_gain, evsi=metrics.evsi, q=q[i])
        if case.family == 'maintenance':
            score = evaluate(case, canonical, max(q))
            agree += score.root_action == m.actions[q.index(max(q))]
            scale = (max(m.utility)-min(m.utility))*sum(m.discount**d for d in range(m.episode_horizon))
            regrets.append(score.bayes_regret/scale)
    result = dict(cases=len(cases), planner_slots=len(cases)*len(benchmark_planners()), actions=actions,
                  positive=int(positive), nonpositive=int(len(cases)-positive), independent_proxies=proxy_cases,
                  max_ig_error=max(proxy_ig_errors), max_evsi=max(proxy_evsi), maintenance=len(regrets),
                  maintenance_agree=int(agree), mean_normalized_regret=sum(regrets)/len(regrets), example=example)
    print(json.dumps(result, indent=2))
    assert result['positive'] == 248 and result['maintenance_agree'] == 15
    assert result['max_ig_error'] < 1e-12 and result['max_evsi'] < 1e-12


if __name__ == '__main__':
    main()
