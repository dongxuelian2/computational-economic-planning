#!/usr/bin/env python3
"""Exact rational checks for cost separation and order-constrained decisions.

Run: python3 check_aci_cost_order.py (standard library only).
All values use h=eta=1; continuous decision optima can be found on integer
knots because the Bellman objectives are convex piecewise affine with integer
breakpoints. The common-target and ordered-pair problems likewise have integer
vertices after splitting at the knots. This is a finite parameter check,
not a replacement for the analytic proofs.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product


def thresholds(p):
    u, c = 1-p, 3-3*p+p*p
    return (u*c/(p*(5-3*p+p*p)), u*c/(p*(4-2*p+p*p)),
            u*(3-p)/(3*p), (3-p-p*p)/(2*p*p),
            (3-2*p+p*p-p**3)/(p*p*(1+p)), (3-p+p*p-p**3)/p**3)


def objectives(p, r, q):
    """Backward recursion, enumerating feasible integer orders directly."""
    @lru_cache(None)
    def j(t, y):
        result = F(0)
        for d, w in ((0, 1-p), (2, p)):
            x = y-d
            loss = max(x, 0)+r*max(-x, 0)
            if t < 2:
                loss += min(j(t+1, x+z) for z in range(q[t]+1))
            result += w*loss
        return result
    return tuple(j(0, y) for y in range(5))


def check(p, r, theta_values):
    t1,t2,t3,t4,t5,t6 = thresholds(p)
    u,c = 1-p,3-3*p+p*p
    e,l = objectives(p,r,(0,2)), objectives(p,r,(1,1))
    ce,cl = min(e),min(l)
    se,sl = e.index(ce),l.index(cl)
    re,rl = [v-ce for v in e],[v-cl for v in l]
    reversal = t1<r<t2 or t4<r<t5
    strict = reversal or t2<r<t3 or t5<r<t6
    if t1<r<t2:
        assert ce-cl == p*u*c/(5-3*p+p*p)+p*(5-2*p+p*p)*(r-t1)
        assert ce>cl and (se,sl)==(0,1)
    if t4<r<t5:
        assert ce-cl == p*c/2+p*p*(2+p)*(r-t4)
        assert ce>cl and (se,sl)==(2,3)
    for theta in theta_values:
        I=min(theta*re[y]+(1-theta)*rl[y] for y in range(5))
        K=min(theta*re[y]+(1-theta)*rl[z] for y,z in product(range(5),repeat=2) if y>=z)
        assert K==(I if reversal else 0)
        if strict:
            lo,hi=sorted((se,sl))
            assert hi-lo==1
            ae,al=e[hi]-e[lo],l[hi]-l[lo]
            assert I==min(theta*abs(ae),(1-theta)*abs(al))>0
        else:
            assert I==0
    return ce,cl


def main():
    count=0
    priors=tuple(F(i,10) for i in range(1,10))
    for p in sorted({F(i,20) for i in range(1,20)}|{F(1,100),F(99,100)}):
        cuts=sorted({F(0),*thresholds(p),(1-p)/p,(1-p)*(2-p)/(p*(3-p)),2/p**2-1})
        ratios=set(cuts[1:])|{cuts[-1]*2}
        for a,b in zip(cuts,cuts[1:]):
            ratios.update(a+(b-a)*F(i,8) for i in range(1,8))
        for r in sorted(ratios):
            check(p,r,priors)
            count+=1
    p=F(1,2)
    for r,expected in ((F(1,2),(F(9,4),F(33,16))), (F(5),(F(6),F(21,4))),
                       (F(7,10),(F(21,8),F(203,80))), (F(4,5),(F(11,4),F(111,40)))):
        assert check(p,r,priors)==expected
    print(f'PASS: {count} parameter pairs, {count*len(priors)} prior-weighted ordered-pair and common-target checks; 4 exact cost examples.')

if __name__=='__main__':
    main()
