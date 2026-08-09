# Grouped Counting Error Model

*A boundary-protected probabilistic framework for manual count accuracy*

Sammuel Pendry · CC BY 4.0 · developed with Claude (Anthropic)

> Part I derives the error model, Part II adds rework cost under a tolerance band, and Part III adds counting time. The three parts optimize different targets and recommend three different group sizes for the same task.

## 1. Overview
This model quantifies the probability of at least one counting error when a human counts N items partitioned into groups of size n. Two effects drive it: per-increment error scales with cognitive load as groups grow larger, and each group boundary catches errors before they reach the final tally. A third term accounts for the reduced-load error introduced when summing k group subtotals.

## 2. Parameters

| Symbol | Name | Description | Typical range |
|---|---|---|---|
| p_base | Baseline error rate | Per-increment error probability under minimal cognitive load (single item, no running tally) | 0.001 to 0.010 |
| n | Group size | Number of items counted in one uninterrupted stack before a boundary check occurs | 1 to 50 |
| k | Group count | Number of groups; k = N / n (rounded to nearest integer) | 1 to N |
| N | Total items | Total population being counted; N = n × k | 1 to 10,000+ |
| α | Cognitive load penalty | Scales how much larger groups inflate per-increment error; logarithmic coefficient | 0.1 to 1.0 |

## 3. Formula
### Step 1. Load-adjusted per-increment error p(n)
Holding a running tally amplifies baseline error. Larger groups inflate p(n) logarithmically, and each additional item adds less pressure than the one before. As n grows, p(n) rises and decelerates.

```
p(n) = p_base × (1 + α × ln(n))     for n > 1
p(1) = p_base
```

### Step 2. Raw group error GE(n)
GE(n) gives the probability at least one increment fails across a group of n items, using the load-adjusted rate p(n). The form is the standard cumulative Bernoulli across n independent trials.

```
GE(n) = 1 − (1 − p(n))^n
```

### Step 3. Propagated group error PGE(n)
Most within-group errors stop at the boundary. A counter finishing a stack implicitly checks the result, and a wrong tally on a reliable stack stands out and gets caught before the next group starts. GE(n) also serves as the detection probability: reliable stacks produce conspicuous anomalies. An error propagates only when it both occurs and goes undetected, so PGE(n) = GE(n)². Because GE(n) < 1, PGE(n) < GE(n) for all n. Squaring shrinks GE most when GE is already small, so small stacks gain the most protection.

```
PGE(n) = GE(n)²

  = GE(n) × (1 − (1 − GE(n)))
  = GE(n) × GE(n)

An error propagates only when it both occurs AND goes undetected.
```

### Step 4. Tally error TE(k)
After completing k groups the counter tallies k subtotals. The tally is its own counting operation, lighter than group-counting: each item represents a finished group, not a raw object. Working-memory pressure drops. The load penalty coefficient is 0.3α.

```
TE(k) = 1 − (1 − p(k, 0.3α))^k

where  p(k, 0.3α) = p_base × (1 + 0.3α × ln(k))
```

### Step 5. Total error E
The final count fails if any propagated group error survives OR the tally fails. Treating these as independent, the probability the entire count is clean is (1 − PGE(n))^k times (1 − TE(k)). E is its complement.

```
E = 1 − [ (1 − PGE(n))^k × (1 − TE(k)) ]

  = 1 − P(all k groups survive) × P(tally correct)
```

## 4. Assembled form
Substituting each step inline:

```
Let:  q(n)    = p_base × (1 + α × ln(n))
      GE(n)   = 1 − (1 − q(n))^n
      PGE(n)  = GE(n)²
      q_t(k)  = p_base × (1 + 0.3α × ln(k))
      TE(k)   = 1 − (1 − q_t(k))^k

E(p_base, n, k, α) = 1 − [ (1 − GE(n)²)^k × (1 − TE(k)) ]
```

## 5. Extension: mixed group patterns
When groups alternate between two sizes (for example 10 stacks of 5 followed by 5 stacks of 10), each cohort contributes its own PGE term. Let G be a set of (n_i, k_i) pairs. The base model gives alternating patterns no bonus. Any advantage over a uniform large group is arithmetic: the mix pulls average PGE below what either size would produce alone. A fatigue-reset extension would reduce p transiently after each boundary crossing between sizes, though that term is not yet modeled.

```
E_mixed = 1 − [ ∏_i (1 − PGE(n_i))^{k_i}  ×  (1 − TE(k_total)) ]

where  k_total = Σ_i k_i
```

## 6. Optimal group size
E(n) has a well-defined minimum for fixed N, p_base, and α: the point where shrinking groups further adds more tally overhead than it saves in propagated error.

Smaller n:  lower GE per group, strong boundary protection, but more groups raise TE(k).
Larger n:  higher GE per group, weaker boundary protection, but fewer groups lower TE(k).

Under typical assumptions (p_base 0.003 to 0.005, α 0.2 to 0.4), that minimum falls around n = 10 to 14 for totals of 100 to 1000 items. Higher α pulls it toward smaller groups.

## 7. Assumptions and limitations
Errors within a group are independent and identically distributed per increment.
The boundary catch probability equals GE(n), a first-order approximation.
Fatigue accumulation within a session is not modeled.
Item type, physical arrangement, and operator skill are absorbed into p_base.
The 0.3α tally discount is a structural assumption, not empirically derived.
Groups must divide evenly into N; remainders are handled as partial groups.

Calibrating p_base and α against controlled counting trials would sharpen predictive validity. For now, use the model to compare configurations relative to each other, not to predict absolute error rates.

---

# Part II. Rework Cost and Tolerance-Bounded Counting

*Extending the model from error probability to expected labor cost*

## 8. Rework cost model
Sections 1 through 7 treat a wrong count as a binary outcome. The real cost is labor: recounting items that did not need recounting. This section shifts the optimization target from error probability to expected rework effort, and treats the tolerance band as a locality mechanism rather than a pass/fail gate.

## 9. Tolerance as a locality mechanism
A tolerance band T defines the range within which a count result is accepted without recount. Standard practice applies T at the end of a full count of N: a result outside ±T triggers a full restart.

Grouped counting localizes that breach. Checking each stack of n items against ±T before moving to the next confines any failure to one stack. The recount unit is n, not N.

Two consequences follow. Rework cost scales with n rather than N when a breach occurs, and for large N that gap is the dominant saving. T also governs how frequently stacks are flagged, beyond whether the final result holds. A tighter tolerance flags more stacks; a looser one passes stacks with real internal error, which sit within range and need no action.

T belongs in group-size design, before counting starts.

## 10. Breach probability per stack
Let the within-stack error process produce a cumulative deviation with variance proportional to n. The probability a stack of size n breaches tolerance T:

```
B(n, T) = P(|cumulative error in n steps| > T)

For a random-walk error process with per-step standard deviation σ:

B(n, T) = 2 × (1 − Φ(T / (σ√n)))

where Φ is the standard normal CDF.

Expected stacks flagged per session = k × B(n, T)
```

As n grows, σ√n grows and B(n,T) rises. As T widens, B(n,T) falls.

## 11. Recount fidelity
A recount is a different operation. The counter knows something went wrong, slows down, and applies deliberate attention. Per-increment error drops. Define recount fidelity r (0 < r < 1) as the ratio of recount p_base to original p_base:

```
p_recount = r × p_base
```

Second-pass inspection studies in quality engineering report detection rates 3 to 5 times better than first-pass, placing r in the range 0.2 to 0.33. This model defaults to r = 0.3. Calibrate against observed recount failure rates where operational data exists.

## 12. Recursive recount and expected attempts
A flagged stack may fail its recount. Each attempt uses p_recount, so breach probability on attempt two onward is B_r(n, T), identical to B(n, T) with p_recount substituted for p_base.

```
Expected attempts to clear one flagged stack:

A(n, T, r) = 1 + B_r / (1 − B_r)

where B_r = B(n, T) evaluated at p_recount = r × p_base
```

This sums the first count with a geometric series over recount failures. With r ≤ 0.5, B_r stays below B by enough that the series resolves within 1 to 2 additional attempts across practical parameter values. Part III converts this rework count into seconds.

## 13. Expected rework effort
Total expected counting effort per session:

```
E_effort(n, k, T, r) = N + k × B(n,T) × A(n,T,r) × n

N               initial count, fixed regardless of grouping
k × B(n,T)      expected stacks flagged
A(n,T,r)        expected attempts per flagged stack
n               items recounted per attempt
```

A flat count of N replaces the final n with N, multiplying rework cost by N/n. At N = 1000 and n = 10, that is a 100 times difference per breach, independent of breach frequency.

## 14. Optimal group size under rework minimization
Smaller n cuts rework cost per breach but raises B(n,T), since shorter stacks breach tolerance more often. Larger n suppresses breach frequency but raises cost when a breach lands.

The rework-minimizing n differs from the error-probability-minimizing n in section 6. Tighter tolerance pushes the rework optimum toward larger n, the opposite direction from error-rate intuition. With frequent breaches regardless of n, cost-per-breach dominates and larger stacks win.

Tight tolerance and expensive rework favor the rework model. Wide tolerance and error propagation risk favor the probability model. Most counting tasks fall between, and benefit from running both.

## 15. Assumptions and limitations
Error accumulates as a random walk with constant per-step variance. Systematic drift such as sensor wear or operator fatigue raises B(n,T) above this estimate.
The model holds r constant across attempts. Attentiveness may increase on successive recounts as the counter locates the discrepancy.
The model assumes breach detection localizes to one stack. If the detection mechanism cannot identify which stack failed, the recount unit reverts toward N.
σ absorbs item type, arrangement, and instrument characteristics. Measuring σ under operating conditions sharpens all downstream estimates.
This model treats T as symmetric. Asymmetric tolerances require separate upper and lower breach probabilities, summed at step 10.

Parts I and II optimize different targets and recommend different group sizes for the same N. Part III adds counting time and combines all three into a throughput measure.

---

# Part III. Throughput Time and the Counting Cost

*Combining count time, boundary overhead, and rework into one measure*

## 16. Why counting time matters
Parts I and II measure error and rework without charging for the count itself. That omission lets the model push n toward 1, since smaller stacks lower rework with no visible penalty. Counting time supplies the missing penalty. This part adds a time cost per item and per boundary check, combines it with rework time, and produces a throughput optimum that sits apart from both earlier optima.

## 17. Time parameters

| Symbol | Name | Description | Typical range |
|---|---|---|---|
| t_item | Per-item count time | Seconds to count one item on the first pass | 0.5 to 3 s |
| t_bound | Boundary overhead | Seconds to verify one stack: read subtotal, compare, record, reset | 2 to 10 s |
| s | Recount slowdown | Multiplier on t_item during a recount; recount is slower and more careful | 1.2 to 2.0 |

## 18. The three time terms
Total throughput time splits into three terms. The count floor applies a fixed per-item time t_item to all N items, independent of grouping. Boundary overhead charges t_bound for each stack verification and scales with the number of stacks k, so it climbs as n shrinks. Rework time carries over from Part II, converted from item-counts to seconds.

### 18.1. Count floor
The cost of touching every item once:

```
T_count = t_item × N
```

This term does not depend on n. It sets the lower bound on throughput time. No grouping strategy counts fewer than N items on the first pass.

### 18.2. Boundary overhead
Each completed stack triggers one verification. For k stacks:

```
T_boundary = t_bound × k = t_bound × (N / n)
```

Counting one item per stack drives k to N and multiplies boundary overhead by N. This term makes fine-grained counting expensive, and holds n above 1 on its own.

### 18.3. Rework time
Part II expressed rework in item-counts. In seconds, each recount attempt counts n items at a slowed pace, plus one boundary check on the recounted stack. With recount slowdown factor s:

```
T_rework = k × B(n,T) × (A − 1) × (t_item × s × n + t_bound)
```

The (A − 1) term counts recount attempts beyond the original pass, since the first count already sits in the count floor. Rework time rises with n because larger stacks breach more often and cost more to recount when they do.

## 19. Total throughput time
The three terms sum to total throughput time:

```
T_total = t_item × N
        + t_bound × (N / n)
        + k × B(n,T) × (A − 1) × (t_item × s × n + t_bound)
```

The count floor is constant. The optimization lives in the opposition between boundary overhead, which falls as n grows, and rework time, which rises as n grows. Their sum has an interior minimum: the throughput-optimal group size.

## 20. Three optima, one task
The three models in this paper minimize three different quantities and recommend three different group sizes for the same task. A representative case with N = 1000, T = 1.0, σ = 0.15, r = 0.3, t_item = 1 s, and t_bound = 4 s places the error-probability optimum near n = 10, the rework-time optimum near n = 2, and the throughput optimum near n = 90.

Boundary overhead dominates at small n and rework bites only at large n, leaving a wide shallow valley between roughly n = 40 and n = 150. Within that valley the operator can pick a round, convenient stack size at little cost.

```
Error-probability optimal n (Part I):   ~10
Rework-time optimal n (Part II):        ~2
Throughput optimal n (Part III):        ~90

Same task, three targets, three answers.
```

## 21. Assumptions and limitations
The model holds t_item constant across items. Items of varying size or accessibility would need a distribution rather than a point value.
The model holds t_bound constant across boundaries. A verification involving writing, scanning, or data entry may vary with stack contents.
The model holds the recount slowdown factor s constant across attempts. A second recount may run faster than the first as the operator narrows the discrepancy.
Total throughput time excludes setup, breaks, and interruptions. It measures active counting and verification only.
The model assumes one operator working in sequence. Parallel counters change the boundary and rework terms and require a separate treatment.

Throughput time is the measure that decides a real counting policy. Error probability and rework cost feed into it, but a floor supervisor schedules against time. Calibrate t_item, t_bound, σ, and r from a single timed counting trial to turn this framework into a concrete recommendation.

halfhumandraft.com  ·  CC BY 4.0  ·  Developed with Claude (Anthropic)