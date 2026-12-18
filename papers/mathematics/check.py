"""Exact checks for stationary profiles, asymmetric flow and critical repair."""
import sympy as s


def zero(x):
    assert s.simplify(x) == 0, x


def check_asymmetric_flow():
    # Obtain the stationary law independently from the four microscopic rows.
    # Cases distinguish the product obstruction from spectral matching alone.
    cases = (
        (4, 1, 6, 1, s.Rational(3, 2), 4, True),
        (1, 4, s.Rational(3, 2), 4, 6, 1, True),
        (3, 2, 6, 1, s.Rational(3, 2), 4, False),
        (4, 1, 6, 1, 2, 4, False),
        (2, 3, 1, 4, 1, 4, True),
        (2, 2, 1, 4, 4, 1, True),
    )
    for m, n, p0, q0, p1, q1, expected in cases:
        Q = s.Matrix([[-m-p0, p0, m, 0], [q0, -m-q0, 0, m],
                      [n, 0, -n-p1, p1], [0, n, q1, -n-q1]])
        mu, = Q.T.nullspace()
        k0, k1 = q0*mu[1]/mu[0], q1*mu[3]/mu[2]
        l0, l1 = p0*mu[0]/mu[1], p1*mu[2]/mu[3]
        assert (k0 == k1 and l0 == l1) == expected
        P, S = p0*q0, q0+q1
        N = m*q0+n*q1-q0*q1+P
        criterion = ((p0, q0) == (p1, q1) or
                     (P == p1*q1 and N*((m+n)*S-N) == P*S*S))
        assert criterion == expected
        if expected:
            # Synthesis from the positive upstream link recovers chosen rates.
            assert (k0*mu[0]/mu[1], l0*mu[1]/mu[0]) == (q0, p0)
            assert (k0*mu[2]/mu[3], l0*mu[3]/mu[2]) == (q1, p1)


def main():
    check_asymmetric_flow()
    # Example in supplement: three boundary states on a directed cycle.
    R = s.Matrix([[3, 1], [2, 2], [1, 3]]) / 4
    assert R.rank() == 2
    for b in range(3):
        prev = (b-1) % 3
        p, q = R[b, 1], R[prev, 1]
        up, down = p + (p-q)/4, 1-p-(p-q)/4
        # Total internal flip intensity four; its equilibrium offsets inflow.
        assert up > 0 and down > 0 and R[prev, :] != R[b, :]
        L = 4*s.Matrix([[-up, up], [down, -down]])
        assert R[b, :]*L + R[prev, :] - R[b, :] == s.zeros(1,2)
    # Nonconservative reversal of a single boundary block, matched binary case.
    mu = s.diag(s.Rational(1,3), s.Rational(1,6))
    K = s.Matrix([[-1,1],[4,-4]])
    naive = mu.inv()*K.T*mu
    assert naive*s.ones(2,1) == s.Matrix([1,-2])
    # Filter: no-jump drift and Bayes jump give the innovation energy identity.
    a, th, m, k = s.symbols('a theta m kappa', real=True)
    rate = a + th*m
    post = (a*m+th)/rate
    drift = -k*m-th*(1-m**2)
    zero(2*m*drift+rate*(post**2-m**2)+2*k*m**2-th**2*(1-m**2)**2/rate)
    x, eta, t = s.symbols('x eta t', positive=True)
    crit = x/(1+eta*x*t)
    zero(s.diff(crit,t) + eta*crit**2)
    zero(s.integrate(crit**2, (t,0,s.oo)) - x/eta)
    print('Exact checks passed: 6 asymmetric upstream generators; local profile rank and balance (3 rows); reverse row sums (1,-2); innovation energy; critical ODE and quartic tail.')

if __name__ == '__main__':
    main()
