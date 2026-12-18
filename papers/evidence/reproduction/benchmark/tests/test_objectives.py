import numpy as np
import pytest

from efe_bench.objectives import efe_components, preference_distribution
from efe_bench.scenarios import costly_inspection, proxy_information


def test_equivalent_efe_decompositions_agree_with_zero_probabilities() -> None:
    for model in (costly_inspection(1.0, 0.0, prior_left=1.0), proxy_information(2)):
        for action in range(len(model.actions)):
            components = efe_components(model, model.initial_belief, action)
            assert components.efe == pytest.approx(
                components.cross_entropy - components.information_gain, abs=1e-10
            )
            assert np.isfinite(components.efe)
        assert np.all(preference_distribution(model) > 0.0)
