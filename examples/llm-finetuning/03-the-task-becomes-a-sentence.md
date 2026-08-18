[Back to overview](README.md) · [Previous: the update shrinks to a file](02-the-update-shrinks-to-a-file.md)

# Era 3: The task becomes a sentence

GPT-3 argued that finetuning was a limitation to be removed: make the model big enough and you can just ask it. The answer was to keep finetuning but change what you finetune on, rewriting hundreds of existing datasets as plain-English instructions and measuring whether the model could then do task types it had never been trained on. It worked, an 11-billion-parameter model beat a 175-billion one, and by the end of the era the field had also published that its evaluation instruments could be beaten by a parameter-free heuristic.

**Words used throughout this page**

- **Instruction tuning**: finetuning one model on many tasks, each phrased as a natural-language request, so that it generalizes to requests it has not seen.
- **Zero-shot**: the model is given only the instruction, with no worked examples.
- **Few-shot, or in-context learning**: the model is given a handful of worked examples in the prompt, with no weight updates.
- **Held-out task**: a task excluded from training and used to test generalization. The papers define this differently and the difference is large.
- **Prompt template**: a rule for turning a dataset record into an input string and a target string.
- **ROUGE-L**: an overlap score measuring the longest shared subsequence between generated text and a reference. It rewards copying.
- **Rank classification**: scoring a multiple-choice task by comparing the model's likelihood of each candidate answer, rather than letting it generate freely.

Papers are ordered by first submission date.

---

## Natural Instructions: give the model the crowdworkers' instruction sheet (April 2021)

### Citation

Mishra, Khashabi, Baral and Hajishirzi, ACL 2022 · [arXiv:2104.08773](https://arxiv.org/abs/2104.08773) · [code](https://github.com/allenai/natural-instructions-v1)

The dataset URL printed in the paper no longer resolves. The repository above does.

### The question

When a dataset is built, crowdworkers are handed a page of instructions telling them how to do the task. Could a model read that same page and do the task, having never been trained on it?

### Result

**The paper's answer:**

- **Use the crowdsourcing instructions themselves as the task description, in a fixed schema.** Split each multi-step crowdsourcing job into minimal subtasks and normalize every instruction into named fields: a title, a definition, things to avoid, points of emphasis, positive examples, negative examples, and explanations for each.

**What the evidence showed:**

- **Instructions are worth 19 ROUGE-L points.** A 140-million-parameter BART model goes from 13 to 32 on held-out tasks, on the random split.
- **That 140M model beats GPT-3 175B by 8 points** on the same split, 32 against 24, at roughly one thousandth the size.
- **The gain shrinks sharply as the held-out split gets stricter**, from 19 points on the random split to 11 when a whole task category is held out.
- **On the strictest split GPT-3 wins outright**, 33 against BART's 17. The small-model victory holds on the easy splits and inverts on the hard one.
- **Negative examples, one of the schema's most expensive fields, make things worse.** Removing them improves BART from 32 to 35, and improves GPT-3 175B from 24 to 44.

| Held-out protocol | BART 140M, no instructions | BART 140M, full instructions | GPT-3 175B, full instructions |
|---|---|---|---|
| Random split | 13 | **32** | 24 |
| Leave one category out | 6 | 17 | **33** |
| Leave one dataset out | 37 | **51** | 22 |
| Leave one task out | 20 | **56** | 33 |

### Mechanism

#### Data

- 61 tasks and 193,000 instances, derived from 9 existing datasets by splitting their crowdsourcing pipelines into steps.
- Six task categories: question generation, answer generation, classification, incorrect answer generation, minimal text modification, and verification.
- Each instruction averages 4.9 positive and 2.2 negative examples.

#### Setup

- BART at 140 million parameters, finetuned for 3 epochs. GPT-3 at 175 billion, not finetuned, with output capped at 16 generated tokens.
- Four different held-out protocols, which is unusual and is what makes the paper's own results interpretable.

#### Method

1. **Take the crowdsourcing instructions** used to build each source dataset, rather than writing new task descriptions.
2. **Split multi-step jobs into minimal subtasks**, so each task has one instruction and one input-output shape.
3. **Normalize into the named-field schema** and concatenate the fields as text in front of each instance.
4. **Train on some tasks and evaluate on others**, under four increasingly strict definitions of what counts as held out.

#### Metric

- **ROUGE-L**: overlap with the reference by longest common subsequence. Every task, including classification, is scored this way, so a classification task gets partial credit for partially overlapping label text.
- GPT-3's 16-token output cap directly depresses its score on long-output tasks, which makes the small-model comparison less clean than it looks.

### Impact and innovation

- **It reframed a task as a document with a typed schema** rather than a labeled dataset, which is the format every later instruction corpus inherited.
- **It created the held-out-task evaluation protocol** that FLAN, T0 and Super-NaturalInstructions all adopted in stricter forms.
- **Its four-way split design is better science than most of what followed**, because it shows the effect size depends entirely on which definition of unseen you use.

### Limitations and what could be improved

- **The headline comes from the weakest of the four splits.** The random split lets tasks from the same source dataset appear in both training and evaluation. The paper reports the stricter numbers plainly; secondary sources quote the 19-point figure without the qualifier.
- **The schema's most expensive fields are the ones that hurt.** Negative examples with written explanations require annotation effort per task and cost up to 20 ROUGE-L points for GPT-3. The paper reports this as surprising and leaves them in the recommendation.
- **Two of six task categories barely respond at all.** Verification never exceeds 11 in any configuration and sits at 7 both with and without instructions.
- **A table caption disagrees with its own contents.** The parenthetical gains are described as absolute improvements over the no-instruction baseline; arithmetically the ones on the model rows are relative gains over a different row. Quote the raw values, not the parentheticals.
- **The ceiling is far away and the paper says so:** task-specific models average 66 against this approach's best of 32.
- **What would improve it:** report the leave-one-category split as the headline, since it is the only one matching what later papers mean by unseen, and drop the fields the ablation shows are harmful.

---

## FLAN: instruction tuning gets a name, and a scale threshold (September 2021)

### Citation

Wei et al., ICLR 2022 · [arXiv:2109.01652](https://arxiv.org/abs/2109.01652) · [code](https://github.com/google-research/flan)

Five arXiv versions with material changes. The headline count went from 19 of 25 to 20 of 25 between v1 and v2 because of a corrected evaluation split rather than a better model. The terminology changed from tasks to datasets and task clusters, and the negative results on commonsense reasoning and coreference were moved from the main body to the appendix.

### The question

Can a model be trained to follow instructions in general, so that it handles a whole category of task it has never seen, and beat a much larger model that is merely prompted?

### Result

**The paper's answer:**

- **Finetune on many datasets phrased as instructions, holding out entire task clusters rather than individual datasets.** To evaluate on the inference cluster, no inference dataset appears anywhere in training. This is a strictly harder test than prior work used, and it is what makes the generalization claim mean something.

**What the evidence showed:**

- **Zero-shot FLAN at 137B beats zero-shot GPT-3 175B on 20 of 25 datasets**, and beats few-shot GPT-3 on 10 of them.
- **The instruction wrapping is worth 8 to 18 points**, not the multitask training alone. Finetuning on the same datasets with no template scores 37.3 on a four-cluster average against 55.2 with natural instructions.
- **Below about 8 billion parameters, instruction tuning makes the model worse** at unseen tasks. The crossover sits between 8B and 68B, and nothing in between was tested.
- **It does not help where the task already resembles pretraining.** On seven commonsense reasoning and coreference tasks, FLAN beats its own untuned base model on only three.
- **More instruction templates barely matter.** Adding datasets per cluster improves held-out performance by almost 10 percent; adding templates per dataset has a negligible effect that disappears once there are four datasets per cluster.

| Four-cluster zero-shot average | Score |
|---|---|
| Finetuned with natural instructions (FLAN) | **55.2** |
| Finetuned with the dataset name as the prompt | 46.6 |
| Finetuned with no template at all | 37.3 |

### Mechanism

#### Data

- 62 publicly available datasets, grouped into twelve task clusters: inference, commonsense, sentiment, paraphrase, closed-book question answering, structured-to-text, translation, reading comprehension, coreference, summarization and others.
- Ten instruction templates written by hand per dataset, including up to three that invert the task.

#### Setup

- The base model is LaMDA-PT at 137 billion parameters, a decoder-only model pretrained on 2.49 trillion tokens. FLAN is that model instruction-tuned. It is not a T5 model, and Flan-T5 is a different, later paper.
- Scale ablation at 422M, 2B, 8B, 68B and 137B.
- **One model is trained per evaluated cluster**, because the held-out definition requires it. The single name FLAN covers several separately trained models.

#### Method

1. **Group the datasets into task clusters** by what kind of thing they ask for.
2. **Write ten natural-language templates per dataset**, with answer options enumerated inline.
3. **To evaluate a cluster, train on every cluster except that one**, and repeat for each cluster you want to evaluate.
4. **Evaluate zero-shot**, reporting the mean over templates plus a best-template number.

#### Metric

- Accuracy or exact match per dataset, with F1 for a few. Options are enumerated in the template and the model's free generation is scored against them, so this measures whether an unmodified decode lands on the right string.

![Bar chart showing instruction tuning helping large models and hurting small ones](https://arxiv.org/html/2109.01652v5/scale-ablation-held-out-only.png)

*Figure 7. The lines cross. Below 8B the instruction-tuned model is worse on unseen tasks than the model it started from, which is the opposite of the paper's headline and is reported plainly.*

### Impact and innovation

- **It converted instruction tuning from a research protocol into the default step after pretraining**, and gave it the name people use.
- **The held-out-cluster protocol is the strictest in the era** and became the standard other papers were measured against.
- **The scale threshold shaped two years of practice**, by telling everyone this technique was for large models and discouraging work below the line.

### Limitations and what could be improved

- **A single name covers several models.** Evaluating twelve clusters means twelve separately instruction-tuned 137B models. The "20 of 25" framing reads as one artifact and is not.
- **The negative result was moved to the appendix between versions.** Commonsense reasoning and coreference, where FLAN helps on only three of seven tasks, were in the main body of v1. That is the paper's most important boundary condition and it became less visible over time.
- **The scale-threshold figure has no numeric table behind it.** The crossover is read off a plot and the per-size values are not printed.
- **The template diversity that motivates the method turns out not to matter.** The paper wrote ten templates per dataset to avoid overfitting to any one phrasing, then measured that template count has a negligible effect. What matters is dataset diversity and having an instruction at all.
- **What would improve it:** test between 8B and 68B so the threshold is a number rather than an interval, and report the per-cluster model count next to the headline.

---

## T0: the same effect, sixteen times smaller and fully public (October 2021)

### Citation

Sanh et al., ICLR 2022 · [arXiv:2110.08207](https://arxiv.org/abs/2110.08207) · [code](https://github.com/bigscience-workshop/t-zero) · [prompts](https://github.com/bigscience-workshop/promptsource) · [data](https://huggingface.co/datasets/bigscience/P3)

Forty authors, four marked as equal contributors. The prompt collection has its own paper, PromptSource, at [arXiv:2202.01279](https://arxiv.org/abs/2202.01279).

### The question

FLAN needed 137 billion parameters and a proprietary base model. Is the effect a property of enormous scale, or of the training data, and can it be reproduced with everything released?

### Result

**The paper's answer:**

- **It is mostly the data, and prompt diversity is the active ingredient.** Collect many prompts per dataset from many contributors, deliberately varying in style, and train an ordinary encoder-decoder on the mixture.

**What the evidence showed:**

- **T0 at 11B matches or beats every GPT-3 model on 9 of 11 held-out datasets**, a sixteenfold size difference, with weights, prompts and data all released.
- **It beats GPT-3 on every inference dataset**, which is the category the untuned base model does not handle.
- **The two losses are Winogrande and HellaSwag**, and the HellaSwag failure has an awkward cause: removing the instruction entirely moves the median from 33.65 to 57.93.
- **Prompt diversity helps robustness and dataset count does not.** Going from 1 to about 8 prompts per dataset raises the median on 9 of 11 datasets and narrows the spread on 8. Adding more datasets raises medians but narrows the spread on only 1 of 5.
- **The 3B version does not reproduce the result.** On Winogrande it scores 50.51 against the untuned baseline's 50.71, and on one inference split 33.33 against 33.75. It is worse than doing nothing on both.

| Held-out dataset, median across prompts | Untuned T5+LM 11B | T0 3B | T0 11B |
|---|---|---|---|
| Winogrande | 50.71 | 50.51 | **60.46** |
| HellaSwag, with instruction | not reported | not reported | 33.65 |
| HellaSwag, instruction removed | not reported | not reported | **57.93** |

### Mechanism

#### Data

- P3, the Public Pool of Prompts: 2,073 prompts across 177 datasets, about 11.7 per dataset, collected from 36 contributors at 24 institutions in 8 countries through a web editor and an open call.
- T0 trains on 39 datasets with about 8 prompts each. Two larger variants add more.

#### Setup

- The base model is T5 in its language-model-adapted form at 11B, the same checkpoint family prompt tuning used.
- Held-out groups are four whole task types: inference, coreference, word sense disambiguation and sentence completion.
- Checkpoint selection uses training-dataset validation splits only, never the held-out sets.

#### Method

1. **Rewrite every dataset record through a prompt template** that maps its fields to an input string and a target string.
2. **Collect many templates per dataset from many people**, with the only guideline being that the result is grammatical and understandable, and with stylistic diversity encouraged.
3. **Mix everything and finetune with ordinary maximum likelihood**, capping large datasets so they do not dominate.
4. **Evaluate on the four held-out task types**, reporting the median across all prompts and the spread, with no prompt selection.

#### Metric

- **Accuracy via rank classification**: score each candidate answer by the model's likelihood and pick the highest. Cheap and reliable, and it presupposes a candidate answer set, which is exactly the assumption Super-NaturalInstructions later refuses to make.
- Reporting the median and spread across prompts rather than a best prompt is the paper's most useful methodological contribution.

### Impact and innovation

- **It made instruction data an artifact anyone could build**, and P3 is the direct ancestor of every open instruction dataset that followed.
- **It showed the effect does not require a frontier lab's base model**, which is what let the technique spread.
- **Reporting prompt variance rather than a best prompt** set a standard the field mostly failed to keep.

### Limitations and what could be improved

- **The paper's own measurement undercuts the baseline it is compared against.** Re-running GPT-3 on one inference task with the paper's ten prompts gives 58.8 percent for the prompt matching the published one, below the 63.5 originally reported, and roughly random guessing for the other nine, median 52.96. The comparison model's published number is a best case, and this paper is where you can find that out.
- **The HellaSwag result argues against the era's premise.** Deleting the instruction improves that task by 24 points. If instructions are what teach generalization, that should not happen.
- **The claim is 11B-specific.** At 3B the method is at or below the untuned baseline on two held-out datasets. The recipe is not scale-free and the headline never carries the size.
- **A stated trend disagrees with the paper's own table.** The text says the median rises on all five held-out datasets as the dataset count grows; two of those five fall in the table, one by 16 points.
- **Rank classification flatters everyone.** Restricting the model to a fixed candidate set removes most of the ways an instruction-following model can fail, and no free-generation evaluation is reported.
- **What would improve it:** the same evaluation run as free generation, and the 3B numbers reported next to the 11B ones rather than in an appendix.

---

## Super-NaturalInstructions: 1,600 tasks, and a baseline that should not work (April 2022)

### Citation

Wang et al., EMNLP 2022 (pages 5085 to 5109) · [arXiv:2204.07705](https://arxiv.org/abs/2204.07705) · [code](https://github.com/allenai/natural-instructions)

The title changed between versions. arXiv v1 is "Benchmarking Generalization via In-Context Instructions on 1,600+ Language Tasks"; the camera-ready and current listing are "Super-NaturalInstructions: Generalization via Declarative Instructions on 1600+ NLP Tasks". Same paper, same identifier. The dataset URL printed in the paper no longer resolves.

### The question

If you scale the instruction corpus by a factor of twenty-six and evaluate as open-ended generation rather than multiple choice, how far does instruction-following actually transfer?

### Result

**The paper's answer:**

- **Scale the task count, simplify the schema, and evaluate by generation rather than by ranking candidates.** The paper explicitly criticizes the ranking protocol T0 and FLAN used, and scores everything as free text against a reference.

**What the evidence showed:**

- **An 11B model beats a 175B one by 9.9 ROUGE-L points**, 62.0 against InstructGPT's 52.1 on 119 unseen English tasks, and the multilingual variant wins by 13.3 on 35 non-English tasks.
- **A parameter-free heuristic nearly matches the 175B models.** Copying the output of a random demonstration scores **50.3 on the cross-lingual track against GPT-3 175B's 51.3 and InstructGPT's 52.8.** It does no computation on the input at all.
- **A second trivial baseline ties a supervised oracle on some categories.** Copying the input verbatim scores 87 on grammar error correction against the fully supervised upper bound's 88.
- **Explanations hurt.** Adding them costs 1.7 ROUGE-L. The paper's claim that negative examples "help a little bit" is not supported by its own table, where the two settings score identically at 54.3.
- **The metric flatters the winner.** Under human judgment, InstructGPT 175B edges out the 3B model, 64.6 against 64.1, even though ROUGE-L puts the 3B model ahead by 2.2.

| Method | English | Cross-lingual |
|---|---|---|
| Copy the instance input | 14.2 | 5.4 |
| **Copy a random demonstration's output** | 28.5 | **50.3** |
| GPT-3 175B | 45.0 | 51.3 |
| InstructGPT 175B | 52.1 | 52.8 |
| Tk-Instruct 11B | **62.0** | not reported |
| Supervised upper bound | 74.3 | 94.0 |

### Mechanism

#### Data

- 1,616 tasks across 76 task types, 55 languages and 33 domains, with 576 non-English tasks and about 5 million instances. The commonly quoted "76 languages" is wrong: 76 is the task-type count.
- Assembled by 88 contributors through a public repository, with one to two expert reviewers per contribution and four to six review rounds each.
- The schema is deliberately simpler than its predecessor: a definition, positive examples, and negative examples, each with a short explanation.

#### Setup

- Tk-Instruct is T5 meta-trained on the corpus, evaluated from small through 11B. The default encoding is the definition plus two positive examples, with no negatives and no explanations.
- Held out are 12 manually chosen task categories, 154 evaluation tasks, split into English and cross-lingual tracks. Any training task from the same source dataset as a test task is dropped, leaving 757 English training tasks.
- All analysis uses the 3B checkpoint except the model-size study.

#### Method

1. **Collect tasks through an open repository** with automated checks and expert peer review, rather than by converting one lab's dataset collection.
2. **Serialize the instruction fields to text** and prepend them to the instance.
3. **Hold out whole task categories**, and additionally remove any training task sharing a source dataset with a test task.
4. **Score everything as open-ended generation**, refusing the candidate-ranking protocol used by the era's other papers.
5. **Report trivial baselines alongside the models**, which is the paper's most valuable choice and the part nobody quotes.

#### Metric

- **ROUGE-L** across all 1,616 tasks, chosen for breadth. It averages a lexical overlap score across binary classification, span extraction, rewriting and free generation, so one number conflates getting a label right with copying enough tokens.
- The paper concedes the problem: on rewriting and error-correction tasks, copying the input scores well. Its defence is that the ranking correlates with accuracy, and the human evaluation shows a rank flip that the correlation hides.

### Impact and innovation

- **It turned instruction-following into a benchmark with a held-out protocol and a public corpus**, which is the premise the entire open instruction-tuning wave was built on.
- **It showed task diversity substitutes for model size.** A large model trained on 757 tasks matches a 3B model trained on 128, which is a genuine and useful tradeoff.
- **It published its trivial baselines**, which is why we know what the era's metric was measuring.

### Limitations and what could be improved

- **The benchmark's headline is undermined by its own baseline row.** A zero-parameter copier reaching within one point of GPT-3 175B on the cross-lingual track means the aggregate is not measuring what the paper wants it to measure. The paper prints this and moves on.
- **The metric and the human evaluation disagree about who won.** A correlation of 0.998 computed over five points hides a rank flip between the 3B model and InstructGPT.
- **The most annotation-expensive schema fields are net negative.** Explanations cost 1.7 points, and negative examples are flat on the diagonal and slightly worse on average.
- **Almost everything saturates immediately.** Training instances peak at 64 per task and then decline; positive examples saturate at two and reverse at four. Only the task count keeps helping.
- **Contamination is unquantified for the main comparison.** InstructGPT's training data is unavailable, so the 9.9-point win is against a model whose overlap with the evaluation set cannot be checked. The paper raises this itself.
- **What would improve it:** report per-category scores against the trivial baselines as the primary result, so categories where copying wins are visibly excluded from the headline.

---

## Self-Instruct: the model writes its own training data (December 2022)

### Citation

Wang et al., ACL 2023 · [arXiv:2212.10560](https://arxiv.org/abs/2212.10560) · [code](https://github.com/yizhongw/self-instruct) · [data](https://huggingface.co/datasets/yizhongw/self_instruct)

Figure and table numbering differ between the December 2022 preprint and the camera-ready. Numbers here are from the camera-ready.

### The question

Every instruction corpus so far was built by people, at large expense. Could a language model generate its own instruction data and train on it?

### Result

**The paper's answer:**

- **Bootstrap from a small seed set.** Prompt the model with a few existing instructions, have it write new ones, have it write inputs and outputs for them, filter out near-duplicates, add the survivors to the pool, and repeat.

**What the evidence showed:**

- **A 175B model finetuned on its own output improves by 33.1 ROUGE-L**, from 6.8 to 39.9 on the Super-NaturalInstructions evaluation.
- **That lands 0.9 points behind InstructGPT**, which was trained on human demonstrations and human preference labels.
- **Roughly 46 percent of the generated training data is defective.** Inspection of 200 sampled instructions finds 92 percent describe a valid task, 79 percent have an appropriate input, and only 58 percent have a correct output. All fields are valid in 54 percent.
- **The gain nearly vanishes when real task data exists.** With in-domain supervision available, Self-Instruct adds 2.1 points, from 49.5 to 51.6.
- **More generated data stops helping well before the corpus is exhausted.** Improvement plateaus after about 16,000 instructions out of 52,000.

| Model | Size | Super-NaturalInstructions ROUGE-L |
|---|---|---|
| GPT-3, untuned | 175B | 6.8 |
| T0 | 11B | 33.1 |
| **GPT-3 with Self-Instruct** | 175B | **39.9** |
| InstructGPT-001 | 175B | 40.8 |
| GPT-3 with in-domain training | 175B | 49.5 |
| GPT-3 with Self-Instruct plus in-domain training | 175B | **51.6** |

### Mechanism

#### Data

- 175 human-written seed tasks, 25 classification and 150 not, written by the authors and colleagues.
- The loop produces 52,445 instructions and 82,439 instances.

#### Setup

- The base model is GPT-3 in its untuned form, finetuned on its own generations through the provider's API.
- Two evaluations: the Super-NaturalInstructions held-out set scored by ROUGE-L, and 252 newly written user-oriented instructions scored by people on a four-level scale.

#### Method

1. **Sample eight instructions as in-context examples**, six from the human seed set and two from previously generated ones, and ask the model to continue the list.
2. **Classify each new instruction** as classification or not, using a few-shot prompt, because the two need different generation orders.
3. **Generate instances.** For non-classification tasks, generate the input first and then the output. For classification tasks, generate the class label first and then an input for it, because generating input first biased the data toward one dominant label.
4. **Filter.** Keep a new instruction only if its ROUGE-L similarity to every existing instruction is below 0.7. Drop instructions containing words the model cannot act on, such as image or graph, and drop instances where the output merely repeats the input.
5. **Add survivors to the pool and repeat.**

#### Metric

- **ROUGE-L** on the held-out benchmark, with the same limitations as the previous paper.
- **A four-level human rating** on the 252 new instructions: valid and satisfying, acceptable with minor imperfections, relevant but with significant errors, or irrelevant.

![Diagram of the bootstrapping loop from seed tasks through generation and filtering back to the task pool](https://arxiv.org/html/2212.10560v2/data_generation_pipeline_v6.png)

*Figure 2. The arrow returning to the task pool is the whole idea. Everything downstream of it trains on text the previous iteration produced.*

### Impact and innovation

- **It removed people from the instruction-data loop**, and three months later Alpaca turned the same recipe into an open model for a few hundred dollars of API calls.
- **The similarity-threshold filter became standard practice** in synthetic data generation.
- **It is the direct cause of the next era's economics.** Once instruction data could be generated, the barrier to post-training a model dropped to the cost of API calls.

### Limitations and what could be improved

- **The method's value is not what the headline suggests.** A 33-point gain over an untuned base model and a 2.1-point gain when real data is available are the same technique measured against two reference points. The second is the one that tells you whether to use it.
- **An output error rate of 42 percent is reported and not treated as a problem.** The paper's own reading is that instruction tuning teaches format rather than knowledge, which is consistent with the Min et al. finding below, and which implies the technique cannot teach anything the base model does not already know.
- **The strongest version of the method is not self-instruction at all.** Generating outputs with a stronger instruction-tuned model instead of the base model gives a further large jump. That is distillation from a better teacher, and it is the thing era 5 discovered has a hard ceiling.
- **The plateau at 16,000 examples is not reconciled with the released 52,000.** The corpus that shipped is more than three times the size at which the paper measured saturation.
- **What would improve it:** report the with-supervision delta in the abstract, and separate the self-generation result from the stronger-teacher result rather than presenting them as one method.

---

## Short entries

**GPT-3** (May 2020) · [arXiv:2005.14165](https://arxiv.org/abs/2005.14165)
The claim this era answers. Brown et al. frame task-specific finetuning as a limitation to be removed and decline to finetune at all, while conceding that few-shot results "have so far been much worse than state-of-the-art fine-tuned models". On the SuperGLUE suite, GPT-3 175B few-shot averages 71.8 against 89.0 for finetuned state of the art, and beats a finetuned 340M BERT-large on only four of eight tasks, scoring at chance on one. Its weak points, inference and reading comprehension, are exactly the categories FLAN and T0 later target.

**Scaling instruction-finetuned language models** (October 2022) · [arXiv:2210.11416](https://arxiv.org/abs/2210.11416)
Chung et al. scale the recipe to 1,836 tasks including chain-of-thought data, taking PaLM 540B up 9.4 percent on average and reaching 75.2 on a five-shot exam benchmark, and release the Flan-T5 checkpoints that made the technique usable by everyone. Frequently miscited as a 2022 conference paper; it is a JMLR 2024 journal paper. Flan-T5 is this paper, not FLAN.

**The Flan Collection** (January 2023) · [arXiv:2301.13688](https://arxiv.org/abs/2301.13688) · [code](https://github.com/google-research/FLAN/tree/main/flan/v2)
Longpre et al. ablate which design decisions actually produce the gains, finding that mixing zero-shot and few-shot templates, inverting inputs, and balancing the task mixture each help a different evaluation. Its own headline claim of a 2 percent gain "in all settings" is contradicted by its table, where removing few-shot templates improves two zero-shot columns. It also reports the era's most useful stopping rule: held-in performance peaks around 200 tasks and declines as more are added.

**Rethinking the role of demonstrations** (February 2022) · [arXiv:2202.12837](https://arxiv.org/abs/2202.12837) · [code](https://github.com/Alrope123/rethinking-demonstrations)
Min et al. replace the labels in in-context examples with random ones and find performance drops only 0 to 5 percent absolute across twelve model configurations, averaging 2.6 on classification. The result is drastically oversimplified in circulation: removing the label space costs direct models 5 to 16 points, out-of-distribution inputs cost 3 to 16, and breaking the input-label pairing makes demonstrations no better than none. Generation tasks are explicitly untested. Read carefully it says format and output space carry the signal, which is the license the synthetic-data era needed.

**Alpaca** (March 2023) · Stanford CRFM blog post, no arXiv paper exists
Taori et al. applied Self-Instruct to LLaMA 7B using 52,000 demonstrations generated by a stronger instruction-tuned model, winning 90 of 179 blind comparisons against that teacher, for under $500 of API calls and under $100 of finetuning. Anyone citing an Alpaca arXiv identifier is citing a different paper, usually AlpacaFarm or AlpacaEval. It is the moment the recipe left the lab, and its consequences belong to era 5.

---

## What this era established

Instruction tuning works, for a reason narrower than the framing suggests. The measured contribution is the natural-language wrapping and the diversity of datasets, not the number of templates, not the explanations, and not the negative examples. Two of the schema's most expensive fields are net negative in the papers that introduced them.

The size claim is real and conditional. An 11B model beats a 175B one on unseen task categories; the same recipe at 3B is at or below the untuned baseline, and below 8B it actively hurts. Every headline in this era carries a model size that is usually dropped when the result is repeated.

What forces the next era is the evaluation. By the end of it the field had published, in its own benchmark papers, that a zero-parameter heuristic copying a random demonstration's output scores within one point of GPT-3 175B, that copying the input ties a supervised oracle on some categories, and that the aggregate overlap metric disagrees with human judgment about which model is better. If the yardstick can be beaten by a copier, the thing to change is not the training data. It is what you optimize against.

---

## Gaps and caveats in this section

- **Papers considered and left out.** OPT-IML is the main contemporaneous rival collection and appears only as a comparison row; its identifier was not verified. Unnatural Instructions is a direct Self-Instruct contemporary that also removes people from the data loop, omitted for budget. MetaICL, CrossFit and ExT5 are multitask precursors doing few-shot transfer rather than zero-shot instruction, so they sit outside the era's thesis. The papers rebutting Min et al. on ground-truth labels are named in that entry's caveat and were not verified against their own pages.
- **PromptSource is treated as infrastructure** for T0 rather than as a separate anchor, though it has its own verified paper.
- **Two headline claims rest on plots with no numeric tables.** FLAN's scale threshold and T0's per-prompt comparison figure are both plots. The crossover interval is quoted; no per-size numeral is.
- **Version disagreements are unusually severe in this era.** FLAN's count changed from 19 to 20 of 25 between versions because of an evaluation-split correction, its terminology changed, and its negative results moved to the appendix. Super-NaturalInstructions has different titles on arXiv v1 and the camera-ready. Self-Instruct's figure numbering differs between preprint and camera-ready. The Flan Collection states both 1,873 and 1,836 tasks two lines apart.
- **Internal inconsistencies found and not resolved.** Natural Instructions' table caption describes its parentheticals as absolute gains when they are arithmetically relative to a different row. T0's text claims a trend across five datasets that two of those five contradict in its own table. Super-NaturalInstructions says negative examples help where its table shows no change.
- **Two dataset URLs printed in papers no longer resolve**, for Natural Instructions and Super-NaturalInstructions. The repositories linked above do.
- **Figure coverage is thin.** Only FLAN and Self-Instruct have retrievable figure images. T0, Super-NaturalInstructions, the Flan Collection and Min et al. have arXiv HTML containing no figure image files at all, confirmed by inspecting the raw markup rather than by guessing filenames.
- **One magnitude is deliberately not quoted.** Self-Instruct's improvement when outputs come from a stronger teacher rather than the base model is described qualitatively in the paper. The direction is reported here; the size is not.

[Back to overview](README.md) · [Next: preference replaces the label](04-preference-replaces-the-label.md)
