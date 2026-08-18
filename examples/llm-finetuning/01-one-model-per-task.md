[Back to overview](README.md)

# Era 1: One model per task

Pretraining produced a single reusable model, and the field immediately spent that gain by making a separate full copy of it for every task. The recipe became universal within a year. Two things about it went unmeasured for four: the storage it consumed, and how often it failed outright.

**Words used throughout this page**

- **Pretraining**: training a model on raw text with no task in mind, usually by predicting hidden or next words. Done once, expensively.
- **Finetuning**: continuing to train that model on a labeled task. In this era it updated every weight and produced a new full copy.
- **Feature-based use**: the alternative. Freeze the pretrained model, feed its outputs into a small task model. No copy of the big model is made.
- **GLUE**: nine English sentence-classification tasks reported as one average. The era's scoreboard.
- **F1**: the harmonic mean of precision and recall, used where a plain accuracy count would mislead.
- **Random restart**: rerunning finetuning with a different random seed and data order. It matters because the outcome varies a lot.
- **Majority baseline**: the score you get by always predicting the most common label. The floor any real method must clear.
- **Ablation**: removing one component of a method to see what it was contributing.

Papers are ordered by first submission date.

---

## ULMFiT: finetuning made stable enough to be worth doing (January 2018)

### Citation

Howard and Ruder, ACL 2018 (pages 328 to 339) · [arXiv:1801.06146](https://arxiv.org/abs/1801.06146) · [code](https://nlp.fast.ai/ulmfit)

Two authors, not "et al.". Five arXiv versions: the comment field records that the denominator in the learning-rate equation was wrong before v5, so any reimplementation should be taken from v5.

### The question

Computer vision had a standard move by 2017: download a pretrained model, adapt it, get a good classifier. Why did text classification still start from scratch every time?

### Result

**The paper's answer:**

- **Finetuning a pretrained language model was already possible; it was unstable, and three scheduling tricks fixed it.** The contribution is not the pretrain-then-finetune idea, which Dai and Le published in 2015. It is a recipe that stops the pretrained knowledge being destroyed in the first few updates.

**What the evidence showed:**

- **Error on IMDb sentiment classification fell to 4.6 percent**, against 5.9 for the previous best and 8.2 for CoVe. The model is a 3-layer AWD-LSTM, not a transformer.
- **The gains are very uneven**: 23.7 percent relative error reduction on AG News and 18.2 on Yelp binary, but 4.8 on DBpedia and 2.0 on Yelp full.
- **On TREC-6 the result is not significant, and the paper says so**: "our improvement is not statistically significant, due to the small size of the 500-examples test set."
- **The headline uses two full models per task.** A forward and a backward language model are pretrained separately, a classifier is finetuned for each, and predictions are averaged. The ablations use one direction only, so 4.6 and the ablation figure of 5.00 are not comparable.

| Dataset | ULMFiT error | Previous best | Relative reduction |
|---|---|---|---|
| IMDb | **4.6** | 5.9 | 22% |
| AG News | **5.01** | 6.57 | 23.7% |
| Yelp binary | **2.16** | 2.64 | 18.2% |
| DBpedia | **0.80** | 0.84 | 4.8% |
| Yelp full | **29.98** | 30.58 | 2.0% |
| TREC-6 | 3.6 | 3.9 | not significant |

### Mechanism

#### Data

- Pretraining on WikiText-103: 28,595 preprocessed Wikipedia articles, 103 million words.
- Six classification datasets, from TREC-6 (5,500 examples, 6 classes) to Yelp full (650,000 examples, 5 classes).
- Ablations run on IMDb, TREC-6 and AG only, with 10 percent of training data split off for validation.

#### Setup

- AWD-LSTM: embedding size 400, 3 layers, 1,150 hidden units per layer. The paper never states a total parameter count.
- Adam with the first momentum term set to 0.7 rather than the usual 0.9, batch size 64.
- No seed counts and no error bars anywhere in the paper, including the ablations.

#### Method

1. **Pretrain a language model** on WikiText-103. Done once, reused for everything.
2. **Finetune that language model on the target task's unlabeled text**, using two tricks. **Discriminative finetuning** gives each layer its own learning rate, tuned for the last layer and divided by 2.6 for each layer below, on the argument that lower layers hold more general information and should move less. **Slanted triangular learning rates** ramp the rate up over the first 10 percent of updates and decay it linearly over the rest, so the model commits to a region early and then refines.
3. **Add a classifier and finetune it with gradual unfreezing.** Unfreeze the last layer, train one epoch, unfreeze the next layer down, repeat. Layers accumulate in the thawed set rather than being trained one at a time.
4. **Repeat all of this for a backward language model** and average the two classifiers.

#### Metric

- **Test error rate**: the percentage of documents given the wrong label. Lower is better.
- The ablation tables report validation error on the held-out 10 percent, so they cannot be read against the headline table.

![Learning rate rising sharply then decaying slowly over training iterations](https://arxiv.org/html/1801.06146v5/images/lr_plot.png)

*Figure 2. The asymmetry is the point: a short ramp up, then a long slow decay. This schedule was copied far more widely than the rest of the paper.*

### Impact and innovation

- **It made full finetuning reliable enough to be the default**, which is what let BERT present finetuning as a solved detail nine months later.
- **The schedule outlived the architecture.** Slanted triangular rates and gradual unfreezing carried into transformer finetuning long after AWD-LSTMs were abandoned.
- **The low-data result set the framing for everything after.** With 100 labeled examples, ULMFiT matched training from scratch on 10 to 20 times more data, and with unlabeled data included, 50 to 100 times more.

### Limitations and what could be improved

- **Two of six headline results are close to nothing and one is explicitly not significant.** The abstract claims error reductions of "18-24% on the majority of datasets". Three of six land in that band. DBpedia at 4.8 percent, Yelp full at 2.0, and a null result on TREC-6 are the other half.
- **The recommended recipe loses to a simpler variant on one of three ablation datasets.** On AG News, freezing plus cosine annealing scores 5.29 and freezing plus slanted rates scores 5.35, against 5.38 for the full recommendation. The paper's hedge, that cosine annealing underperforms on smaller datasets, is true and does not rescue the recommendation on the dataset where it lost.
- **On TREC-6, plain language model finetuning is worse than not doing it at all**, 6.54 against 6.38. The paper reports this as motivation for the extra tricks, which is fair, and it is also the first published sign that the era's core operation is not reliably positive.
- **No variance is reported anywhere.** A paper whose entire contribution is stabilizing finetuning gives no seed counts and no error bars, two years before the instability literature made that the central question.
- **What would improve it:** the ablations rerun over multiple seeds with intervals, and reported on test rather than validation, so the recipe's components could be separated from run-to-run noise.

---

## BERT: the recipe becomes universal, and quietly measures its own cost (October 2018)

### Citation

Devlin et al., NAACL-HLT 2019 (pages 4171 to 4186), Best Long Paper · [arXiv:1810.04805](https://arxiv.org/abs/1810.04805) · [code](https://github.com/google-research/bert)

The repository resolves and is public, with no active development for years. Two versions: v1 in October 2018, v2 in May 2019 as the camera-ready, which added the SQuAD 2.0 and SWAG sections. The abstract's GLUE score of 80.5 and the results table's average of 82.1 are different quantities, discussed below.

### The question

Every pretrained language model of the time read text in one direction, or glued a forward and a backward model together after the fact. What would it take to pretrain a model that sees both sides of every word at once, and adapt it to any task by adding one output layer?

### Result

**The paper's answer:**

- **Mask out some words and train the model to fill them in.** This lets every layer attend in both directions during pretraining, which a left-to-right objective forbids. Add next-sentence prediction for sentence-pair tasks, then finetune all parameters end to end per task.

**What the evidence showed:**

- **BERT-large (340M parameters) reached a GLUE test average of 82.1**, against 75.1 for OpenAI GPT, with the largest single-task gains on CoLA (60.5 against 45.4) and RTE (70.1 against 56.0).
- **On SWAG it scored 86.3**, above the expert human number of 85.0 and below the five-annotation human number of 88.0, with human performance measured on 100 samples.
- **The result that undercuts the era is in this paper.** On named entity recognition, freezing BERT-base entirely and training a small randomly initialized network on its outputs reaches **96.1 development F1, against 96.4 for finetuning all 110 million weights.** The paper's own phrasing is "only 0.3 F1 behind fine-tuning the entire model."
- **BERT is not state of the art on one of the eleven tasks it claims.** On CoNLL-2003 entity recognition test F1 it scores 92.8, below CSE at 93.1.

| CoNLL-2003 entity recognition | Dev F1 | Test F1 |
|---|---|---|
| Finetune all of BERT-large (340M) | **96.6** | 92.8 |
| Finetune all of BERT-base (110M) | 96.4 | 92.4 |
| Frozen BERT-base, concatenate last four layers | **96.1** | not reported |
| Frozen BERT-base, embeddings only | 91.0 | not reported |
| CSE (Akbik et al. 2018) | not reported | **93.1** |

The feature-based rows have no test column in the paper, so the frozen-versus-finetuned comparison exists only on the development set.

### Mechanism

#### Data

- Pretraining on BooksCorpus (800 million words) plus English Wikipedia (2,500 million words).
- GLUE task sizes range from RTE at 2,500 training examples to MNLI at 392,000. That spread matters, because the instability documented later concentrates at the small end.
- SQuAD 1.1: 100,000 crowdsourced question and answer pairs. SWAG: 113,000 four-way completion problems.

#### Setup

- BERT-base: 12 layers, hidden size 768, 110M parameters. BERT-large: 24 layers, hidden size 1024, 340M parameters.
- Pretraining took 4 days, on 16 TPU chips for base and 64 for large.
- Finetuning: batch size 32, 3 epochs, learning rate chosen per task from four candidates on the development set.
- **Repetitions are reported inconsistently.** Two tables state 5 random restarts. The GLUE results are a single submission per model to the evaluation server, and the number of restarts behind them is never given.

#### Method

1. **Pretrain with masked language modeling.** Hide a fraction of tokens and predict them. Of the tokens selected, 80 percent are replaced with a mask symbol, 10 percent with a random token, and 10 percent left alone, because the mask symbol never appears at finetuning time and the model should not come to depend on it.
2. **Pretrain with next-sentence prediction** at the same time, classifying whether the second segment followed the first.
3. **For each task, attach one output layer** and finetune every weight. For question answering the only new parameters are two vectors, one marking answer starts and one marking ends.
4. **Store the result.** Each task keeps its own separate finetuned copy.

#### Metric

- **GLUE average**: the mean of eight task scores, excluding one problematic task, where the per-task metric is accuracy except for CoLA (Matthews correlation, which corrects for chance on an unbalanced grammaticality judgment) and STS-B (rank correlation with human similarity ratings).
- **SQuAD exact match and F1**: whether the predicted span matches a gold answer exactly, and how much it overlaps at the token level.
- The 80.5 in the abstract is the official leaderboard score. The 82.1 in the results table is the paper's own average and excludes a different task. Both are correct and they are not the same number.

### Impact and innovation

- **It made "download the checkpoint, finetune every weight, get state of the art" the default operation in NLP**, which is the practice that created the storage problem era 2 was invented to solve.
- **Eleven tasks meant eleven full copies.** The paper states the fact plainly, as an architectural description: "Each downstream task has separate fine-tuned models, even though they are initialized with the same pre-trained parameters." It draws no conclusion from it.
- **The pretraining objective was copied more than the finetuning procedure**, and masked language modeling remains the standard encoder objective.

### Limitations and what could be improved

- **The paper measures the case against its own central practice and does not read it that way.** A frozen model comes within 0.3 F1 of a fully finetuned one on entity recognition. The paper presents this as evidence that BERT's representations are flexible. Read the other direction, it is the first published measurement of how little full finetuning buys, and it sat there for four years before the parameter-efficient literature made the same argument at scale.
- **The cost sentence is about time and silent on storage.** "All of the results in the paper can be replicated in at most 1 hour on a single Cloud TPU" is true, and it is about wall clock. The word storage does not appear in the paper. The disk cost of eleven 340-million-parameter checkpoints is never named.
- **Best-of-N selection on the development set is reported as a single test number.** The paper says finetuning "was sometimes unstable on small datasets, so we ran several random restarts and selected the best model on the Dev set". Several is not a number, the GLUE restart count is never given, and no correction is applied for having selected a maximum.
- **A "state of the art on eleven tasks" claim includes a task where it is not.** Entity recognition test F1 of 92.8 sits below CSE's 93.1.
- **What would improve it:** report the restart count and the full distribution for every GLUE task, and give the feature-based rows a test column so the frozen-versus-finetuned comparison stands on the same footing as the headline.

---

## To tune or not to tune: the question nobody was asking (March 2019)

### Citation

Peters, Ruder and Smith, RepL4NLP workshop at ACL 2019 (pages 7 to 14) · [arXiv:1903.05987](https://arxiv.org/abs/1903.05987)

No code repository is named in the paper or on the proceedings page.

### The question

Everyone had settled on updating all the weights. Is that actually better than freezing the model and training something small on its outputs, and does the answer depend on which pretrained model you have?

### Result

**The paper's answer:**

- **There is no universal answer, and the choice depends on the pretrained model more than on the task.** The paper frames this as depending on the similarity between the pretraining and target tasks, and its own table shows the split tracking architecture at least as cleanly.

**What the evidence showed:**

- **With ELMo, freezing wins on every sentence-pair task**, by 3.2 points on MNLI, 3.3 on SICK-E, 2.8 on SICK-R and 1.3 on MRPC.
- **With BERT, finetuning wins on the same tasks**, by 6.7 on MRPC, 4.2 on STS-B and 2.3 on SICK-R.
- **On single-sentence tasks it is a wash for both.** Entity recognition moves 0.2 either way, and BERT's flagship sentence-pair task, MNLI, shows a difference of exactly zero.

| Test scores | ELMo frozen | ELMo finetuned | BERT frozen | BERT finetuned |
|---|---|---|---|---|
| Entity recognition | 91.7 | **91.9** | 92.2 | **92.4** |
| Sentiment | **91.8** | 91.2 | 93.0 | **93.5** |
| MNLI | **79.6** | 76.4 | 84.6 | 84.6 |
| MRPC | **76.0** | 74.7 | 78.1 | **84.8** |
| STS-B | **75.9** | 75.5 | 82.9 | **87.1** |

### Mechanism

#### Data

- Seven tasks spanning entity recognition, sentiment, natural language inference, paraphrase detection and semantic similarity. Dataset sizes are in the supplement and are not stated in the body.

#### Setup

- Two pretrained models chosen to differ in architecture: ELMo, a two-layer recurrent model, and BERT-base, a twelve-layer transformer.
- Per-task hyperparameter search on both sides, so neither regime is handicapped.
- Seed counts are not reported.

#### Method

1. **Fix two adaptation regimes.** Feature extraction freezes the pretrained weights, extracts representations from all layers, learns a weighted mix of them, and feeds that into a task-specific architecture. Finetuning updates all pretrained weights under a minimal output layer.
2. **Cross those two regimes with two pretrained models** so that adaptation method and pretraining objective can be separated.
3. **Search hyperparameters per task per regime** rather than reusing one recipe.
4. **Follow up with probing classifiers** on each BERT layer to ask where the task-relevant information sits.

#### Metric

- Accuracy for sentiment, paraphrase and inference; span F1 for entity recognition; correlation with human ratings for the similarity tasks. Higher is better in every column.

### Impact and innovation

- **It is the first controlled measurement that full finetuning is not universally right**, and it is the paper T5 cites when it opens its own comparison of finetuning alternatives.
- **It established the frozen-versus-finetuned comparison as a thing you run**, rather than an assumption you inherit.
- **The layer-mixing setup it used for the frozen condition** became standard practice for feature-based use of transformers.

### Limitations and what could be improved

- **The paper's stated explanation is weaker than its own data.** It argues the choice depends on similarity between pretraining and target tasks. The table shows ELMo negative on every sentence-pair task and BERT positive on the same tasks with identical target data, which is a statement about architecture, not similarity. The paper acknowledges the architectural reading and does not commit to it.
- **The largest single gap is measured against a weak reference.** The 6.7 point MRPC win for finetuning is over a frozen number of 78.1, which is low in absolute terms, so part of that gap is the quality of the frozen model's task architecture rather than a property of freezing.
- **It is a workshop paper with no released code and no reported seed counts**, in a subfield that within a year would show seed variance of the same magnitude as the effects being measured.
- **What would improve it:** the same grid rerun over multiple seeds with a third pretrained model of a fourth architecture, which would settle whether the split is architectural.

---

## T5: the ablation that priced the alternatives (October 2019)

### Citation

Raffel et al., JMLR volume 21, 2020 · [arXiv:1910.10683](https://arxiv.org/abs/1910.10683) · [code](https://github.com/google-research/text-to-text-transfer-transformer)

The repository resolves and is not archived. Four arXiv versions, the latest in 2023.

### The question

If you must keep a separate copy of the model per task, can you get away with training only a slice of the weights instead?

### Result

**The paper's answer:**

- **You can on some tasks and not others, and the paper recommends against it.** Under one fixed pretraining recipe, the alternatives to full finetuning lose on every benchmark tested, by a little on classification and a lot on translation.

**What the evidence showed:**

- **Adapters lose 1.7 to 2.8 points on GLUE and 7.1 to 11.0 on SuperGLUE**, depending on their width.
- **On translation the loss is severe.** At the narrowest setting, adapters lose 21.9 BLEU on English to French.
- **On question answering they nearly match.** The narrowest adapter scores 79.32 exact match against 80.88 for full finetuning, a gap of 1.56.
- **Gradual unfreezing costs under a point on most tasks**, 0.78 on GLUE and 0.57 on SuperGLUE, and the paper reports it also provided a speedup it does not quantify.
- **One row of the table is unusable.** The widest adapter setting is numerically identical to a much narrower one across all seven columns, in both the arXiv and the published renderings. The top of the width range is effectively unreported.

| Finetuning method | GLUE | SQuAD | SuperGLUE | English to French |
|---|---|---|---|---|
| All parameters | **83.28** | **80.88** | **71.36** | **39.82** |
| Adapters, narrowest | 80.52 | 79.32 | 60.40 | 17.88 |
| Adapters, mid width | 81.54 | 79.18 | 64.30 | 33.98 |
| Gradual unfreezing | 82.50 | 79.17 | 70.79 | 39.02 |

### Mechanism

#### Data

- The comparison spans GLUE, SuperGLUE, CNN/Daily Mail summarization, SQuAD, and three translation directions. The breadth is the point: it is what exposes the difference between classification and generation.

#### Setup

- The ablation model is the T5 baseline at about 220 million parameters, pretrained on C4 and finetuned for a fixed number of steps.
- One run per cell. No seed replication is reported for this table.
- **The table reports no trained-parameter counts.** Any per-row parameter figure quoted for it comes from somewhere else.

#### Method

1. **Insert adapter layers after each feed-forward block**, and train only the adapters and the layer normalization parameters. The inner width is the swept hyperparameter.
2. **Or apply gradual unfreezing**, adapted to an encoder-decoder by unfreezing encoder and decoder in parallel from the top down, splitting finetuning into twelve episodes. The shared input and output embedding matrices are updated throughout and never frozen.
3. **Compare both against updating everything**, under one pretraining recipe so the comparison is clean.

#### Metric

- **GLUE and SuperGLUE averages** across their constituent tasks, **exact match** on SQuAD, **BLEU** on translation with a fixed tokenization, and one **ROUGE** variant on summarization.
- Using one number per benchmark family hides which constituent task moved, which matters most for SuperGLUE where the adapter losses are largest.

### Impact and innovation

- **It is the negative result the next era had to overturn.** At 220 million parameters, adapters cost real accuracy, so one full copy per task stayed the default until model scale made copies unaffordable.
- **It is the only place in the pre-PEFT literature where these alternatives are benchmarked head to head under one pretraining recipe**, which is what makes the comparison worth anything.
- **The text-to-text framing it introduced** made every task a generation task, which is the format instruction tuning later exploited.

### Limitations and what could be improved

- **A duplicated table row makes the paper's own conclusion unsupported at the top of the range.** The text argues that higher-resource tasks need a larger adapter width; that trend is demonstrated only up to the mid setting, whose SuperGLUE and translation scores remain far below full finetuning. The widest setting's real numbers are not in the paper.
- **Gradual unfreezing is bolded as best on SuperGLUE at 70.79 while full finetuning scores 71.36.** The formatting says one thing and the number says another.
- **A wall-clock win is claimed and never quantified.** Gradual unfreezing "did provide some speedup" is the entire report of the benefit that would justify the accuracy cost.
- **One run per cell, on a table whose differences are sometimes under a point**, in a paper published the same year the field discovered that BERT finetuning has multi-point seed variance.
- **What would improve it:** rerun the table with the widest setting corrected, multiple seeds, and the trained-parameter count per row, which would make it directly comparable to the era 2 papers that cite it.

---

## The instability was measurable all along (2020)

### Citation

Three distinct papers, constantly conflated. Dodge et al., [arXiv:2002.06305](https://arxiv.org/abs/2002.06305), February 2020, arXiv preprint with no peer-reviewed venue. Mosbach, Andriushchenko and Klakow, [arXiv:2006.04884](https://arxiv.org/abs/2006.04884), ICLR 2021 · [code](https://github.com/uds-lsv/bert-stable-fine-tuning). Zhang et al., [arXiv:2006.05987](https://arxiv.org/abs/2006.05987), ICLR 2021 · [code](https://github.com/asappresearch/revisit-bert-finetuning).

All three study BERT-large. Mosbach states he confirmed BERT-base is stable, so none of these results describe the smaller model.

### The question

Rerun the same BERT finetuning recipe with a different random seed and you can get a very different score. How big is that effect, what causes it, and what fixes it?

### Result

**The paper's answers, one each:**

- **Dodge et al.: the seed alone is worth several points, and both parts of it matter.** Weight initialization and data ordering contribute comparably, and running many restarts and keeping the best buys large apparent gains.
- **Zhang et al.: the cause is a missing term in the optimizer everyone copied.** The widely used BERT optimizer omits Adam's bias-correction step, which overestimates update sizes early in training, which is exactly the region small datasets never leave.
- **Mosbach et al.: the cause is vanishing gradients, and neither catastrophic forgetting nor small data explains it.** Failed runs have flat training loss and vanishing gradients in the lower layers.

**What the evidence showed:**

- **The mean of the standard recipe on RTE is below the majority baseline.** BERT-large over 25 seeds averages **50.9 accuracy against a majority baseline of 53.0**. The average run of the field's default procedure was worse than always guessing.
- **On CoLA the same recipe has a standard deviation more than half its mean**, 45.6 plus or minus 25.6, against a trivial baseline of 0.
- **48 percent of RTE runs land under 55 percent accuracy** over 50 seeds, in Zhang et al.'s measurement.
- **Seed search alone beat published results by up to 7.3 points.** Dodge et al. report RTE at 77.3 against a published 70.0 for the same model and recipe.
- **The fix is cheap and the fixed recipe is worse at the top end.** Mosbach's recipe takes RTE from 50.9 to 67.3 and cuts the spread, and its maximum of 71.1 is below the 74.4 reached by the method it replaces.

| BERT-large, 25 seeds | RTE mean | RTE std | RTE max | CoLA mean | CoLA std |
|---|---|---|---|---|---|
| Standard recipe | **50.9** | 4.5 | 67.5 | 45.6 | 25.6 |
| Mixout | 65.3 | 7.9 | **74.4** | 51.9 | 20.9 |
| Bias correction, 20 epochs | **67.3** | **2.7** | 71.1 | **62.1** | **1.8** |

The RTE majority baseline is 53.0 and the CoLA trivial baseline is 0.

### Mechanism

#### Data

- The small GLUE tasks are where this happens: RTE at about 2,500 training examples, MRPC at 3,700, CoLA at 8,600. Zhang et al. additionally downsample every task to 1,000 examples to test whether size is the cause.

#### Setup

- BERT-large uncased throughout, 340 million parameters. Mosbach also runs RoBERTa-large and ALBERT.
- Seed counts differ and are frequently swapped between the papers: Dodge runs 625 per task for three tasks and 225 for a fourth, 2,100 in total; Mosbach runs 25; Zhang runs 20 generally and 50 for the bias-correction study.
- Zhang et al. split their own test sets from the validation data rather than reporting validation numbers, which is why their absolute values differ from the other two.

#### Method

1. **Separate the two things a seed controls.** Dodge et al. cross weight initialization against data order, running every combination, and find both contribute about equally.
2. **Diagnose the optimizer.** Zhang et al. show the standard implementation drops Adam's bias-correction lines and that the resulting bias ratio only converges after many iterations, so small datasets spend their whole run in the biased region.
3. **Rule out the folk explanations.** Mosbach et al. reset the top layers of failed runs and recover the pretrained model's language modeling ability, which argues against catastrophic forgetting; and they match iteration counts on downsampled data, which recovers the original variance and argues against small data.
4. **Name the mechanism.** Failed runs show flat training loss and vanishing gradients in the bottom layers.
5. **Propose the baseline**: bias correction on, small learning rate, and 20 epochs instead of 3.

#### Metric

- **Standard deviation of the final score across seeds** is the stability measure. A **failed run** is defined as one whose final accuracy is at or below the majority classifier.
- **Matthews correlation** on CoLA is zero for any constant or random predictor, so the trivial baseline there is exactly 0 rather than approximately so.

### Impact and innovation

- **It made reporting mean and variance over seeds a norm** rather than an option.
- **Zhang et al. found a copied-forward implementation defect** behind a phenomenon the field had been explaining with theory, and set the precedent of re-evaluating claimed fixes under a corrected baseline.
- **Mosbach et al. reframed instability as an optimization problem with a cheap fix**, which is the baseline later parameter-efficient methods had to clear.

### Limitations and what could be improved

- **The stable recipe is worse for anyone doing what the field actually did.** Its maximum on RTE is 3.3 points below the method it replaces. If you run best-of-N and report the maximum, which was standard practice, the stability fix costs you.
- **The fix costs about 6.7 times the finetuning compute**, 20 epochs against 3, and the recommendation is explicitly restricted to small datasets.
- **Zhang et al.'s named contribution is largely subsumed by training longer.** Their re-initialization trick and simply training more epochs land within noise of each other on about half their cells, and on CoLA training longer alone is better.
- **The refutation of catastrophic forgetting rests on three failed runs.** That is a small evidential base for a sweeping negative claim about a widely believed mechanism.
- **None of the three demonstrates the effect on BERT-base**, and Mosbach states he confirmed base is stable. The era's instability is a large-model phenomenon and is often quoted as if it were general.
- **What would improve it:** a single study running all three diagnoses on one grid of models and sizes, reporting both mean and best-of-N so that the tradeoff between stability and peak is priced rather than argued.

---

## Short entries

**GPT-1** (June 2018) · no arXiv identifier exists; OpenAI technical report only
Radford et al. established the decoder-only pretrain-then-finetune recipe and is BERT's direct comparison point, scoring 75.1 on the GLUE test average against BERT-large's 82.1. Its own ablation reports that the auxiliary language modeling objective it recommends lowers the average across smaller datasets, which is an early instance of the era's habit of publishing ablations that contradict the recommendation.

**RoBERTa** (July 2019) · [arXiv:1907.11692](https://arxiv.org/abs/1907.11692)
Showed that BERT was substantially undertrained and that removing next-sentence prediction, training longer on more data, and using larger batches recovers most of the gains attributed to later architectural work. It belongs here because it made the pretraining recipe, not the finetuning recipe, the thing that moved the numbers.

**STILTs** (November 2018) · [arXiv:1811.01088](https://arxiv.org/abs/1811.01088)
Phang et al. insert an intermediate finetuning stage on a data-rich task before the target task, and report large gains on the small GLUE tasks. It supplies the baseline numbers Dodge et al. later beat with seed search alone, which is the cleanest illustration of how much of this era's reported progress was inside seed variance.

**Semi-supervised sequence learning** (November 2015) · [arXiv:1511.01432](https://arxiv.org/abs/1511.01432)
Dai and Le pretrained a language model and finetuned it on classification three years before ULMFiT, reaching 7.64 percent error on IMDb against ULMFiT's 4.6. ULMFiT cites it as the origin of the idea it stabilized. It predates the era window and is the answer to who did it first.

---

## What this era established

The recipe worked, it took the state of the art nearly everywhere, and it left two bills unpaid.

The first is storage, and the paper that created the problem states the fact without drawing the conclusion: each task keeps its own full copy. Eleven tasks, eleven copies of 340 million parameters. Nobody costed it, because the framing was about training time, and training time was genuinely cheap.

The second is reliability. By 2020 three separate groups had measured that the default procedure, on the small tasks where it was most often applied, had an average below the majority baseline and a spread wide enough to swallow most published improvements. The cause turned out to be a missing bias-correction term in the reference optimizer, copied forward into every implementation.

The finding that forces the next era is neither of those. It is the entity recognition table in the BERT paper, where a frozen model comes within 0.3 F1 of a fully finetuned one, and the T5 table, where adapters come within 1.6 exact match on question answering. Both were published by papers arguing for full finetuning. Both say the same thing: most of those 340 million updated weights were not doing anything.

---

## Gaps and caveats in this section

- **Papers considered and left out.** ELMo is the canonical feature-based alternative and is the counterpoint to this era rather than a member of it; it appears only as a baseline. XLNet, ALBERT and ELECTRA are pretraining papers whose finetuning procedure is BERT's, so they add nothing to this era's argument. Mixout, the stability fix both Mosbach and Zhang benchmark against, appears only inside their tables. GPT-1 is a short entry rather than an anchor because it has no arXiv record to verify against and its numbers here come from BERT's comparison table.
- **ULMFiT's total parameter count is not in the paper.** The architecture dimensions are given and the total is never stated, so no figure is quoted here rather than computed.
- **BERT's GLUE restart count is not in the paper.** "Several" is all it says; only two tables specify five.
- **BERT's feature-based rows have no test column**, so the frozen-versus-finetuned comparison quoted here is development-set only, as the paper reports it.
- **Peters et al. report no dataset sizes and no seed counts** in the body, and name no code repository.
- **T5's alternative-finetuning table has a duplicated row** at the widest adapter setting, verified identical across two independent renderings. It is a defect in the published table, not a rendering artifact, and it means that setting is unreported.
- **Dodge et al. has no peer-reviewed venue.** A stray keyword line in the rendered text is a style-file artifact and is not a publication claim.
- **No figure images exist for BERT, Peters et al., T5, or any of the three instability papers.** The rendered HTML for BERT contains no figure images at all. Rather than guess filenames, those papers are described in prose here.
- **Numbers extracted once rather than cross-checked**: ULMFiT's low-shot multipliers, and the Peters et al. per-task rows other than the five in the table above.

[Back to overview](README.md) · [Next: the update shrinks to a file](02-the-update-shrinks-to-a-file.md)
