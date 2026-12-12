# Counting Accuracy Framework

> Part of my [portfolio](https://github.com/Spendry/portfolio).

A probabilistic framework for a plain operations problem: when a person counts a large number of items by hand, in stacks of some size, how accurate is the count, what does a wrong count cost in rework, and how long does the whole thing take? The framework answers all three, and its point is that they disagree.

The technical write-up is **[grouped-counting-error-model.md](grouped-counting-error-model.md)** (the document's original name). It runs in three parts:

- **Part I, error probability.** Per-increment error grows with cognitive load as stacks get larger, and every stack boundary catches errors before they reach the final tally. This gives the probability of at least one surviving error, and an optimal stack size that balances boundary protection against tally overhead.
- **Part II, rework cost.** A wrong count costs labor, not a pass/fail flag. Treating a tolerance band as a locality mechanism, a breach recounts one stack rather than the whole population, so rework scales with stack size, not total size. This shifts the optimal stack size.
- **Part III, throughput time.** Charging for the count itself (per-item time plus per-boundary overhead) and adding rework time gives total throughput, and a third optimal stack size.

The result the three parts build toward: for one representative task, the error-probability optimum lands near a stack of 10, the rework optimum near 2, and the throughput optimum near 90. Same task, three targets, three answers, and a floor supervisor schedules against the third.

It is deliberately generic. Every parameter is a knob you calibrate against your own counting trial; the framework carries no operational data and predicts nothing absolute until you measure your own baseline rate, load penalty, and per-item time. Used as intended, it compares configurations against each other and names which stack size wins for which goal.

## Run the optimizer

[counting_optimizer.py](counting_optimizer.py) implements all three cost functions and finds the optimal stack size for each. Dependency-free:

```
python counting_optimizer.py
```

On the paper's representative task it reproduces the error-probability optimum (n = 10) and the throughput optimum (n = 87, the paper's "~90"). The rework optimum lands in a flat valley at the smallest stacks, where the paper's "~2" and the scan's "1" differ by two thousandths of an item, so the calculator prints the valley rather than pretending the minimum is sharp. Point it at your own N, tolerance, and timing to get the three answers for your task.

## Credit and license

S. Pendry, developed with Claude (Anthropic). Text under [CC BY 4.0](LICENSE-TEXT), code under [Apache 2.0](LICENSE).
