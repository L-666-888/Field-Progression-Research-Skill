[Back to overview](README.md) · [Previous: the recipe leaves the lab](05-the-recipe-leaves-the-lab.md)

# Era 6: The judge becomes a program

Replace the model of a person with something executable. On mathematics you can check the answer; on code you can run the tests. A verifier costs nothing to call and cannot be charmed by a longer answer, which made reinforcement learning cheap enough to run for ten thousand steps and produced models that reason for tens of thousands of tokens before replying. It also produced the sharpest argument in this history about whether any of that training adds capability at all.

**Words used throughout this page**

- **Verifier**: a program that checks whether an answer is correct. A string match against a known answer, or a test suite run against generated code.
- **RLVR**: reinforcement learning with verifiable rewards. The standard preference pipeline with the learned reward model replaced by such a program.
- **Outcome supervision**: reward only the final answer. **Process supervision**: reward each reasoning step.
- **pass@1**: the chance a single sample is correct. In this literature it is almost always a mean over many samples, not one greedy decode.
- **pass@k**: the chance at least one of k samples is correct. At large k it measures whether the model can produce a correct answer at all.
- **maj@k, or majority voting**: sample k times and take the most common final answer. More expensive than pass@1 and not comparable to it.
- **Best-of-N reranking**: sample N candidates from a fixed model and let a scorer pick one. It measures the scorer, not the generator.
- **AIME**: a competition mathematics benchmark of **30 problems**. One problem is 3.33 percentage points.

Papers are ordered by first submission date.

---

## Let's verify step by step: grading the reasoning, not the answer (May 2023)

### Citation

Lightman et al., ICLR 2024 · [arXiv:2305.20050](https://arxiv.org/abs/2305.20050) · [code and data](https://github.com/openai/prm800k)

The repository is archived read-only as of May 2026. It holds the step-label dataset and the 500-problem evaluation split the rest of this era inherits.

### The question

When you train a model to grade a chain of reasoning, should you reward it only for the final answer being right, or for every intermediate step being right?

### Result

**The paper's answer:**

- **Grade every step.** Have people label each step of a solution as correct, incorrect or ambiguous, train a reward model to predict those labels, and score a whole solution as the probability that every step in it is correct.

**What the evidence showed:**

- **Process supervision solves 78.2 percent of a 500-problem mathematics split against 72.4 for outcome supervision** and 69.6 for majority voting.
- **That number is a reranking result, not a generation result.** It is best-of-1860: the generator samples 1,860 solutions per problem and the reward model picks one. The generator is never updated, and the paper says so: "We do not attempt to improve the generator with reinforcement learning."
- **The comparison is not controlled and the authors say so.** The two reward models' training sets "are not directly comparable"; the outcome-supervised set is an order of magnitude larger, and the process-supervised set was built by active learning biased toward solutions that fooled the previous model.
- **The 500-problem split exists because the other 4,500 were used in training.** It is a contamination-avoidance residual, not a convenience sample.

| 500-problem mathematics split, best-of-1860 reranking | Percent solved |
|---|---|
| **Process-supervised reward model** | **78.2** |
| Outcome-supervised reward model | 72.4 |
| Majority voting | 69.6 |

### Mechanism

#### Data

- 800,000 step-level labels across 75,000 solutions to 12,000 problems, collected through a purpose-built interface where a person marks each step positive, negative or neutral.
- The evaluation split is the 500 test problems left over after 4,500 went into the label set.

#### Setup

- All large-scale models are finetuned from one base model, whose size is not disclosed.
- 1,860 solutions generated per test problem, which is what makes the headline expensive to reproduce.
- The generator is finetuned once to emit newline-separated steps and then frozen for the whole study.

#### Method

1. **Sample many solutions per problem** from a fixed generator.
2. **For outcome supervision, label each solution by whether its final answer is right.** This is free, because the answer can be checked automatically.
3. **For process supervision, have a person label every step.** This is expensive and is the paper's actual cost.
4. **Score a full solution as the product of its per-step correctness probabilities**, so one bad step condemns the whole chain.
5. **Evaluate by best-of-N reranking**: generate N candidates, let the reward model pick, and check the picked one's final answer.

#### Metric

- **Percent of problems solved under best-of-N**, which measures the reward model with generator quality held constant. It is not accuracy on one attempt and is not comparable to a pass@1 number.
- **Majority voting** is the verifier-free control, and the fact that it reaches 69.6 tells you most of the headline is available with no reward model at all.

![Curves comparing process-supervised, outcome-supervised, and majority voting reranking as sample count grows](https://ar5iv.labs.arxiv.org/html/2305.20050/assets/large_orm_prm.png)

*Figure 3. Watch the horizontal axis. All three curves are still climbing at the right edge, so the ranking depends on how many samples you can afford.*

### Impact and innovation

- **It made the reasoning step the unit of reward**, which is the framing the process-reward literature of the following two years is built on.
- **It shipped the dataset and the 500-problem split**, and almost every mathematics number in the rest of this era is reported on that split.
- **It established best-of-N reranking as a standard evaluation**, for better and worse.

### Limitations and what could be improved

- **The headline compares a better ranker, not a better reasoner.** The generator is frozen throughout. Nothing here shows a model that reasons better; it shows a model that picks better from 1,860 tries.
- **The flagship comparison is confounded and acknowledged.** Different training set sizes, different collection procedures, and active learning on one side only. The controlled version is at small scale, and the large-scale result leans on it.
- **1,860 samples per problem is not an inference budget anyone has.** Quoting 78.2 percent without the sampling cost describes a system nobody can run.
- **Two of the three headline numbers come from a single figure.** Only the process-supervised value is independently confirmed in the text and an appendix table.
- **The approach was later abandoned by the group that most needed it.** DeepSeek reports trying process reward models and finding them unworkable at scale, for reasons given below.
- **What would improve it:** the controlled small-scale comparison rerun at full scale with matched data sizes, and the reranking result reported at sample counts a practitioner would actually use.

---

## GRPO: delete the critic (February 2024)

### Citation

Shao et al., arXiv preprint with no peer-reviewed venue · [arXiv:2402.03300](https://arxiv.org/abs/2402.03300) · [code](https://github.com/deepseek-ai/DeepSeek-Math)

The repository resolves and is not archived. It is primarily evaluation code and weights; the widely used implementations of the algorithm are third-party.

### The question

Reinforcement learning on a language model needs a second network of similar size to estimate how good each state is. That doubles the memory. Is it necessary?

### Result

**The paper's answer:**

- **No. Sample a group of answers to the same question and use the group's own mean and spread as the baseline.** The comparison you need is already sitting in the samples, so the learned value network can be deleted.

**What the evidence showed:**

- **A 7B model reaches 88.2 on grade-school math and 51.7 on competition math**, beating open models up to 72B and most closed models of the time.
- **The gain attributable to the reinforcement learning stage is much smaller than the headline.** Against the supervised checkpoint it started from, it is 5.3 points on one benchmark and 4.9 on the other. The rest came from a 120-billion-token mathematics corpus and the supervised stage.
- **The paper's own analysis says the method does not add capability**, in a passage that prefigures every 2025 critique: "RL enhances Maj@K's performance but not Pass@K... it seems that the improvement is attributed to boosting the correct response from TopK rather than the enhancement of fundamental capabilities."

| 7B model | Grade-school math | Competition math |
|---|---|---|
| Supervised starting point | 82.9 | 46.8 |
| **After the reinforcement learning stage** | **88.2** | **51.7** |
| A 72B open model | 78.9 | 35.2 |

### Mechanism

#### Data

- About 144,000 chain-of-thought questions drawn from the training splits of two mathematics benchmarks, reusing the supervised stage's questions rather than collecting new ones.

#### Setup

- The policy starts from a 7B instruction-tuned mathematics model, itself built on a code model plus 120 billion mathematics tokens.
- The reward model is a learned 7B scorer, not an executable checker, which makes this a bridge into the era rather than a full example of it.
- **64 outputs sampled per question**, batch size 1,024, with a small learning rate. The group size is the hyperparameter the method is named for.

#### Method

1. **For each question, sample a group of outputs** from the current policy.
2. **Score each output** with the reward model.
3. **Compute each output's advantage by normalizing within the group**, subtracting the group mean and dividing by the group standard deviation. This is the baseline that replaces the value network.
4. **Assign that single scalar to every token** in the output, for outcome supervision.
5. **Optimize the usual clipped objective**, with the divergence penalty moved out of the reward and into the loss, using an estimator that is always positive.

#### Metric

- **Top-1 accuracy** on the two mathematics benchmarks, with majority-vote numbers reported separately and marked as such.
- **pass@k against maj@k** is the comparison in the analysis section, and it is the more important one: the first measures whether a correct answer is reachable, the second whether it is the most likely.

### Impact and innovation

- **Removing the value network roughly halved the memory cost of reinforcement learning on a language model**, which is what made multi-thousand-step runs affordable and why this algorithm underlies essentially all open reasoning work that follows.
- **The group-relative baseline is a genuinely simpler idea than what it replaced**, and it needs no extra training.
- **Its analysis section is the origin of the era's central dispute**, published a year before the papers usually credited with it.

### Limitations and what could be improved

- **The headline number is mostly not the algorithm.** 51.7 on competition math is a pipeline result; the reinforcement learning stage contributes 4.9 of it. The abstract invites the conflation.
- **The reward model is learned, not executable**, so this paper does not itself demonstrate the era's thesis. It supplies the optimizer that made the thesis affordable.
- **No venue, and the released code is evaluation and weights.** Every widely used implementation of the algorithm is someone else's.
- **The paper undercuts its own method and moves on.** If training improves majority voting without improving reachability, what it produces is a sharper distribution over answers the model could already produce. That is a real and useful effect, and it is not what "pushing the limits of mathematical reasoning" implies.
- **What would improve it:** an ablation isolating the algorithm from the pipeline at matched compute against the value-network method it replaces, which the paper does not report.

---

## DeepSeek-R1: reasoning from outcome rewards alone (January 2025)

### Citation

DeepSeek-AI, listed as a consortium author followed by about 199 named individuals · [arXiv:2501.12948](https://arxiv.org/abs/2501.12948) · [code](https://github.com/deepseek-ai/DeepSeek-R1) · [weights](https://huggingface.co/deepseek-ai/DeepSeek-R1)

A journal version exists with a **different title**, different first-author attribution, and 194 authors, published September 2025. The arXiv record has a second version from January 2026 with a rewritten abstract. All numbers here are from arXiv v1.

### The question

Can a model learn to reason at length without ever being shown a human-written chain of thought, using only a program that checks whether its final answer is right?

### Result

**The paper's answer:**

- **Yes, and the reasoning length grows on its own.** Apply reinforcement learning directly to a base model with two rule-based rewards, one for the answer being correct and one for putting the reasoning inside the required tags. No supervised finetuning, no human reasoning demonstrations, and deliberately no neural reward model.

**What the evidence showed:**

- **The purely reinforcement-learned variant goes from 15.6 to 71.0 on competition mathematics** over training, measured as a mean over 16 samples per question, and reaches 86.7 with majority voting over 64 samples. Those are two different metrics and are constantly merged.
- **Response length grows monotonically** without being asked to, which is the paper's most striking qualitative finding.
- **The shipped model roughly matches the leading closed reasoning model**, 79.8 against 79.2 on competition mathematics, which on a 30-problem benchmark is a difference of less than one problem. It loses on three other benchmarks.
- **The paper's own table says distillation beats reinforcement learning at 32B.** Large-scale training on a 32B base for over 10,000 steps reaches 47.0; distilling a stronger model's outputs into the same base reaches **72.6**.
- **Two methods were tried and abandoned.** Process reward models proved unworkable because defining a step is hard, judging a step automatically is unreliable, and a learned step scorer "inevitably leads to reward hacking". Tree search failed because the search space of token generation is exponentially larger than in board games.

| 32B model, same base, competition mathematics pass@1 | Score |
|---|---|
| Large-scale reinforcement learning, over 10,000 steps | 47.0 |
| **Supervised distillation from a stronger model's outputs** | **72.6** |

This is the paper undercutting its own thesis in its own table, and it is the most important number in this era.

### Mechanism

#### Data

- Reinforcement learning data is mathematics, code and science questions with checkable answers. The distillation arm uses about 800,000 samples generated from an intermediate checkpoint: 600,000 reasoning and 200,000 non-reasoning.

#### Setup

- The base model is a 671-billion-parameter mixture-of-experts model with 37 billion active parameters.
- Evaluation caps generation at 32,768 tokens, at temperature 0.6.
- **The group size, learning rate and step count for the main run are not disclosed.**

#### Method

1. **Apply the group-relative algorithm directly to the base model.** No supervised stage at all in the zero variant.
2. **Reward two things only**: whether the answer is correct, checked by string match for mathematics and by a compiler and test cases for code, and whether the reasoning appears inside the required tags.
3. **For the shipped model, add a cold start.** Finetune on a few thousand long reasoning examples first, to fix the readability and language-mixing problems the pure version has.
4. **Then run reinforcement learning again**, with an added reward for language consistency.
5. **Then rejection-sample and finetune again**, then run a final reinforcement learning pass covering helpfulness and harmlessness.
6. **Separately, distill.** Take the 800,000 samples and finetune six smaller models on them with supervised learning only, no reinforcement learning stage.

#### Metric

- **pass@1, defined as the mean over 4 to 64 sampled generations at temperature 0.6**, and 16 samples for the training curve. This is not a greedy decode, and the distinction is the single most ignored footnote in the paper.
- **Majority voting over 64 samples** is a different and more expensive metric, reported separately.
- **Competition mathematics has 30 problems**, so one problem is 3.33 percentage points and the 0.6-point win over the closest comparison sits well inside one problem.

![Accuracy on competition mathematics rising over reinforcement learning steps, with a majority-voting band above it](https://arxiv.org/html/2501.12948v1/figures/plot_aime_with_maj.png)

*Figure 2. The caption is the thing to read: each point is an average over 16 samples. The upper band is majority voting and the lower line is what pass@1 means here.*

### Impact and innovation

- **It demonstrated that outcome-only, program-checked rewards can induce long-form reasoning in a base model with zero human reasoning demonstrations**, the strongest version of this era's claim.
- **It released weights for the full model and six distilled variants under a permissive license**, which is why the following eighteen months of open reasoning work exists.
- **Its negative results are unusually useful.** Publishing that process reward models and tree search both failed saved the field a great deal of duplicated effort.

### Limitations and what could be improved

- **The most cited numbers describe a model that was not shipped.** The 15.6 to 71.0 progression and the 86.7 figure belong to the pure variant, which the paper describes as having poor readability and language mixing. The shipped model needed a supervised cold start.
- **The headline win is under one problem.** 79.8 against 79.2 on a 30-problem benchmark is noise, and the same table shows losses on three other benchmarks.
- **The distillation comparison contradicts the framing.** For a 32B budget the paper's own advice is to distill, and it says so: smaller models "relying on the large-scale RL mentioned in this paper require enormous computational power and may not even achieve the performance of distillation".
- **Key hyperparameters are undisclosed**, including the step count for the main run, which makes the compute cost of the headline unknowable.
- **Reported limitations are substantial**: language mixing outside English and Chinese, sensitivity to prompts with few-shot prompting consistently degrading performance, and no meaningful improvement over the base model on software engineering because those evaluations are too slow to put in the loop.
- **What would improve it:** the reinforcement learning and distillation arms compared at matched compute rather than matched base model, which would price the tradeoff the paper's own table gestures at.

---

## Does reinforcement learning add anything? (April 2025)

### Citation

Yue et al., NeurIPS 2025, oral · [arXiv:2504.13837](https://arxiv.org/abs/2504.13837) · [code](https://github.com/LeapLabTHU/limit-of-RLVR)

The title is unchanged across versions; the abstract was materially softened. Version 1 says reinforcement learning "does not, in fact, elicit fundamentally new reasoning patterns"; the current version qualifies this to "the current training setup does not".

### The question

Reinforcement learning raises the chance a single sample is correct. Does it also let the model solve problems it could not solve at all, given enough attempts?

### Result

**The paper's answer:**

- **No, and measuring at large k shows it.** Training concentrates probability on paths the base model could already produce, which raises single-sample accuracy and prunes rare-but-correct paths. That is an efficiency gain, not a coverage gain.

**What the evidence showed:**

- **The curves cross.** On one benchmark with a 32B model, the base model solves about 9 percent more problems than the trained model at 128 samples.
- **On competition mathematics at 1,024 samples the trained model solves nothing the base model cannot**, while losing 13.3 percent of what the base model could solve.
- **The trained model's outputs already live inside the base model's distribution**, confirmed by a perplexity analysis rather than only by the coverage counts.
- **Distillation is the exception, and this is in the same paper.** A distilled model's curve is "consistently and significantly above that of the base model", because it learned patterns from a stronger teacher.
- **The paper concedes the argument is about realistic budgets.** With an astronomically large sample count, uniform random sampling would eventually stumble onto a correct chain.

| Competition mathematics, 1,024 samples | Share of problems |
|---|---|
| Both base and trained model solve | 63.3% |
| **Base solves, trained model does not** | **13.3%** |
| **Trained model solves, base does not** | **0.0%** |
| Neither solves | 23.3% |

### Mechanism

#### Data

- Mathematics, code and visual reasoning benchmarks, evaluated across several base model families. The family matters enormously, as the next paper shows.

#### Setup

- Base models spanning 7B to 32B across two major open families, plus distilled models as a contrast arm.
- Sample counts of 128, 256 or 1,024 depending on the benchmark, which is the whole point of the design.

#### Method

1. **Evaluate with pass@k rather than pass@1**, and push k until the curves stop moving.
2. **Compare the sets of problems solved**, not just the aggregate scores, so gains and losses are separated rather than netted.
3. **Check whether the trained model's outputs are inside the base model's distribution** by measuring the base model's perplexity on them.
4. **Run the same analysis on distilled models**, to see whether the ceiling is a property of post-training in general or of this kind of post-training.
5. **Compare six different algorithms** against the base model's own upper bound.

#### Metric

- **pass@k at large k** is the instrument, and the argument stands or falls on whether it measures what the paper says. It measures whether a correct path exists anywhere in the model's sampling distribution, which is coverage rather than reliability.
- The distinction from pass@1 is the conceptual heart of the critique: single-sample accuracy measures how often you get it right, large-k coverage measures whether you can get it right at all.

### Impact and innovation

- **It converted an assumption into a falsifiable claim about distribution support**, and forced the field to report pass@k at large k.
- **Its distillation finding agrees with DeepSeek's own table from the opposite direction.** Two papers on opposite sides of the argument reach the same conclusion about where capability comes from, which is the strongest signal in this history.
- **It changed what a reasoning result has to show** to be believed.

### Limitations and what could be improved

- **Answer-only coverage credits lucky guesses.** At 1,024 samples a base model can reach a right answer through broken reasoning, which inflates exactly the quantity the argument depends on. The counter-argument below is built on this.
- **The claim is "nearly a subset", not a subset.** The second benchmark in the paper's table has a nonzero cell for problems only the trained model solves.
- **The evidence is concentrated in one model family**, which is a serious problem given what the next paper found.
- **The published rebuttals are substantive and unresolved.** One group reports that prolonged training with divergence control and reset schedules does reach tasks the base model fails at any sample count; another finds support shrinkage generally outweighs expansion. The dispute is live.
- **What would improve it:** the same coverage analysis on a different base family at the same sample counts, which is the experiment that would settle whether this is a property of the method or of one pretraining corpus.

---

## Spurious rewards: what the base model brings (June 2025)

### Citation

Shao et al., preprint with no confirmed venue · [arXiv:2506.10947](https://arxiv.org/abs/2506.10947) · [code](https://github.com/ruixin31/Spurious_Rewards)

Two versions. The first offers no mechanism; the second proposes one.

### The question

If the reward carries the information, then training with a random reward should do nothing. Does it?

### Result

**The paper's answer:**

- **On one model family it does almost as much as a correct reward, and on others it does nothing.** The proposed mechanism is that the optimizer's clipping term systematically amplifies behaviors the base model already had a strong prior for, so training surfaces a pretraining artifact rather than teaching anything.

**What the evidence showed:**

- **A random reward recovers about three quarters of the gain from a correct one** on the affected family: 21.4 points against 29.1 on a mathematics benchmark with a 7B model.
- **A deliberately incorrect reward does better than random**, at 24.1 points, about 83 percent of the correct-reward gain.
- **None of this reproduces outside that family.** On two other open families, only genuine rewards help, and spurious rewards are flat or harmful. This contrast is the entire point of the paper.
- **The amplified behavior is identifiable.** The affected model writes Python and predicts its output without an interpreter, doing this in 65 percent of responses before training and up to 95.6 percent after training with a random reward.
- **Genuine rewards behave differently.** With a correct reward the frequency of that behavior rises and then declines, which is evidence that real training does something the spurious version does not.

| 7B mathematics model, gain over the untrained baseline | Points |
|---|---|
| Ground-truth reward | **29.1** |
| **Incorrect label reward** | **24.1** |
| **Random reward** | **21.4** |
| Format-only reward | 13.8 |

### Mechanism

#### Data

- Standard mathematics benchmarks, with the reward deliberately degraded through a ladder: ground truth, majority vote, format only, deliberately incorrect, and random.

#### Setup

- Two mathematics-specialized models at 1.5B and 7B as the main subjects, plus eight further models across three families as the control.
- 300 training steps throughout.

#### Method

1. **Train with each reward in the ladder** and measure how much of the correct-reward gain each recovers.
2. **Repeat on model families with different pretraining corpora**, which is the control that turns a curiosity into a finding.
3. **Identify the amplified behavior** by measuring how often the model writes code in its reasoning, before and during training.
4. **Explain the mechanism.** Unpack the optimizer's clipping term and show it preferentially amplifies tokens the base model already assigns high probability, so an uninformative reward still moves the policy toward its own priors.
5. **Test the mechanism** by disabling clipping.

#### Metric

- **Percentage-point gain on a mathematics benchmark over the untrained model.** The comparison across reward types matters more than any absolute value.
- The load-bearing measurement is not a score at all. It is the contrast between families, which is what distinguishes "training does nothing" from "training amplifies one corpus's habits".

### Impact and innovation

- **It showed a large slice of the 2025 literature had been measuring a pretraining artifact.** Papers reporting gains on the affected family alone cannot distinguish their method from a random reward.
- **It made cross-family validation a publication norm**, which is a durable methodological change.
- **The mechanism connects to the optimizer**, which means the finding is about the algorithm and not only about one corpus.

### Limitations and what could be improved

- **The effect is size and variant dependent even within the affected family.** The smaller model gains from random rewards much more slowly and much less, which weakens the claim that this is a clean family-level property.
- **The mechanism test is not conclusive.** Disabling clipping produces no meaningful average gain but occasionally very high scores with large variance, so the story is statistical rather than demonstrated.
- **The authors disclaim the strong reading.** Spurious rewards are "introduced solely for controlled analysis" and are explicitly not a recommendation, and their own data shows genuine rewards behaving differently.
- **A model with a bad code prior generates code 98 percent of the time and scores worse for it**, which shows the amplified prior has to be a good one, and complicates the simple version of the mechanism.
- **What would improve it:** the same ladder run on a third mathematics-specialized model outside the affected family, which would separate "this family" from "mathematics specialization in general".

---

## Short entries

**Tülu 3** (November 2024) · [arXiv:2411.15124](https://arxiv.org/abs/2411.15124) · [code](https://github.com/allenai/open-instruct) · [datasets](https://huggingface.co/collections/allenai/tulu-3-datasets-673b8df14442393f7213f372)
Lambert et al. named RLVR and shipped the reference implementation: replace the learned reward model with a verification function returning a binary signal, over about 30,000 prompts with automatic checkers for mathematics and for verifiable instruction constraints. Everything is open, including data, training code, decontamination tooling and the evaluation suite, which makes it the fullest-stack open post-training release of the era. The verifiable-reward stage is a modest contributor: at 8B it adds 3.3 points on grade-school math and 1.3 on instruction following, at 70B it adds nothing on grade-school math, and its largest gain is 7.4 points on competition math at 405B. The reward model is removed from the reward path and not from the system: the value network is still initialized from a trained reward model.

**CoT-Pass@K** (June 2025) · [arXiv:2506.14245](https://arxiv.org/abs/2506.14245)
Wen et al. argue the coverage critique measures the wrong thing, because at large k a base model reaches correct answers through broken reasoning. Requiring both the answer and the chain of thought to be judged correct, they reproduce the crossing curves under the old metric and find a persistent gap under the new one out to 1,024 samples. Two caveats travel with it: the metric depends on a language model judging reasoning validity, and the result fails for distilled models, where no gap appears under either metric.

**The invisible leash** (July 2025) · [arXiv:2507.14843](https://arxiv.org/abs/2507.14843)
Wu et al. frame verifiable-reward training as a support-constrained optimizer and find that shrinkage of empirical support generally outweighs expansion under larger sampling budgets. It mostly supports the coverage critique. Its title is frequently misquoted as a flat negative; the paper says "may or may not".

**ProRL** (May 2025) · [arXiv:2505.24864](https://arxiv.org/abs/2505.24864)
Liu et al. are the strongest direct counter-argument: with divergence control, periodic reference-policy resets and diverse tasks, prolonged training uncovers strategies they report as inaccessible to base models even under extensive sampling, including tasks where base models fail at any sample count. Whether this survives cross-family scrutiny is not yet settled.

**RL's Razor** (September 2025) · [arXiv:2509.04259](https://arxiv.org/abs/2509.04259)
Shenfeld et al. explain why reinforcement learning forgets less than supervised finetuning: measured by divergence from the base model on the new task, on-policy training is implicitly biased toward the closest solution, while supervised finetuning can land arbitrarily far. Their control is the convincing part, constructing a supervised distribution that is both accurate and minimally divergent and showing it forgets less than reinforcement learning does. No benchmark deltas appear in the abstract, and no working repository was found.

**Retaining by doing** (October 2025) · [arXiv:2510.18874](https://arxiv.org/abs/2510.18874)
Chen et al. reach the same conclusion independently, at ICML 2026, and sharpen the causal claim: what prevents forgetting is the on-policy data itself, not the divergence penalty and not the advantage estimator. Two groups converging on a falsifiable mechanism is the cleanest scientific moment in this era.

---

## Where this stands in August 2026

The era's own argument is unsettled, and the field has largely moved past it by changing what is being trained.

**The dispute is live and now has better instruments.** Answer-only coverage says training narrows the model; reasoning-checked coverage says it does not; a third line argues the metric is structurally biased against the method, because a single observed success saturates a problem. Several 2026 token-level analyses report the changes are extremely sparse, on the order of a few percent of token positions, with the promoted token almost always already among the base model's most likely. Those identifiers were verified against their titles and their contents were not extracted here, so they are named as a direction rather than quoted as results.

**Training has moved from single answers to environments.** The clearest shift since 2025 is agentic reinforcement learning, where the model takes many actions in a world that responds rather than emitting one answer to be graded. A survey of the area, in its fifth version as of April 2026 and synthesizing over five hundred works, frames the difference as moving from a one-step decision problem to a many-step one under partial observation. Systems in this line train the model to decide when to call a tool, run real code and read the result back, or issue searches across many turns, with the reward still coming only from whether the final task succeeded. Two verified results: a 32B model reaching 67 percent on competition mathematics in 400 training steps by executing code inside its reasoning, against 40 percent for a text-only baseline after 1,080 steps; and a 14B model reporting 80.6 percent on the same benchmark family through a resampling scheme that filters tool-induced noise out of the training signal.

**The bottleneck moved from the algorithm to the supply of things to train against.** Once a verifier is the training signal, you need verifiable tasks, and there are not enough. One 2026 response generates environments procedurally, pairing a problem generator with an algorithmic checker and adapting difficulty to the policy. Four hundred such environments are reported to add 3.37 percentage points on average across six reasoning benchmarks for a 1.5B model, against 0.49 for the comparison approach using more than three times the compute. Hand-building 400 environments is exactly the manual cost the framing claims to escape.

**Extending verification to tasks with no checker is the other open front.** Rubric-based rewards generate a per-prompt checklist and have a model score against it, reporting a 31 percent relative gain on a medical benchmark over a plain model-judge baseline, with a 7B policy and a small judge model. The objection is that the verifier is still a language model wearing a checklist, and inherits the failure modes era 4 spent five years documenting.

**A third stage has appeared between supervised finetuning and verifiable-reward training.** On-policy distillation has the student generate the trajectory while a teacher supplies dense per-token guidance, giving the state coverage of on-policy training with the supervision density of imitation, and requiring no verifier. Its canonical statement is a company blog post rather than a paper; the 2026 arXiv literature analyses a technique it did not invent. One such analysis names the conditions under which it works, compatible reasoning styles and a teacher genuinely beyond the student, and concedes that whether it scales to long horizons is unproven.

**What has actually been settled since 2023** is narrower than any of the above. A program can replace a person as the training signal where the answer is checkable. Doing so is cheap enough to run for thousands of steps. The result is a model that finds its correct answers far more reliably. Whether it finds answers it could not have found before depends on the metric, the model family, and who you ask.

---

## Gaps and caveats in this section

- **Papers considered and left out.** Math-Shepherd supplies the reward model training procedure the group-relative paper builds on, and is a genuine omission. RLOO arrived within weeks of that algorithm with the same core idea reached independently, and is omitted because the other is what the field adopted. Kimi k1.5 is a near-simultaneous independent long-reasoning result, omitted for budget. DAPO is a post-hoc reproduction and fix rather than an origin. The commercial system that triggered the era published no methods disclosure, so there is no primary text to extract from and it is not cited.
- **This era's numbers are the most misquoted in this document set**, and the failures are systematic: the pure variant conflated with the shipped model, majority-voting numbers quoted as single-sample accuracy, and a reranking result quoted as a generation result. Each is corrected in [corrections.md](corrections.md).
- **Automated table extraction produced fabricated numbers during this research and was caught.** Two independent extractions of the same table returned plausible, internally consistent, wrong values, and one cross-table contamination pulled a number from a different model into a comparison row. Every number quoted in this file was confirmed in two independent renderings or in the paper's own prose. Where that was not possible, the number is not here.
- **Rendering artifacts are common in this era's papers.** One paper's HTML doubles digits, so hyperparameters read as 6464 and 0.70.7 where the real values are 64 and 0.7. Anyone scraping these renderings will produce fabricated settings.
- **Undisclosed settings.** The step count, group size and learning rate for the main run of the reasoning model are not in the paper, so the compute behind its headline cannot be checked.
- **Figure availability is poor.** Only three figures in this file resolved to verified image files. The crossing coverage curves, the canonical image of the era's central dispute, are not served as standalone images by that paper's rendered HTML and are described in prose rather than linked to a guessed URL.
- **Several 2026 claims in the closing section are reported at survey depth, not extraction depth.** Identifiers were verified against titles on the papers' own pages; contents were not independently extracted. They are named as directions, and no number appears above without a model and a comparison attached.
- **One 2026 preprint that looked relevant was verified and deliberately excluded.** Its identifier resolves and its title matches, and its abstract cites model names that could not be corroborated and makes an internally incoherent claim about mitigating capabilities. It is not cited anywhere in this document set.
- **Repository status varies.** The process-supervision dataset repository is archived read-only; the others named here resolve and are active. Five repository URLs encountered during this research did not resolve, and none of them is linked anywhere in this file.

[Back to overview](README.md) · [Corrections](corrections.md)
