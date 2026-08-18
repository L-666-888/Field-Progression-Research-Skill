[Back to overview](README.md) · [Previous: preference replaces the label](04-preference-replaces-the-label.md)

# Era 5: The recipe leaves the lab

Every expensive component of post-training collapsed within about eighteen months. The hardware requirement fell from a cluster to one card. The data requirement fell from tens of thousands of examples to a thousand. The algorithm shed its reward model and its reinforcement learning loop. Each of those is a real result with a real boundary, and the papers that found the boundaries were published almost as fast as the papers that removed the costs.

**Words used throughout this page**

- **Quantization**: storing weights at lower numerical precision, four bits instead of sixteen, to fit a model in less memory.
- **Distillation**: training a model on another model's outputs rather than on human-written data.
- **Imitation model**: an open model finetuned on a stronger proprietary model's outputs.
- **Reference model**: a frozen copy of the starting model, used to measure how far training has moved the policy.
- **Win rate**: how often one model's output is preferred to another's. In this era the judge is usually another language model.
- **Length-controlled win rate**: a win rate statistically corrected so a model cannot gain by writing longer answers.
- **Support**: the set of outputs a model can actually produce. A loss that says nothing about outputs outside the training data leaves them unconstrained.

Papers are ordered by first submission date.

---

## QLoRA: a 65B model on one GPU (May 2023)

### Citation

Dettmers, Pagnoni, Holtzman and Zettlemoyer, NeurIPS 2023, oral · [arXiv:2305.14314](https://arxiv.org/abs/2305.14314) · [code](https://github.com/artidoro/qlora) · [library](https://github.com/TimDettmers/bitsandbytes)

Both repositories resolve and neither is archived. The method is now a configuration flag in the mainline HuggingFace stack rather than a research codebase.

### The question

Finetuning a 65-billion-parameter model needs more memory than any single machine has. Can you get it onto one card without losing quality?

### Result

**The paper's answer:**

- **Freeze the base model in four bits and train adapters in higher precision, with gradients flowing through the frozen quantized weights.** Three named components make this work: a number format built for how weights are actually distributed, quantizing the quantization constants themselves, and moving optimizer state to system memory when a spike would otherwise exhaust the card.

**What the evidence showed:**

- **Memory for finetuning a 65B model falls from over 780 GB to under 48 GB**, which is the difference between a cluster and one professional card, in 24 hours.
- **The 33B model trains in under 12 hours on a single consumer card.** The 65B claim and the consumer-card claim are different experiments and are routinely merged.
- **Four-bit training matches sixteen-bit where it was checked**, and the paper is explicit about where it was not: "we did not establish that QLoRA can match full 16-bit finetuning performance at 33B and 65B scales."
- **The headline chatbot result depends on a judge the paper itself discredits.** The 99.3 percent figure is scored by a language model on an 80-prompt benchmark, and the paper reports that judge shows strong order effects and agrees with human annotators at a level it describes as weak.
- **Under human rather than model judging the ranking changes.** The judge model rates itself about 172 Elo points higher than people rate it.

| Guanaco model | Precision | Memory | Percent of the reference chatbot, model-judged |
|---|---|---|---|
| 65B | 4-bit | 41 GB | **99.3%** |
| 33B | 4-bit | 21 GB | 97.8% |
| 13B | 4-bit | 10 GB | 90.4% |
| 7B | 4-bit | 5 GB | 87.0% |

### Mechanism

#### Data

- Eight instruction datasets, with the flagship model trained on a filtered dialogue corpus of 9,209 examples, keeping only the top reply at each level of each conversation tree.
- Over 1,000 models were finetuned across the study, which is what makes its quantization ablations trustworthy.

#### Setup

- LLaMA at 7B, 13B, 33B and 65B, plus T5.
- Human evaluation through a crowdsourcing platform with two or three annotators per comparison, alongside the model-judged evaluation.
- The choices that carry the result are the quantization format and placing adapters on all linear layers rather than only attention.

#### Method

1. **Quantize the frozen base model to four bits** using a format whose sixteen levels sit at the quantiles of a normal distribution, on the argument that pretrained weights are approximately normally distributed, so evenly spaced levels waste resolution.
2. **Quantize the quantization constants.** Each block of weights needs a scaling constant; storing those in full precision costs about half a bit per parameter, and quantizing them in turn cuts that to about an eighth of a bit. At 65B this is a few gigabytes.
3. **Page the optimizer state.** When gradient checkpointing produces a memory spike, move optimizer state to system memory automatically rather than failing. This saves nothing in steady state and prevents the crash that ends the run.
4. **Train low-rank adapters in sixteen bits**, dequantizing base weights on the fly during the forward pass so gradients reach the adapters.

#### Metric

- **Percent of a reference chatbot's score on an 80-prompt benchmark, judged by a language model**, averaged over both presentation orders to reduce position bias.
- **Elo from pairwise comparisons**, reported separately for human and model judges, which is the comparison that reveals the judge's bias.
- **Five-shot exam accuracy** as a judge-free check, and this is where the four-bit versus sixteen-bit comparison actually lives.

![Diagram comparing memory requirements of full finetuning, LoRA, and QLoRA](https://arxiv.org/html/2305.14314v1/qlora.png)

*Figure 1. Three things shrink: the base model, the optimizer state, and the gradient buffers. Only the first is a quantization result; the other two come from freezing, which era 2 already had.*

### Impact and innovation

- **It collapsed the hardware floor for post-training a frontier-size open model** from a cluster to one card, which is the precondition for everything small teams did afterwards.
- **The four-bit format and double quantization became defaults**, absorbed into the standard libraries within months.
- **It produced the era's most-used honest caveat about model judges**, by measuring its own judge's agreement and reporting that it is weak.

### Limitations and what could be improved

- **The paper's own judge analysis undercuts its own headline.** The 99.3 percent number comes from an 80-prompt benchmark scored by a model, and the paper concludes "current chatbot benchmarks are not trustworthy". Both statements are in the same paper and only one of them travels.
- **The equivalence claim is not demonstrated where it matters most.** Sixteen-bit parity is shown at 13B and below and explicitly not established at 33B and 65B, which are exactly the sizes the memory result is about.
- **The advantage of the new number format over ordinary four-bit floats is about one point** on the exam benchmark and occasionally reverses. The paper leads with the format rather than with freezing, which is where most of the memory saving comes from.
- **Nothing below four bits was tested**, and no other adapter method was compared, both of which the paper lists as gaps.
- **What would improve it:** a human-judged evaluation at every size rather than only at the top, and the sixteen-bit comparison run at 33B, which is the one experiment that would close the paper's own stated hole.

---

## LIMA: a thousand examples (May 2023)

### Citation

Zhou et al., NeurIPS 2023 · [arXiv:2305.11206](https://arxiv.org/abs/2305.11206) · [data](https://huggingface.co/datasets/GAIR/lima)

No code repository accompanies the paper and no weights were released. The dataset is hosted by a co-author's group rather than by the publishing lab.

### The question

Instruction corpora had grown to tens of thousands of examples, with preference training and a reinforcement learning loop on top. How much of that is actually necessary?

### Result

**The paper's answer:**

- **Almost none of it, if the base model is strong and the examples are curated.** The paper's claim, which it names the superficial alignment hypothesis, is that knowledge and capability come from pretraining, and alignment only teaches which format to answer in. If that is true, a small carefully chosen set should suffice.

**What the evidence showed:**

- **1,000 examples, with no preference training and no reinforcement learning, produce a model preferred or tied against strong commercial systems** 43 percent of the time against the strongest, 46 against the second, and 58 against a third.
- **Against a 52,000-example imitation model on the same base size, it wins or ties 74 percent of the time.**
- **The headline is wins plus ties.** Outright wins against the strongest comparison model are 18 percent, and it loses 57 percent.
- **The single-turn framing hides a failure.** In 6 of 10 multi-turn conversations the model stops following the prompt within three exchanges.
- **Adding 30 dialogue examples nearly fixes it**, taking excellent responses from 45.2 to 76.1 percent. So 1,000 examples were demonstrably not enough for the setting the result is usually cited to support.

| Human preference against LIMA (65B, 1,000 examples) | LIMA wins | Tie | LIMA loses | Equal or preferred |
|---|---|---|---|---|
| Against the strongest commercial model | 18% | 25% | **57%** | 43% |
| Against the second | 24% | 22% | 54% | 46% |
| Against the third | 33% | 25% | 42% | 58% |
| Against a 52,000-example imitation model | **53%** | 21% | 26% | **74%** |

### Mechanism

#### Data

- Exactly 1,000 training examples, about 750,000 tokens: 200 from a technical question site, 200 from elsewhere on the same site, 200 from a how-to site, 150 from a creative writing forum, 50 from an existing instruction corpus, and **200 written by the paper's own authors**.
- 300 test prompts, 70 from a discussion forum and 230 written by a second group of authors.
- The author-written share is a fifth of the training set and is the part that cannot be scaled or reproduced.

#### Setup

- Base model is LLaMA at 65B, pretrained and not chat-tuned.
- 15 epochs, with the checkpoint chosen **manually** between epochs 5 and 10 on a 50-example development set.
- The scaling ablations that justify the whole argument run on a **7B** model, not the 65B one the headline uses.

#### Method

1. **Curate by hand.** Select examples for quality and, more importantly, for diversity of prompt type, from community sources.
2. **Write the rest yourself** where community sources do not cover a format.
3. **Finetune with ordinary supervised learning.** No reward model, no preference pairs, no reinforcement learning.
4. **Pick the checkpoint by hand** on a small development set.

#### Metric

- **Human pairwise preference** on 300 prompts with a three-way outcome allowing ties, plus a parallel evaluation with a language model as judge using identical instructions.
- Agreement between crowd workers is 82 percent, between authors 78 percent, and between crowd workers and the model judge 78 percent, so the judges agree with each other about as well as people agree among themselves.

### Impact and innovation

- **It reframed instruction tuning from a data-volume problem into a data-curation problem**, which is why a thousand curated examples became the default starting point for small teams.
- **It is the strongest published evidence for the position that post-training adjusts format rather than adding capability**, a claim that recurs in every later era and is still contested.
- **The parallel human and model evaluations with reported agreement rates** are better methodology than most of this era offers.

### Limitations and what could be improved

- **The slogan is not the claim.** The result holds for a strong 65B base model, heavy manual curation including 200 author-written examples, manual checkpoint selection, and single-turn use. Change any of those and the paper's own evidence stops supporting it.
- **The multi-turn failure is in the paper and rarely travels with the headline.** Six of ten conversations break within three exchanges, and the fix is more data, which is the thing the paper argues you do not need.
- **The scaling argument is measured on a different model from the headline.** The quantity ablations use 7B; the headline uses 65B. A footnote concedes the 7B model needed at least 2,000 examples for stable training.
- **Wins plus ties is a generous accounting** for a comparison where outright losses are 57 percent. The paper reports the full breakdown; the summary does not.
- **The out-of-distribution failure rate is 20 percent on 20 examples**, and the safety failure rate is 20 percent on 30, both small samples for the conclusions drawn.
- **What would improve it:** the quantity ablation rerun at 65B, and a multi-turn evaluation reported next to the single-turn one rather than as a follow-up.

---

## The false promise: style transfers, capability does not (May 2023)

### Citation

Gudibande et al., ICLR 2024 · [arXiv:2305.15717](https://arxiv.org/abs/2305.15717)

The arXiv title says "Proprietary LLMs" and the conference version says "Proprietary Language Models". Same paper.

### The question

Open models finetuned on a strong proprietary model's outputs were being reported as nearly matching it. Do they acquire its capabilities, or only its manner?

### Result

**The paper's answer:**

- **Only its manner, and the two can be separated by varying them independently.** Hold the base model fixed and add imitation data; then hold the imitation data fixed and change the base model. Only the second moves capability.

**What the evidence showed:**

- **Crowd workers rate about 70 percent of imitation model outputs as equal to or better than the teacher's**, and that rating saturates as imitation data grows.
- **On judge-free benchmarks the same models do not improve and sometimes get worse.** On a factual question benchmark, a 7B model falls from 17 to 10 and a 13B model from 20 to 15 after imitation training.
- **Scaling the base model improves everything steadily.** Scaling the imitation data does not.
- **Style converges and factuality does not.** Output length, word choice, authoritative tone and list structure all move toward the teacher's as imitation data increases, while the answers "sound confident but are less factual".
- **The safety persona does transfer.** Non-toxicity scores rise with more imitation data, which is a real and underdiscussed positive result.

| Natural questions accuracy | Base | After broad imitation | After targeted imitation | Teacher |
|---|---|---|---|---|
| 7B model | 17 | **10** | 22 | 31 |
| 13B model | 20 | **15** | **27** | 31 |

### Mechanism

#### Data

- A broad imitation corpus of about 50,000 deduplicated multi-turn dialogues, 27,000 responses to questions, and 10,000 pairs scraped from chat bots, scaled from 0.3 million to 150 million tokens.
- A targeted corpus of teacher outputs on questions resembling one specific benchmark, used to test whether narrow imitation behaves differently from broad imitation.
- The broad corpus is genuinely diverse: average similarity to the nearest other query is 8 percent, against 61 percent for a same-size instruction corpus, so low diversity is not the explanation for what follows.

#### Setup

- Base models from 1.5B to 13B, so that base capability and data quantity vary independently.
- Human evaluation with about 70 crowd workers on 255 held-out prompts, filtered to be dissimilar from training data, with a parallel language-model evaluation.

#### Method

1. **Fix the base model and scale the imitation data**, from 0.3 million to 150 million tokens, measuring both human preference and benchmark accuracy.
2. **Fix the imitation data and scale the base model**, from 1.5B to 13B, measuring the same two things.
3. **Compare broad imitation against targeted imitation** on one benchmark, separating "imitation does not work" from "broad imitation does not work".
4. **Measure style directly**, tracking length, tone and structure against the teacher's.

#### Metric

- **The fraction of prompts where a rater picks the imitation model's output or calls it a tie**, in a blind comparison against the teacher. This measures preference and not correctness, which is the paper's whole point.
- **Exam accuracy, exact-match question answering and program synthesis pass rate** as judge-free checks. These are what move in the opposite direction.

### Impact and innovation

- **It broke the 2023 consensus that cheap imitation was closing the gap to closed models**, and redirected effort toward better base models.
- **It gave the field a clean methodological template**: vary the two axes independently rather than reporting one number.
- **Its targeted-imitation result is the constructive half**, and is why the field kept distilling: narrow distillation of a specific behavior works, and broad distillation of general capability does not.

### Limitations and what could be improved

- **The title overstates the paper.** Targeted imitation takes the 13B model from 20 to 27 against the teacher's 31, closing most of the gap. The paper says plainly it is "far more feasible to distill a specific behavior" than to broadly match capabilities, and the pessimistic title is what circulates.
- **The regressions may be distribution shift rather than lost capability**, and the authors say so: the conversational finetuning data conflicts with the benchmark formats, and whether regularization or mixing in pretraining data would fix it is left open.
- **Model scale is a proxy for base-model quality** and the paper flags this in a footnote. Pretraining data quality and architecture would serve just as well and are not varied.
- **The teacher's benchmark scores may be inflated by contamination** that cannot be checked, since its training data is unavailable. The paper raises this itself.
- **The exam and program synthesis numbers exist only as plotted curves.** The factual question benchmark is the only one with a table, which is why it is the only one quoted here.
- **What would improve it:** the same two-axis experiment with pretraining data mixed into finetuning, which would separate the distribution-shift explanation from the lost-capability one, and is the experiment the paper names and does not run.

---

## DPO: the reward model was already inside the language model (May 2023)

### Citation

Rafailov et al., NeurIPS 2023, oral · [arXiv:2305.18290](https://arxiv.org/abs/2305.18290) · [code](https://github.com/eric-mitchell/direct-preference-optimization)

The repository resolves and is not archived. The author order differs between arXiv and the proceedings listing; the six authors are the same.

### The question

The preference pipeline trains a reward model and then runs reinforcement learning against it. Is the reward model a necessary object, or an intermediate step that cancels out?

### Result

**The paper's answer:**

- **It cancels out.** The reinforcement learning objective with a KL constraint has a known closed-form optimum. Invert that relation to express the reward in terms of the policy, substitute it into the preference likelihood, and the intractable normalizing term cancels because both sides of a comparison share the same prompt. What remains is an ordinary classification loss on preference pairs.

**What the evidence showed:**

- **On summarization it beats the reinforcement learning pipeline 61 percent to 57**, judged by a language model at zero temperature, on a 6B model.
- **It dominates the reward-versus-drift frontier** on a sentiment task, meaning it buys more alignment per unit of movement away from the starting model, at every point on the curve.
- **It is far more robust to sampling temperature**, where the reinforcement learning baseline degrades toward the untuned model at high temperature.
- **That 61 against 57 is the entire numeric basis for the comparison everyone quotes.** The sentiment result is a plot on a 774M model, and the dialogue task contains no reinforcement learning comparison at all.
- **The scale ceiling is stated by the authors.** Nothing above 6B was evaluated, and no reasoning or code task was tested.

### Mechanism

#### Data

- Three tasks: sentiment control, Reddit summarization, and single-turn dialogue using the preference dataset released in era 4.
- For the dialogue task no supervised model existed, so the reference model was built by finetuning on the preferred completions only.

#### Setup

- GPT-2 large for sentiment, 6B for summarization, 2.8B for dialogue.
- The strength parameter differs across tasks, 0.1 for two and 0.5 for the third, with no sensitivity study. The authors note they "did not meaningfully tune" it.
- Judge agreement with humans is 70 percent, against 65 percent for humans with each other, which the paper reports and which is the right way to present a model judge.

#### Method

1. **Start from the standard objective**: maximize expected reward minus a penalty for drifting from the reference policy.
2. **Use its known closed-form optimum**, which expresses the optimal policy as the reference policy reweighted by the exponentiated reward, divided by a normalizing term that is intractable to compute.
3. **Change variables.** Rearrange to write the reward as a function of the policy and the reference policy, plus that same intractable term.
4. **Substitute into the preference model.** Because a comparison involves two completions of the same prompt, the intractable term appears identically on both sides and cancels.
5. **Train on the resulting classification loss**, which needs one forward pass over each completion and no sampling from the model at all.

#### Metric

- **Win rate against a human-written reference, judged by a language model**, at several sampling temperatures.
- **The reward-versus-drift frontier** on the sentiment task, where a ground-truth classifier supplies the reward, so the whole curve is observable rather than one point. This is the most informative evaluation in the paper.

![Diagram contrasting the reinforcement learning pipeline with direct optimization on preference pairs](https://arxiv.org/html/2305.18290v3/figures/diagrams/teaser.png)

*Figure 1. The right half has no sampling loop and no separate reward model. The reference model, which does not disappear, is the box people forget.*

### Impact and innovation

- **It made preference alignment a single supervised-looking training script**, which is why the open-weights chat ecosystem switched to it within months.
- **The derivation is the contribution.** It showed the reward model in the standard pipeline was never a separate object, only a reparameterization of the policy.
- **It removed the reason most teams could not do preference training at all**: the sampling loop, the value network, and the reward hacking that has to be watched for.

### Limitations and what could be improved

- **One number carries the comparison everyone repeats.** "Matches or beats the reinforcement learning pipeline" rests on 61 against 57 on one task at one temperature with one judge, on a 6B model. The other two tasks do not contain the comparison.
- **The strongest baseline is not cleanly beaten.** Best-of-N sampling, which needs a reward model, is competitive on both generation tasks and is not compared at equal compute. The claim that no reward model is needed is untested against the strongest method that uses one.
- **The tuning burden moved rather than vanished.** The reference model remains in memory, the strength parameter behaves like a KL coefficient, and the authors did not tune it. Later work found that swapping the reference model alone moves a safety metric by 16 points.
- **The authors flag possible overoptimization in their own results**, noting the dialogue win rate declines over training and asking whether that is an instance of it.
- **What would improve it:** a sensitivity study over the strength parameter, and one task where correctness is checkable rather than judged, which is exactly the gap the next paper drives through.

---

## The reversal: properly tuned reinforcement learning wins where the task is hard (April 2024)

### Citation

Xu et al., ICML 2024, oral · [arXiv:2404.10719](https://arxiv.org/abs/2404.10719) · [code](https://github.com/openpsi-project/ReaLHF)

The repository resolves and was archived in April 2025, with development moved to a successor project.

### The question

Academic results said direct optimization wins while every deployed frontier assistant used reinforcement learning. Which is right, and under what conditions?

### Result

**The paper's answer:**

- **Both, and the boundary is whether correctness lives inside the preference data.** The set of policies that minimize the direct loss strictly contains the set reinforcement learning can reach. The extra ones sit outside the support of the preference data, where the loss constrains nothing, so the model is free to pile probability onto responses nobody ever compared.

**What the evidence showed:**

- **On competitive programming, direct optimization scores zero.** Not degraded, zero, from a supervised starting point of 15.2 percent, on a 34B code model.
- **Reinforcement learning on the same base reaches 22.4 percent**, beating a much larger specialized system.
- **Out-of-the-box reinforcement learning is worse than doing nothing.** On introductory programming it scores 18.0 against the supervised model's 38.6. Three specific fixes take it to 44.4.
- **On chat the two are close**, 0.718 against 0.611 on a held-out reward model, which is the regime the earlier result was measured in.
- **The paper's own claim of winning in all cases is not literally true**, since iterative direct optimization edges it out on one safety rate, 99.9 against 99.5.

| Competitive programming, 34B code model | Validation | Test |
|---|---|---|
| Supervised starting point | 10.3% | 15.2% |
| **Direct preference optimization** | **0.0%** | **0.0%** |
| Iterative direct optimization | 3.5% | 3.2% |
| **Reinforcement learning, tuned** | 19.7% | **22.4%** |

### Mechanism

#### Data

- A dialogue preference dataset of about 170,000 comparisons, a safety dataset of over 30,000, and two programming benchmarks.
- The programming benchmarks are the point: correctness is checked by running tests, so no judge can be charmed.

#### Setup

- Llama-2 at 7B for chat and safety, and code models at 7B, 13B and 34B for programming.
- The judge for chat comparisons is a held-out reward model explicitly not used during training, which is the right way to avoid measuring the training signal.

#### Method

1. **Prove the containment.** Show every policy reinforcement learning can reach also minimizes the direct loss, and that the converse fails.
2. **Identify why the extra solutions are bad.** The direct loss constrains only the relative likelihood of the two completions that were compared. Responses never seen in the data are unconstrained, so probability mass can accumulate on them.
3. **Explain why the online method is immune.** It samples from the current policy, scores those samples, and is therefore anchored to what the model actually produces rather than to a fixed dataset.
4. **Fix the reinforcement learning baseline** with three changes: normalize advantages within the batch, use a large batch size, and let the reference model track the policy slowly rather than staying frozen.
5. **Measure on a task where correctness is executable**, which is where the two diverge.

#### Metric

- **Programming pass rate under a realistic submission budget**: generate 1,000 candidate programs, filter them against the tests printed in the problem statement, and submit only 10 to the hidden tests. This measures whether the model can produce a genuinely correct program, with no judge involved.
- **Held-out reward model score and pairwise win rate** for the chat comparisons.

### Impact and innovation

- **It drew the line the field had been arguing about without a boundary condition.** Direct optimization is fine when the preference data covers the output space and catastrophic when correctness lives outside it.
- **The three-fix ablation is the practically useful part**, because it shows the folklore that reinforcement learning is unstable describes an untuned baseline rather than the method.
- **It pointed directly at the next era.** The regime where direct optimization fails is code, math and verifiable reasoning, which is exactly what era 6 is built on.

### Limitations and what could be improved

- **The comparison is best-tuned reinforcement learning against standard direct optimization.** Three tuning fixes and a custom high-throughput training system sit on one side and not the other, and the compute asymmetry is never priced.
- **Its own baseline destroys the model**, scoring 18.0 where doing nothing scores 38.6. That is an argument that the method is fragile and expensive to get right, which cuts against the paper's framing as much as for it.
- **The programming failure is the regime the theory predicts**, so a skeptical reader can argue the setting was chosen where the competing method is worst rather than neutrally.
- **The abstract overclaims relative to the paper's own tables**, where one safety metric goes the other way.
- **What would improve it:** the same comparison at matched engineering effort, with the three fixes applied in spirit to both methods, and a task between chat and competitive programming in difficulty, so the boundary is located rather than bracketed.

---

## Short entries

**LLaMA** (February 2023) · [arXiv:2302.13971](https://arxiv.org/abs/2302.13971)
Touvron et al. released a family of base models trained only on public data, reporting that the 13B model outperforms a 175B model on most benchmarks and the 65B is competitive with much larger contemporaries. It contributes no finetuning technique and it is the precondition for this entire era: every paper above uses it as the base model, and the imitation critique's central finding is that the base model is what matters.

**Zephyr** (October 2023) · [arXiv:2310.16944](https://arxiv.org/abs/2310.16944)
Tunstall et al. proved the direct-optimization recipe worked outside a frontier lab, taking a 7B base model to 7.34 on a model-judged chat benchmark against a 70B chat model's 6.86, using distilled supervised data and AI-generated preferences, with no human annotation and no sampling. Its headline is usually quoted without the other half: on a different benchmark it loses to the same comparison model, 90.60 against 92.66.

**SimPO** (May 2024) · [arXiv:2405.14734](https://arxiv.org/abs/2405.14734)
Meng et al. removed the reference model too, using a length-normalized average log-probability with a target margin, and report a 9B model reaching 72.4 percent on a length-controlled win rate, beating direct optimization by up to 6.4 points. It is the endpoint of the simplification: no reward model, no sampling loop, and no frozen copy.

**Length-controlled AlpacaEval** (April 2024) · [arXiv:2404.04475](https://arxiv.org/abs/2404.04475)
Dubois et al. quantified how gameable the era's standard automatic benchmark is: changing only a concise-or-verbose instruction moves one model's raw win rate from 22.9 to 64.3 percent, a swing of 41.4 points with no change to the model. Their statistical correction collapses that range to 9.7 points and raises correlation with a human preference leaderboard from 0.94 to 0.98. Every raw win rate in this era should be read with this in mind.

**Unpacking DPO and PPO** (June 2024) · [arXiv:2406.09279](https://arxiv.org/abs/2406.09279)
Ivison et al. reached the same conclusion as the reversal paper by a gentler route, finding reinforcement learning ahead by up to 2.5 percent on math and 1.2 on general tasks, and reporting that preference-data quality matters more than the algorithm choice, worth up to 8 percent on instruction following. Two independent groups agreeing is why the reversal is credible.

**How far can camels go** (June 2023) · [arXiv:2306.04751](https://arxiv.org/abs/2306.04751)
Wang et al. compared twelve instruction datasets under one training and evaluation setup, which is the controlled study this era otherwise lacks. It is the direct ancestor of the fully open post-training recipes that appear in era 6.

---

## What this era established

Three costs came off and each left a boundary behind.

The hardware cost is genuinely gone, and it is the cleanest result here. A frontier-size open model can be adapted on one card, four-bit training matches sixteen-bit where it has been checked, and the technique is now a configuration flag. The unchecked region is the top two model sizes, and the paper says so.

The data cost came off conditionally. A thousand curated examples work for single-turn use with a strong base model and manual checkpoint selection, and the same paper shows six of ten multi-turn conversations breaking within three exchanges. The cheaper version of that idea, imitating a stronger model's outputs, transfers style and safety persona while leaving factual accuracy flat or worse. Distillation works when aimed at one behavior and not when aimed at general capability.

The algorithmic cost came off, and then partly went back on. The reward model really was a reparameterization and really does cancel. Then the same simplification turned out to score zero on competitive programming, because a loss defined only over compared pairs says nothing about responses nobody compared. Where correctness lives outside the preference data, you need a method that samples from the model and scores what it actually produced.

That is the sentence that opens the next era. If you are going to sample and score, the scorer no longer has to be a model of a person. On mathematics you can check the answer. On code you can run the tests.

---

## Gaps and caveats in this section

- **Papers considered and left out.** Vicuna and the other 2023 imitation models are the objects of the critique paper rather than contributors to the argument, and none has a verifiable primary record. Orca argues the opposite of the imitation critique by distilling reasoning traces rather than answers, and is a genuine omission; its identifier was not verified so it is not cited. AlpaGasus, the data-filtering follow-up to LIMA, is omitted for the same reason. Tulu 2 and the direct-optimization variants beyond the two named here are omitted because nothing downstream depends on them.
- **Judges are the weak point of this entire era and the papers know it.** Three of the five anchors report a headline through a language-model judge, and two of them measure that judge's reliability and find it wanting. The Elo gap between human and model judging in the quantization paper is about 172 points.
- **Several headline numbers exist only as plots.** The dialogue win rate in the direct-optimization paper, and the exam and program synthesis curves in the imitation critique, are figure-only. No numeral is quoted here from any of them.
- **Figure images are available for only three of the five anchors.** LIMA's figures are vector graphics with no raster file in the rendered markup, and the imitation critique's key figure likewise has no image file; the only image its rendering exposes is a screenshot of the crowdsourcing interface, which would be misleading to present as the result. Both are described in prose instead.
- **One title differs between preprint and publication**, for the imitation critique. One author order differs between arXiv and proceedings, for the direct-optimization paper.
- **One repository in this era is archived.** The reversal paper's training system was archived in April 2025 and development moved elsewhere. LIMA has no repository and released no weights, and its dataset is hosted by a co-author's group rather than the publishing lab.
- **Numbers extracted once rather than cross-checked**: the quantization paper's Elo table, the six short entries' headline figures, and the imitation critique's non-toxicity trend.

[Back to overview](README.md) · [Next: the judge becomes a program](06-the-judge-becomes-a-program.md)
