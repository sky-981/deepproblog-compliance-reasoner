# ProbLog and DeepProbLog Learning Notes

These notes summarize the concepts verified during Phase 0. They are written in
plain language so the implementation choices can be explained in an interview.

## Fact, rule, query, and probabilistic fact

A fact is a statement the program accepts as true:

```prolog
parent(tom, bob).
```

A rule derives a new statement when every condition in its body succeeds:

```prolog
grandparent(X, Y) :- parent(X, Z), parent(Z, Y).
```

A query asks ProbLog for the probability of a statement:

```prolog
query(grandparent(tom, ann)).
```

A probabilistic fact represents an uncertain independent choice:

```prolog
0.6::rain.
```

ProbLog returns a probability for every query. A deterministic result is still
printed as `1` or `0`, not as `true` or `false`.

## AND, OR, and shared facts

Conditions in one rule body form an AND:

```prolog
wet_grass :- rain, sprinkler.
```

With independent facts `rain = 0.6` and `sprinkler = 0.3`, the probability is
`0.6 * 0.3 = 0.18`.

Multiple rules with the same head form alternative proofs, similar to OR:

```prolog
wet_grass :- rain.
wet_grass :- sprinkler.
```

The probability is `1 - (1 - 0.6) * (1 - 0.3) = 0.72`.

ProbLog does not blindly multiply every occurrence. If two proofs reuse the
same probabilistic fact, that fact is the same random variable in both proofs.
Knowledge compilation preserves this dependency and avoids double counting.

## Negation as failure

The operator `\+ goal` means that `goal` cannot be proven from the current
program. It is a closed-world assumption, not classical proof that the real
world statement is false.

This matters for compliance reasoning: a missing `has_consent` fact must not be
silently treated as proof that consent was absent. The application needs an
explicit missing-information check and should abstain when required evidence is
unknown.

## Grounding

Grounding replaces variables with concrete values that are relevant to a query.
For example, a rule containing `parent(X, Z)` becomes concrete instances such as
`parent(tom, bob)`.

Grounding can grow quickly when a program has many variables, facts, and
possible combinations. The compliance rulebook therefore needs a small domain,
bounded predicates, input limits, and timeouts.

## Knowledge compilation

ProbLog can turn the grounded logical program into an arithmetic circuit such
as an SDD. The circuit captures alternative proofs, shared facts, conjunctions,
and negations. Evaluating that circuit gives the exact query probability for
the encoded probabilistic model.

The result is exact relative to the supplied facts, rules, probabilities, and
model assumptions. It is not a guarantee that the rules perfectly represent
GDPR or that extracted input facts are correct.

## Neural predicate

DeepProbLog lets a neural network provide the probabilities of a logical
predicate. The MNIST experiment used:

```prolog
nn(mnist_net, [X], Y, [0,1,2,3,4,5,6,7,8,9]) :: digit(X, Y).
```

`mnist_net` receives image `X` and returns a probability distribution over the
ten possible values of `Y`. The logic program then uses `digit/2` like another
probabilistic predicate.

## Gradient flow through logic

The MNIST addition rule was:

```prolog
addition(X, Y, Z) :- digit(X, X2), digit(Y, Y2), Z is X2 + Y2.
```

The forward pass works as follows:

1. The neural network predicts probabilities for both digits.
2. ProbLog combines those probabilities through the addition rule.
3. DeepProbLog compares the final sum probability with the known sum.
4. The loss gradient flows backward through the arithmetic circuit.
5. PyTorch updates the neural network weights.

The logic remains discrete in meaning, while its probability calculation is
differentiable with respect to the neural outputs.

## Weak supervision in MNIST addition

The network is not given the individual digit labels during training. It only
receives the final sum. Many digit pairs can explain one sum, so the logic
constrains which combinations are possible and the network learns from that
indirect signal.

The bounded Phase 0 experiment used 200 training pairs, 200 test pairs, one
epoch, and exact inference. It reached 14.5% addition accuracy with seed 0. This
is evidence that the complete learning-through-logic path runs locally, not a
claim of production model quality.

## Connection to the compliance project

The later research slice will use the same pattern for one bounded predicate,
such as consent detection:

```prolog
nn(consent_net, [Span], C, [yes,no]) :: consent(Span, C).
```

The network will predict whether a short text span expresses consent, while the
logic program will connect that prediction to a final compliance outcome. The
research question is whether final verdict labels can supervise this intermediate
predicate without direct consent labels.
