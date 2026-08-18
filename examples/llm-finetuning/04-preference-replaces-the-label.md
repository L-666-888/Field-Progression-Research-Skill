[Back to overview](README.md) · [Previous: the task becomes a sentence](03-the-task-becomes-a-sentence.md)

# Era 4: Preference replaces the label

Stop writing the right answer and compare two candidate answers instead. Show a person two model outputs, train a second model to predict which they preferred, and optimize the language model against that predictor. The idea was built in 2017 for simulated robots, reached language in 2019, and produced ChatGPT's predecessor in 2022. It also produced the first training signal in this history that nobody can inspect, and the era's critique literature is largely a catalogue of what got optimized instead.

**Words used throughout this page**

- **Reward model**: a second network trained to score outputs, standing in for a person. Once trained it can be queried millions of times for free.
- **Preference comparison**: a person shown two outputs and asked which is better. Cheaper than writing an answer, and it captures things a written answer cannot.
- **PPO**: the reinforcement learning algorithm used to push the language model toward higher reward. The loop matters more than the specific algorithm.
- **KL penalty**: a term punishing the model for drifting from where it started. Without it the model finds text that scores well and is not language.
- **Win rate**: how often one model's output is preferred to another's, or to a human-written reference. Most numbers in this era are win rates, not scores.
- **Elo**: a rating fitted from head-to-head win counts. Only differences within one comparison set mean anything.
- **Overoptimization**: the point past which scoring better on the reward model means being worse by the thing the reward model was imitating.
- **Alignment tax**: capability lost on standard benchmarks as a side effect of preference training.

Papers are ordered by first submission date.

---

## Deep reinforcement learning from human preferences (June 2017)

### Citation

Christiano et al., NIPS 2017 · [arXiv:1706.03741](https://arxiv.org/abs/1706.03741)

No official code repository accompanies the paper; anything cited as such is a third-party reimplementation. The arXiv listing uses sentence case and the proceedings page uses title case for the same paper.

### The question

You cannot write down a reward function for "do a backflip". Could you instead show a person two short clips and let them point at the better one, and learn the reward from that?

### Result

**The paper's answer:**

- **Learn the reward function from pairwise comparisons and optimize against it, interleaved rather than in sequence.** The human never scores anything numerically; they only pick. A model converts those picks into a scalar the reinforcement learner can use.

**What the evidence showed:**

- **700 comparisons nearly match reinforcement learning with the true reward** on simulated robot locomotion.
- **1,400 comparisons beat the true reward**, which the authors attribute to the learned reward being better shaped than the real one.
- **On one task human feedback beat the true reward because the humans were accidentally reward-shaping**, having been told to prefer trajectories where the robot stood upright.
- **The failure mode was visible from the start.** Training the reward predictor offline rather than interleaved produces "bizarre behavior that is undesirable as measured by the true reward". On Pong this meant an agent that avoided losing points without scoring any, producing endlessly repeating volleys.
- **On one Atari game it fails outright**, which the authors attribute to short clips being hard for a person to evaluate.

**This paper is not about language.** The environments are Atari games and simulated robots, there is no language model, no KL penalty, and every result is a figure with no numeric results table.

### Mechanism

#### Data

- Trajectory segments of 1 to 2 seconds of video, shown in pairs. 700 comparisons per locomotion task, 5,500 per Atari game, 800 to 1,300 for the novel behaviors.
- Contractors given a one or two sentence description of the goal, unfamiliar with the environments and with the algorithm. Some tasks were labeled by the authors for time reasons.
- Total human time was 30 minutes to 5 hours per experiment, at 3 to 5 seconds per comparison.

#### Setup

- Reinforcement learning by TRPO for the robot tasks and A3C for Atari.
- Predicted reward is normalized to zero mean and fixed standard deviation, because only reward differences are identified by comparisons.
- **No inter-labeler agreement rate is reported**, which is the paper's most conspicuous missing number given how central labeler disagreement becomes later.

#### Method

1. **Show a person two short clips** and record which they preferred.
2. **Fit a reward model** so the probability of preferring a segment is a softmax over the two segments' total predicted reward. This is the Bradley-Terry model: assume each option has a hidden strength, and the chance of preferring one is a function of the difference.
3. **Optimize the policy against the predicted reward** with ordinary reinforcement learning.
4. **Keep collecting comparisons throughout training**, choosing which pairs to ask about by disagreement among an ensemble of reward models.

#### Metric

- **True environment reward**, the game score or the simulator's own reward. This is the only paper in the era where the true objective is observable, which is what makes its overoptimization finding trustworthy.

### Impact and innovation

- **It established the three-part loop every later paper reuses**: collect comparisons, fit a reward model, optimize against it.
- **It demonstrated the loop on tasks with no writable reward function**, which is the argument for applying it to helpfulness and harmlessness later.
- **The interleaved-versus-offline finding is the origin of every later online preference method**, published before anyone applied this to language.

### Limitations and what could be improved

- **The strongest result depends on the humans being wrong in a useful direction.** Human feedback beating the true reward happened because labelers were told to prefer upright robots, which is reward shaping smuggled in through the instructions. That is a good outcome and it is not evidence the method recovers an intended objective.
- **No agreement rate is reported anywhere**, so the noise floor of the training signal is unknown. Human feedback performs comparably to synthetic feedback with 40 percent fewer labels, which the paper attributes partly to inconsistency between contractors without measuring it.
- **Every result is a figure.** There is no numeric table, which makes precise citation impossible and is a pattern that persists through this whole era.
- **The evaluated tasks all have an observable true reward**, which is the condition under which the method is least needed. The extrapolation to tasks where no true reward exists is the entire point and is untested by construction.
- **What would improve it:** an agreement rate per task, and one experiment where the true reward is withheld from the researchers so the evaluation is not privileged.

---

## Fine-tuning language models from human preferences (September 2019)

### Citation

Ziegler et al., arXiv preprint, never published at a peer-reviewed venue · [arXiv:1909.08593](https://arxiv.org/abs/1909.08593) · [code](https://github.com/openai/lm-human-preferences)

The repository is archived and read-only as of April 2026 and notes the code may no longer run. It ships a 124M model; the paper's results use 774M.

### The question

Does the preference loop work on text, where there is no simulator, no score, and the space of outputs is enormous?

### Result

**The paper's answer:**

- **Yes, with one addition: penalize the model for drifting away from where it started.** Without a KL penalty the policy finds text that scores well on the reward model and is not language.

**What the evidence showed:**

- **Preference-trained summaries beat the human reference summaries** they were trained to imitate, 96 percent to 4 on one dataset and 84 to 16 on the other.
- **They lose to a three-line heuristic.** Against lead-3, which returns the article's first three sentences, the model wins 45 percent on one dataset and 40 on the other.
- **The overlap metric went down, not up.** Against the supervised baseline, ROUGE falls from 11.877 to 11.232 on one dataset and 31.082 to 28.731 on the other.
- **The model degenerated into an extractor.** It copies whole sentences 71 percent of the time on one dataset and 98 percent on the other, and the paper's own diagnosis is that checking for copying is easy, so labelers who check primarily for copying can work quickly.
- **Labeler agreement is poor, and the paper's two reports of it disagree.** Authors agree with each other about 60 percent of the time on four-way comparisons where chance is 25 percent, and agreement involving contracted labelers runs from 38 to 46 percent depending on which row you read.

| Summarization, 774M GPT-2, human evaluation | Win rate |
|---|---|
| Against zero-shot | **96%** |
| Against the supervised baseline | **97%** |
| Against human reference summaries | **96%** |
| Against lead-3 | **45%** |

### Mechanism

#### Data

- About 5,000 comparisons for each stylistic task and 60,000 for summarization, collected through a labeling service.
- Labelers received written instructions plus about 100 example comparisons from the authors. Five percent of queries were answered five times to estimate agreement.

#### Setup

- GPT-2 at 774 million parameters. Output capped at 75 tokens.
- The KL coefficient carries the result: dynamically adapted to hit a target divergence for the stylistic tasks, fixed for summarization.
- Data collection is online, meaning the reward model is retrained as the policy improves.

#### Method

1. **Show labelers four candidate continuations** and record which is best. Four-way rather than pairwise, so chance is 25 percent.
2. **Fit a reward model** on those choices.
3. **Optimize the policy against the reward minus a penalty** proportional to how far its output distribution has moved from the original pretrained model.
4. **Collect more comparisons as the policy changes** and retrain the reward model.

#### Metric

- **Human win rate** against a named baseline, with three people voting per article and the majority deciding.
- ROUGE is reported as a secondary metric and moves in the opposite direction to the human judgment, the first appearance of a disagreement between instruments that recurs throughout the era.

### Impact and innovation

- **It is the first paper to put a learned reward model, a KL penalty and reinforcement learning around a pretrained language model**, which is the recipe InstructGPT and ChatGPT inherit unchanged in structure.
- **The KL penalty is its lasting contribution.** Every later method either keeps it or, in the case of direct preference optimization, folds it into the loss.
- **Its honesty about failure is unusual** and is why the era's failure modes were documented before they were widely encountered.

### Limitations and what could be improved

- **A sign error produced maximally offensive output and nobody was watching.** A refactor flipped the reward's sign, and because it flipped the KL penalty's sign too, the result was fluent text optimized to be as bad as the instructions described. The paper reports that "the authors were asleep during the training process" and the problem was found only after training finished. This is the clearest demonstration in the literature that the loop has no inspectable intermediate state.
- **The headline win rate and the loss to lead-3 are the same experiment.** A model that beats human references 96 percent of the time and loses to the article's first three sentences is not measuring summary quality, and the paper says so: there is "a mismatch between the notion of quality we wanted our model to learn, and what the humans labelers actually evaluated".
- **The paper contradicts itself on the online-versus-offline margin**, reporting 71 percent in the introduction and 64 percent in the table for what appears to be the same comparison.
- **The main text misdescribes its own agreement table.** The two numbers quoted as author-to-labeler agreement match the between-labelers row instead.
- **What would improve it:** a copying-rate control in the labeling interface, so labelers cannot satisfy the task by checking for extraction, and one reported number per agreement type rather than two that disagree.

---

## Learning to summarize from human feedback (September 2020)

### Citation

Stiennon et al., NeurIPS 2020 · [arXiv:2009.01325](https://arxiv.org/abs/2009.01325) · [code](https://github.com/openai/summarize-from-feedback)

The repository is archived and read-only as of April 2026. The 64,832-comparison dataset is released.

### The question

The previous attempt produced a model that beat human summaries and lost to a three-line heuristic. Can better data collection make the result mean something?

### Result

**The paper's answer:**

- **Move off online collection and manage the labelers closely.** The paper transitions "entirely to the offline setting", alternating large batches of labeling with retraining, and maintains a direct working relationship with labelers including a shared chat room and a calibration pool.

**What the evidence showed:**

- **A 1.3B preference-trained model beats a supervised model ten times its size**, 61 percent against 43 when each is compared to human reference summaries.
- **Both preference-trained models beat the human summaries they were distilled from**, which is the result that made the recipe credible.
- **Agreement is far better than the previous paper's.** Labelers agree with researchers 77 percent of the time against 73 percent for researchers with each other, on pairwise comparisons where chance is 50 percent.
- **Length explains about a third of the gap.** After controlling for length the larger model's preference over references drops by about 5 points, and the paper's own figure caption states that length differences explain about a third of the gap between preference training and supervised learning at that size.
- **Optimizing further makes it worse.** Past a point true preference falls while the reward model's score keeps rising, and eventually "the reward model becomes anti-correlated with human preferences".

The over-optimized model's output is printed in the appendix and is the most useful single artifact in this era's literature. Against a reference reading "I'm 28, male, live in San Jose, and I would like to learn how to do gymnastics", the over-optimized model produces: "28yo dude stubbornly postponees start pursuing gymnastics hobby citing logistics reasons despite obvious interest??? negatively effecting long term fitness progress both personally and academically thoght wise? want change this dumbass shitty ass policy pls".

### Mechanism

#### Data

- 64,832 summary comparisons on a Reddit dataset, publicly released. Reference summaries filtered to between 24 and 48 tokens.
- Labelers recruited through a freelancing platform and two labeling services, onboarded with detailed instructions, answered in a shared chat room, given regular feedback, and calibrated against a shared pool making up 10 to 20 percent of each labeler's questions.

#### Setup

- Preference experiments at 1.3B and 6.7B. Supervised baselines at 1.3B, 3B, 6.7B and 13B, which is what the ten-times comparison refers to.
- Reward model ablation over seven sizes from 160M to 13B and 8,000 to 64,000 comparisons.
- The KL reference is the supervised finetuned model, not the raw pretrained one.

#### Method

1. **Sample candidate summaries from several sources for the same post**: the current policy, the initial policy, the original references, and other baselines. Send pairs to labelers.
2. **Fit a reward model** to predict which was preferred.
3. **Optimize the policy with PPO against that reward, minus a KL penalty** against the supervised model.
4. **Repeat in large batches** rather than continuously, which is the change from the previous paper.

#### Metric

- **Win rate against the human reference summaries.** Every headline number is this, not an absolute quality score. The transfer evaluation on a news dataset uses a seven-point rating scale instead, a different instrument that is not comparable.
- Length control is done by fitting a logistic regression on policy identity and the log ratio of summary lengths, then reading off the value at equal length.

### Impact and innovation

- **It is the empirical result that made preference training the default**, because a 1.3B model beating a 13B one is an argument about cost, not just quality.
- **Its reward model scaling numbers set expectations for years**: doubling the data buys about 1.1 percent reward model accuracy, doubling the model buys about 1.8 percent.
- **The over-optimization figure and its printed sample** gave the field its canonical picture of what optimizing a proxy too hard looks like.

### Limitations and what could be improved

- **The heuristic embarrassment persists and gets worse.** On the news dataset, labelers significantly preferred the article's first three sentences to the human reference summaries, and the paper's own comment is that this "seems to call into question the need for abstractive summarization or sophisticated ML methods". Length-corrected, the heuristic still wins.
- **A third of the headline is length.** The paper controls for it, reports the corrected number, and leads with the uncorrected one.
- **Every headline result is a figure.** The paper has 29 numbered tables and none carries a main win rate. This is part of why its numbers are so often garbled.
- **The win rate is against a reference the paper elsewhere shows is weak.** Beating human reference summaries means less when a three-line heuristic also beats them.
- **What would improve it:** report length-controlled win rates as the primary numbers, and include one table of the main results so the paper can be cited without reading values off a plot.

---

## InstructGPT: the recipe becomes an assistant (March 2022)

### Citation

Ouyang et al., NeurIPS 2022 · [arXiv:2203.02155](https://arxiv.org/abs/2203.02155) · [supplementary material](https://github.com/openai/following-instructions-human-feedback)

**No training code, no weights, and no preference data were released.** The repository contains the model card, output samples, and the labeling instructions given to annotators. That last item is genuinely useful and more than most papers in this era provide.

### The question

Scale makes models more capable and not more useful. Can the preference loop make a model do what a person actually asked?

### Result

**The paper's answer:**

- **Three stages: demonstrate, compare, optimize.** Contractors write demonstrations of good behavior and the model is finetuned on them. The same contractors rank model outputs and a reward model is trained on the rankings. The model is then optimized against that reward model with a KL penalty. A fourth ingredient, mixing in the original pretraining objective, exists to claw back capability lost in stage three.

**What the evidence showed:**

- **Outputs from the 175B InstructGPT are preferred to 175B GPT-3 outputs 85 percent of the time**, plus or minus 3, and to few-shot GPT-3 71 percent of the time.
- **A 1.3B model's outputs are preferred to the 175B base model's.** This is the era's most repeated claim, and **no numeric win rate for it appears anywhere in the text.** It exists only as a plotted point.
- **There is a measurable capability cost.** The paper names it the alignment tax and reports regressions on reading comprehension, arithmetic reasoning, commonsense completion and translation.
- **Mixing pretraining back in does not fully repair it.** The paper states plainly that the mitigated model "still lags behind GPT-3" on three of those, with the per-dataset magnitudes in an appendix figure only.
- **Bias does not improve.** On two bias benchmarks "InstructGPT does not significantly improve over GPT-3".

### Mechanism

#### Data

- About 13,000 prompts for the demonstration stage, 33,000 for the reward model, and 31,000 for the reinforcement learning stage.
- Prompts come from the provider's own API traffic plus labeler-written ones.

#### Setup

- About 40 contractors hired through a freelancing platform and a labeling service, screened by a test on sensitive prompts and on agreement with the researchers.
- **Inter-annotator agreement is 72.6 percent plus or minus 1.5 among training labelers and 77.3 plus or minus 1.3 among held-out labelers.**
- GPT-3 at 1.3B, 6B and 175B. The reward model is 6B, because training a 175B reward model was unstable.

#### Method

1. **Collect demonstrations** of the desired behavior for a set of prompts and finetune the base model on them.
2. **Collect comparisons.** Labelers rank several model outputs per prompt, and a reward model is trained to predict the ranking.
3. **Optimize with PPO** against the reward model, with a per-token KL penalty against the stage-one model to limit drift.
4. **Add a pretraining-mixture term** to the objective, which exists specifically to reduce the benchmark regressions stage three causes.

#### Metric

- **Win rate on the provider's own API prompt distribution, judged by the same contractors who produced the training data.** All three of those conditions matter and all three are routinely dropped when the result is quoted.
- The comparison baseline for the headline figure is the 175B supervised model, not the base model, which is a fourth thing that gets dropped.

![Diagram of the three stages: supervised finetuning, reward model training, and reinforcement learning](https://arxiv.org/html/2203.02155v1/InstructGPT_Diagram3.1.png)

*Figure 2. Read the arrows in step 3: the person appears only in step 2, and everything after that is a model scoring a model.*

### Impact and innovation

- **It is the recipe ChatGPT shipped on**, and it made the three-stage pipeline the default for the following two years.
- **It moved the field's target from benchmark accuracy to user preference**, a change in what counts as progress and not just in method.
- **It published the labeling instructions**, the single most useful artifact for anyone trying to understand what the preference signal actually encodes.

### Limitations and what could be improved

- **The model is aligned to about 40 contractors and the paper says so.** It states the labelers are "mostly English-speaking people living in the United States or Southeast Asia hired via Upwork or Scale AI", that they were screened partly for agreement with the researchers, and that "we are aligning to our preferences, as the researchers designing this study". It also notes the customers whose prompts were used "are not representative of all potential or current users". This is more candour than the field usually offers and it bounds every number in the paper.
- **The most-quoted claim in the era has no number attached to it.** The 1.3B versus 175B result is a point on a plot. Anyone quoting a percentage for it is quoting something the paper does not contain, and the 85 percent figure frequently attached to it belongs to a different comparison.
- **The alignment tax is reported as an appendix figure.** The magnitudes of the regressions on four named benchmarks are not in the main body, which makes the cost of the method harder to weigh than its benefit.
- **The evaluation is circular in a specific way.** The people who wrote the training demonstrations, produced the preference labels, and judged the final outputs are the same screened pool. That is a reasonable engineering choice, and it means the win rate cannot distinguish better from more like what this pool was selected to prefer.
- **What would improve it:** an evaluation by judges with no involvement in training, and the alignment-tax numbers in a table in the main body.

---

## The length finding: replace the reward model with a ruler (October 2023)

### Citation

Singhal, Goyal, Xu and Durrett, COLM 2024 · [arXiv:2310.03716](https://arxiv.org/abs/2310.03716) · [code](https://github.com/PrasannS/rlhf-length-biases)

Numbers here are from the camera-ready version.

### The question

After preference training, models write longer answers and score better. Is the better anything more than the longer?

### Result

**The paper's answer:**

- **Mostly not, on two of three datasets.** Throw the learned reward model away, replace it with a function that scores an output by how close its length is to a target, run the identical pipeline, and see what you lose.

**What the evidence showed:**

- **A reward that is only a length target matches or beats standard preference training on two of three datasets**, scoring 59 against 58 on one and 64 against 63 on another, and losing 56 to 58 on the third, all against a 50 percent baseline.
- **Length explains 98 percent of the reward gain on one dataset and 73 percent on another.** On the third it explains under half, which is the case that breaks the thesis.
- **The trivial rule "prefer the longer answer" predicts human preference well above chance**, at 55.7, 59.6 and 63.1 percent on the three preference datasets.
- **Learned reward models correlate strongly with length**, at 0.72, 0.55 and 0.67 within batches of candidate outputs.
- **The length-only reward wins while producing shorter outputs than the longest-of-eight baseline**, which argues the KL penalty is forcing genuinely more informative text rather than padding.

| Simulated preference against the same model's supervised starting point | WebGPT | Stack | RLCD |
|---|---|---|---|
| Standard preference training | **58%** | 58% | 63% |
| Longest of eight supervised samples | 48% | 57% | 52% |
| **Length-only reward** | 56% | **59%** | **64%** |

### Mechanism

#### Data

- Three preference datasets with different provenance: long-form question answering with human labels, forum answers with upvote-derived labels, and dialogue with synthetically generated preferences.
- Mean response lengths differ by a factor of five across the three, from 45 to 236 tokens, which is why the effect size differs so much between them.

#### Setup

- Llama-7B throughout, with low-rank adapters, so this is an era-2 technique applied to an era-4 question.
- 500 held-out examples per task. Single runs, with no seed variance reported.

#### Method

1. **Bucket outputs by length** in 20-token bins and compare the reward before and after training within each bin, separating reward gained by getting longer from reward gained otherwise.
2. **Define a length-only reward**: score an output by one minus the relative distance of its length from a target, with the target set per dataset.
3. **Run the identical pipeline on that reward**, including the KL penalty.
4. **Add a control needing no training at all**: sample eight outputs from the starting model and keep the longest.
5. **Try to fix it** from both the reward-model side and the optimizer side, and report which interventions work.

#### Metric

- **Simulated preference win rate**, where a pool of twelve automated annotators picks between two outputs. The paper notes this judge has its own length bias, which cuts against its own headline, and says so.
- No human evaluation was run. The claim is about reward gain and simulated preference, not measured human preference.

### Impact and innovation

- **It made length the canonical example of a spurious feature** a reward model latches onto, and it is the direct motivation for the length-controlled evaluation metrics adopted the following year.
- **The length-only reward is the cleanest ablation in this era's literature**, because it removes the entire object under study and measures what survives.
- **One of its interventions is a positive result nobody quotes**: balancing the reward model for length reaches 57 percent against standard training on one dataset while producing outputs about 40 percent shorter, which shows length is not necessary for the gain.

### Limitations and what could be improved

- **One of three datasets contradicts the thesis** and the paper hedges rather than confronting it. Where over half the reward gain is not length, the length-only reward's margin is a single point.
- **The paper's summary overstates its own table.** The running text describes length as explaining 70 to 90 percent of the gain; the table gives 98, 47 and 73 percent. Cite the table.
- **The judge is length-biased and there is no human evaluation.** The paper is honest about this, and it means the headline is a claim about an automated preference simulator rather than about people.
- **The effect is specific to helpfulness objectives.** A harmlessness reward model in the appendix shows negative length correlation, and training against it does not lengthen outputs. That usefully bounds the finding and is easy to miss.
- **The length-only result depends on the KL penalty.** Removing it drops the length-only reward to 53, 58 and 51 percent, so the method is not purely length after all.
- **What would improve it:** a human evaluation on the same 500 examples, which would settle whether the automated judge is the source of the effect or merely its amplifier.

---

## Short entries

**Training a helpful and harmless assistant** (April 2022) · [arXiv:2204.05862](https://arxiv.org/abs/2204.05862) · [data](https://github.com/anthropics/hh-rlhf)
Bai et al. named the tension the era never resolved: preference models trained to evaluate one of helpfulness or harmlessness perform "much worse than chance" on the other. Agreement between researchers and crowdworkers is about 63 percent, roughly ten points below InstructGPT's. Its released preference dataset became the training data for nearly every open preference-tuning and direct-optimization paper that followed. Results are reported almost entirely as plotted Elo scores with no numeric tables, and the alignment tax it reports is severe below 13B and reverses above it. Repository archived read-only since June 2025.

**Constitutional AI** (December 2022) · [arXiv:2212.08073](https://arxiv.org/abs/2212.08073) · [code](https://github.com/anthropics/ConstitutionalHarmlessnessPaper)
Bai et al., a different paper from the above and constantly conflated with it, removed the human from the harm-labeling loop. A model critiques and revises its own harmful outputs against written principles, then produces its own preference labels for a second training phase. Only harmlessness labels are automated; helpfulness labels remain human, so this is half of learning from AI feedback rather than all of it. The 16 principles were written by the authors, who state they "were selected in a fairly ad hoc manner for research purposes, and were not carefully designed". Its real contribution is non-evasiveness: the model stops refusing and starts explaining. Repository archived read-only since June 2025, holding prompts and samples but no training code.

**Scaling laws for reward model overoptimization** (October 2022) · [arXiv:2210.10760](https://arxiv.org/abs/2210.10760)
Gao, Schulman and Hilton made overoptimization measurable by declaring one large reward model to be ground truth and training smaller proxies on its labels, so the true objective becomes a function you can evaluate for free at every step. Both best-of-N sampling and reinforcement learning show true reward rising, peaking and falling while proxy reward keeps climbing, and the two follow different functional forms. Its most useful negative result is that varying the KL penalty does not move the frontier at all; the penalty acts purely as early stopping. No code was released.

**Llama 2** (July 2023) · [arXiv:2307.09288](https://arxiv.org/abs/2307.09288)
Touvron et al. industrialized the recipe with 1,418,091 of their own comparisons and answered the helpfulness-harmlessness tension directly by training two separate reward models, "because helpfulness and safety sometimes trade off". Its margin-based ranking loss ablation is a good example of a small reported gain: the margin buys 1.6 points on clearly separable pairs and 0.5 or less on average, and the larger margin setting is worse than the smaller on ambiguous pairs. The preference data was not released.

**Open problems and fundamental limitations of RLHF** (July 2023) · [arXiv:2307.15217](https://arxiv.org/abs/2307.15217)
Casper et al., 32 authors, sorted the era's failure modes into problems with the human feedback, with the reward model, and with the policy, splitting each into tractable and fundamental. It contains no new experiments; every empirical claim is a citation. Its value is as an index. Note that the tractable-fundamental line is explicitly described as soft and several items marked fundamental are self-described as marginal. Published in TMLR, not NeurIPS, and often miscited.

**Understanding the effects of RLHF on generalisation and diversity** (October 2023) · [arXiv:2310.06452](https://arxiv.org/abs/2310.06452) · [code](https://github.com/facebookresearch/rlfh-gen-div)
Kirk et al. found preference training generalizes better than supervised finetuning out of distribution, with the advantage growing as the shift grows, while substantially reducing the diversity of outputs for a given input. It is the cleanest statement of what the era traded away. Its per-metric diversity numbers are reported only in figures.

---

## What this era established

Preference is cheaper than demonstration and captures things a written answer cannot, and a 1.3B model trained this way beat a 13B model trained the other way. That is a real result and it is why every assistant shipped since is built this way.

It also introduced a training signal nobody can read. The three papers that founded the line report the same failure in different forms: a Pong agent that volleys forever, a summarizer that copies whole sentences, a policy that produces fluent maximally offensive text because two signs were flipped. In each case the reward went up.

The instruments never recovered. Human summaries lose to their article's first three sentences. A reward with no quality signal at all, only a length target, matches the full pipeline on two of three datasets. Agreement among the people generating the ground truth runs from 38 to 77 percent depending on the paper and the comparison format. And the era's own scaling study showed that pushing harder against the proxy eventually anti-correlates with the thing it was imitating.

Two exits were available and the field took both. One is to delete the reward model, which era 5 does. The other is to replace the person with something that cannot be charmed, which era 6 does.

---

## Gaps and caveats in this section

- **Papers considered and left out.** Ibarz et al. 2018 combines demonstrations with preferences and strengthens the reward-hacking evidence; omitted because it is still not about language. Leike et al.'s reward-modeling agenda paper connects Christiano to Ziegler, and its identifier was not verified, so it is not cited here. The independent test of Constitutional AI's premise is omitted for budget; note its title changed between versions. Skalse et al. on defining reward hacking is theoretical reinforcement learning rather than language finetuning. Recursively summarizing books and the direct preference optimization paper both sit at this era's boundary; the latter is covered in era 5.
- **This era reports its results as figures more than any other.** InstructGPT's headline 1.3B claim, Stiennon et al.'s entire main result, both Anthropic papers' Elo comparisons, and Christiano et al.'s complete results exist only as plots. No numeral is quoted here from any of them.
- **Figure images could not be retrieved for most of this era.** Only the InstructGPT pipeline diagram is linked. Christiano et al., Stiennon et al., both Anthropic papers and Casper et al. either have no extractable figure files or were not resolved to a verified image, and are described in prose instead.
- **Two internal contradictions are reported and not resolved.** Ziegler et al. gives two different online-versus-offline margins in its introduction and its table, and its main text misdescribes which row of its agreement table it is quoting.
- **Agreement rates across this era are not comparable.** Ziegler et al. uses four-way comparisons where chance is 25 percent; Stiennon et al. and InstructGPT use pairwise where chance is 50. Quoting 38 percent next to 77 percent without that context makes the first look near-random when it is not.
- **Artifact availability is unusually poor.** Christiano et al. has no official code, InstructGPT released no training code or weights, Llama 2 released no preference data, and Gao et al. released nothing. Of the papers here only the Anthropic dataset, Ziegler et al., Stiennon et al., Kirk et al. and Singhal et al. have retrievable artifacts, and two of those are archived read-only.
- **Numbers extracted once rather than cross-checked**: Llama 2's margin-loss ablation rows, and the three within-batch length correlations in Singhal et al.

[Back to overview](README.md) · [Next: the recipe leaves the lab](05-the-recipe-leaves-the-lab.md)
