# Carbon pilot bridge assays: buy the comparison, not another headline result

**Question.** Two carbon-removal routes were tested on different batches or soil lots. With one assay left, should we retest the apparent winner, or rerun a *reference* route on a lot already used by the competitor?

**Synthetic result.** Ignoring the numerical results so far, retesting route A looks better: its worst-case remaining contrast interval is 7 units wide versus 8 for the reference. But the pilot has already run two reference assays on lot 1. The overlap of their hard intervals is narrow. After conditioning on that overlap, the best next move flips: use the reference on lot 2, guaranteeing width at most **6.2** versus **7** for retesting A on the same lot. Testing A on a brand-new lot would guarantee no narrowing at all. If the new reference reading is 15, the exact A-minus-B interval is **[2, 8.2]**, versus **[−7, 17.2]** before the test.

| Next assay | Worst width before reading any centers | Worst width given these old readings |
|---|---:|---:|
| Route A on lot 2, radius 2.5 | **7** | 7 |
| Reference R on lot 2, radius 1 | 8 | **6.2** |
| Route A on a new unlinked lot, radius 1 | 26 | 24.2 (unchanged) |

All numbers are synthetic, in the same response units. The possible use is to choose the next aliquot to assay in a pilot, not to certify real carbon removal or compare real materials.

## The prior assays

| Route | Lot | Reading | Hard error radius |
|---|---|---:|---:|
| A | 1 | 44 | 1 |
| Reference R | 1 | 35 | 1 |
| Reference R | 1 | 36.8 | 1 |
| B | 2 | 18 | 1 |
| B | 3 | 8 | 1 |
| Reference R | 3 | 5 | 10 |

The two existing reference readings on lot 1 have a joint feasible interval of [35.8, 36]. This is not an assumed replication gain: identical reports would not shrink the individual bound at all. A fresh same-lot reference creates a well-measured path from B through R to A.

## Model and sharp bounds

A pilot assay of route r on lot b measures θ_r + α_b up to a hard additive error: the interval [y−e, y+e] contains this quantity. The route effects θ are comparable only under a common, additive lot model. Any known bound on route-by-lot deviations can be included in e conservatively, but the code does not infer that bound. There is no statistical averaging or independence assumption, and these bounds are not confidence intervals.

Put potential p_r=θ_r on the route node and p_b=−α_b on the lot node. Encode the interval with directed weights b→r = y+e and r→b = −y+e; every edge i→j with weight w imposes p_j−p_i≤w. A negative directed cycle means no potentials exist. Conversely, distances from an auxiliary zero-weight source to every node give a feasible assignment when there are no negative cycles (the edge inequalities are the triangle inequalities).

For a contrast p_t−p_s, where t is the target route and s the comparison route, let D denote historical shortest path weights. The sharp interval is

    [−D(t,s), D(s,t)].

The path inequalities give validity. In the connected component of s and t, setting p_i=D(s,i) attains the upper endpoint, and using D(t,i) instead attains the lower endpoint. Use independent feasible potentials in other components. Disconnected route components have free relative translations and neither endpoint is finite. This also explains why a lone assay on a brand-new lot cannot narrow an existing contrast.

## How to choose the next assay before seeing it

A candidate measures p_v−p_u, with v the route node, u the batch node, radius e, and as-yet unknown reading z. The possible z are precisely

    −D(v,u)−e ≤ z ≤ D(u,v)+e,

using infinite endpoints if the nodes are unrelated. When z is feasible, the new distances satisfy

    D'(i,j) = min(
      D(i,j),
      D(i,u) + z + e + D(v,j),
      D(i,v) − z + e + D(u,j)
    ).

Any feasible shortest path can be chosen simple, so it uses at most one direction of the new assay edge; the expression also gives valid walks, proving equality. The new width is D'(s,t)+D'(t,s). It is the minimum of at most nine affine functions of z. Maximizing across the feasible reading interval is exact by checking finite endpoints and intersections, with straight-line tail checks for unbounded domains. The code returns a compatible worst-case reading as a witness whenever the width is finite.

If no numerical centers at all are known yet, put each assay radius on an undirected edge. The worst-case width is twice the shortest-path radius including the new candidate. For an upper bound, sum signed readings along that path and add their radii. For attainment, set all reports to zero; both positive and negative distance potentials are feasible and attain the two endpoints. The resulting design can differ from the conditional design above, as the example shows.

This ranks one next assay for one predeclared comparison by worst-case interval width, not probability of success or guaranteed separation from zero. Unequal assay costs, adaptive multi-stage purchases, cross-lot interactions, censored readings and probabilistic uncertainty require additional modeling. Exact rational arithmetic and all-pairs closure make this a small-pilot tool, not a production-scale optimizer.

## Reproduce and falsify

    python3 bridge.py
    python3 -m unittest -v

Python 3.10+, standard library only. Six tests include 200 seeded pilot graphs and re-check predicted worst readings against full graph recomputation.

**Proposed validation:** Reserve paired aliquots in a randomized blocked bench trial. Estimate or justify conservative assay and treatment-by-lot error bounds independently, and predeclare the contrast and candidate assay menu. Mask the bridge assay to select a design from historical data, then check its interval against held-out paired results. If the contrast fails consistency or systematically varies by lot, do not pool those routes under this additive model. Reference aliquots must still represent the same batch and assay conditions, including storage or aging effects. A convincing carbon-removal claim still needs appropriate system boundaries, controls, carbon fate, and lifecycle accounting.

**Prior art:** [NIST's randomized block design handbook](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm) explains why comparisons within a block help handle nuisance variation. A [primary enhanced-weathering field study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10907306/) illustrates actual blocked treatment/control measurements; it does not validate this synthetic example. The contribution here is the deterministic one-assay selection rule for partially overlapping carbon-pilot campaigns, not the invention of blocking or shortest paths.
