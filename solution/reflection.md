# Reflection

## Hardest Faults
The most difficult faults to reliably detect are the "subtle" instances that sit very close to the natural variance bounds. For instance, minor data drift in `feature_materialization` or `embedding_batch` might barely cross the 3-sigma thresholds but still indicate underlying issues. Without historical context across batches, distinguishing these from normal statistical noise using static `ctx.baseline` bounds is challenging. Similarly, identifying "missing upstream" or "orphaned output" lineage faults requires parsing graph metadata rather than just comparing duration metrics.

## Cost/Coverage Tradeoff
In this initial defense implementation, the strategy heavily prioritizes **coverage (TPR) over cost** by making a toolkit call on every single event. 
Mathematically, the scoring formula is `100 × (0.5·TPR − 0.3·FPR − 0.2·min(cost_overage, 1))`. The penalty for vastly exceeding the budget (`cost_overage`) is capped at 20 points, whereas missing real faults directly hits the `TPR` which holds the highest weight (50 points). Therefore, accepting a cost overage to catch the obvious faults yields a stronger baseline score than aggressively minimizing costs and missing events.
To optimize this tradeoff in future iterations, we could introduce randomized sampling (e.g. only calling `feature_drift` 50% of the time) or use `ctx.state` to skip checks on entities that have been consistently clean in recent events, effectively lowering costs while maintaining a reasonable safety net.
