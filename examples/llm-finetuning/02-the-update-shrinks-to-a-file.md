[Back to overview](README.md) · [Previous: one model per task](01-one-model-per-task.md)

# Era 2: The update shrinks to a file

Freeze the pretrained model and train something small next to it. Over three years the trained fraction fell from 3.6 percent of the model to under 0.01, the per-task artifact went from a 350 GB checkpoint to a 35 MB file, and on classification almost nothing was lost. The papers disagree about where the small thing should live, and the audit that settled the disagreement also found where the whole approach stops working.

**Words used throughout this page**

- **Parameter-efficient finetuning (PEFT)**: adapt a model by training a small number of new or selected parameters while the pretrained weights stay frozen.
- **Adapter**: a small trainable network inserted inside each transformer layer.
- **Soft prompt**: trainable vectors glued to the input. They live in the same space as word embeddings but correspond to no actual word.
- **Rank**: how many independent directions a matrix spans. A low-rank matrix can be written as two skinny matrices multiplied together, which is why it is cheap to store.
- **Frozen**: excluded from gradient updates. A frozen weight is shared across every task rather than copied per task.
- **Bottleneck dimension**: the width of the narrow middle layer in an adapter. The knob that trades size against accuracy.
- **BLEU**: an overlap score for generated text against a reference, counting matching word sequences, from 0 to 100. Used for translation.
- **ROUGE**: the same idea for summarization, measuring overlap with a reference summary.
- **Merging**: folding a trained update back into the frozen weights so the deployed model has its original shape and speed.

Papers are ordered by first submission date. The ordering matters here, because each paper is a response to a cost the previous one left in place.

---

## Adapters: freeze the backbone, insert a bottleneck (February 2019)

### Citation

Houlsby et al., ICML 2019 (PMLR volume 97, pages 2790 to 2799) · [arXiv:1902.00751](https://arxiv.org/abs/1902.00751) · [code](https://github.com/google-research/adapter-bert)

The repository is archived and read-only. The arXiv abstract claims full finetuning is matched to within 0.4 percent; the ICML camera-ready abstract says 0.8 percent for the same experiment. Table 1 supports 0.4. Both numbers circulate.

### The question

If solving nine tasks means storing nine copies of BERT, can one frozen copy serve all nine, with each task carrying only a small file of its own?

### Result

**The paper's answer:**

- **Insert two small trainable networks into every transformer layer and freeze everything else.** Each projects the layer's output down to a narrow bottleneck, applies a nonlinearity, and projects back up, with a skip connection around it. Initialize them near zero so the model starts as an exact copy of the pretrained one.

**What the evidence showed:**

- **A GLUE test average of 80.0 against 80.4 for full finetuning on BERT-large (340M parameters)**, training 3.6 percent of parameters per task.
- **Solving all nine GLUE tasks costs 1.3 times the pretrained model's parameters, against 9.0 times for full finetuning.** This is the first number in the field that prices the era-1 practice.
- **On SQuAD question answering, adapters at 2 percent of parameters reach 90.4 F1 against 90.7 for full finetuning.**
- **Adapters lose on six of the nine GLUE tasks.** The 0.4 average is a net figure over wins and losses, and the largest single loss is 1.8 points on MNLI.
- **The headline depends on searching the bottleneck size per task.** Fixing it at 64 for every task gives 79.6, and costs 2.8 points on RTE.

| Method | Total params for all 9 tasks | Trained per task | GLUE average |
|---|---|---|---|
| Full finetuning, BERT-large | 9.0x | 100% | **80.4** |
| Adapters, size searched 8 to 256 | **1.3x** | 3.6% | 80.0 |
| Adapters, size fixed at 64 | 1.2x | 2.1% | 79.6 |

### Mechanism

#### Data

- GLUE: nine English sentence classification tasks, from RTE at 2,500 training examples to MNLI at 392,000.
- A further 17 classification datasets, spanning 900 to 330,000 training examples and 2 to 157 classes, used to check the method is not tuned to GLUE.
- SQuAD v1.1: 100,000 questions answered by marking a span of a paragraph.

#### Setup

- BERT-large (24 layers, 340M parameters) for GLUE; BERT-base (12 layers, 110M) for the other 17 datasets.
- Bottleneck sizes 8, 64 and 256, with the learning rate swept over three values.
- The hyperparameter that carries the result is the bottleneck size, searched per task for the headline number.

#### Method

1. **Insert two adapters per transformer layer**, one after the attention projection and one after the feed-forward block, both placed before the residual addition and layer normalization.
2. **Shape each adapter as a bottleneck**: project from the model width down to a small width, apply a nonlinearity, project back up, and wrap it in its own skip connection.
3. **Initialize the projections near zero**, from a Gaussian with standard deviation 0.01 truncated at two standard deviations. Combined with the skip connection this makes the adapter compute almost exactly the identity at the first step, so inserting it does not disturb the pretrained model.
4. **Train the adapters, the layer normalization parameters, and the classification head.** Freeze everything else.
5. **Ship the adapter weights per task**, and keep one copy of the frozen model.

#### Metric

- **GLUE average**: the mean of nine task scores from the official evaluation server, where the per-task metric varies (accuracy for most, Matthews correlation for CoLA, correlation with human ratings for STS-B).
- The average hides the per-task spread, which is where the losses are.

![Two heatmaps showing accuracy drop when adapters are removed from layer spans](https://arxiv.org/html/1902.00751v2/mnli_ablation_heatmap.png)

*Figure 6. Removing any single layer's adapters costs at most about 2 percent, and removing them from the lowest five layers on MNLI barely registers. Roughly a fifth of the inserted parameters are not clearly earning their place.*

### Impact and innovation

- **It set the template the era follows**: freeze the backbone, train a small inserted module, ship a per-task file.
- **It put a number on the storage problem** BERT had created and not costed, in the form of 9.0x against 1.3x.
- **The near-identity initialization became standard practice**, including in LoRA's zero-initialized second matrix.

### Limitations and what could be improved

- **A cheaper baseline beats the proposed method on the 17-dataset suite.** Variable finetuning, which just trains some layers, scores 74.0 against 73.3 for adapters and 73.7 for full finetuning. The paper reports it without engaging with it, and it is awkward for a paper arguing that inserted modules are the right answer.
- **The 0.4 point headline is a searched result presented as a property of the method.** Per-task bottleneck search is a real cost the parameter accounting does not include, and the fixed-size number is 0.8 points worse.
- **Everything is classification.** GLUE, 17 more classification sets, and extractive question answering. Generation is untested, and generation is where He et al. later found the method's limits.
- **Five architectural variants are reported as not helping**, including placing adapters in parallel rather than in series. Parallel insertion was later shown by He et al. to be the better design, which suggests that ablation was underpowered rather than conclusive.
- **What would improve it:** report the fixed-bottleneck result as the headline and the searched result as an upper bound, and add one generation task.

---

## Prefix-tuning: move the trainable object out of the weights (January 2021)

### Citation

Li and Liang, ACL-IJCNLP 2021 (pages 4582 to 4597) · [arXiv:2101.00190](https://arxiv.org/abs/2101.00190) · [code](https://github.com/XiangLi1999/PrefixTuning)

Two authors, not "et al.". The repository resolves and is not archived. It bundles a modified copy of the transformers library rather than depending on a released version.

### The question

An adapter still changes what happens inside the model. Could you leave the model completely untouched and steer it by prepending something to the input instead?

### Result

**The paper's answer:**

- **Prepend trainable vectors that supply keys and values at every layer, and freeze the model entirely.** The vectors sit at virtual positions in front of the real sequence. Every real token attends to them, at every layer, so they steer the computation without any weight being edited.

**What the evidence showed:**

- **On table-to-text generation, 0.1 percent of parameters beats full finetuning.** GPT-2 medium (345M) scores 69.7 BLEU on E2E against 68.2 for full finetuning, and GPT-2 large (774M) scores 70.3 against 68.5.
- **On unseen categories the gap is large.** On WebNLG with GPT-2 medium, prefix-tuning scores 45.6 BLEU on categories held out of training, against 27.7 for full finetuning.
- **On summarization it loses at both budgets**, and the paper's own table caption says so. At 0.1 percent of parameters it is 2.20 ROUGE-L behind; getting within 1.20 takes twenty times more parameters.
- **The mechanism is the multi-layer part, not the prepending.** Restricting the trainable vectors to the input embedding layer drops E2E BLEU from 69.7 to 62.2.

| XSum summarization, BART-large | ROUGE-1 | ROUGE-2 | ROUGE-L |
|---|---|---|---|
| Full finetuning | **45.14** | **22.27** | **37.25** |
| Prefix-tuning, 2% of parameters | 43.80 | 20.93 | 36.05 |
| Prefix-tuning, 0.1% of parameters | 42.92 | 20.03 | 35.05 |

### Mechanism

#### Data

- E2E: about 50,000 restaurant descriptions generated from attribute tables. One domain.
- WebNLG: 22,000 examples across 14 domains, with a split that holds out whole categories so extrapolation can be measured.
- XSum: 225,000 news articles averaging 431 words, paired with one-sentence summaries averaging 23.3 words.

#### Setup

- GPT-2 medium (345M) and GPT-2 large (774M) for table-to-text; BART-large for summarization.
- The hyperparameter that carries the result is prefix length: 10 vectors for table-to-text, 200 for summarization.
- Low-data experiments subsample to 50, 100, 200 and 500 examples, averaged over 10 models.

#### Method

1. **Allocate a trainable matrix** with one row per prefix position per layer. These are activations, not embeddings, and they correspond to no word in the vocabulary.
2. **Place the prefix at the front of the sequence at every layer**, so it contributes keys and values that all real positions attend to. For encoder-decoder models, use one prefix on each side.
3. **Train only that matrix.** Every model weight stays frozen.
4. **Reparameterize during training only.** Optimizing the matrix directly is unstable, so it is generated by a small network from a smaller matrix. After training the network is discarded and only the prefix is kept.

#### Metric

- **BLEU** counts matching word sequences between generated and reference text. **ROUGE-L** measures the longest shared subsequence, which rewards getting content order right rather than exact phrasing.
- Both reward looking like the reference rather than being correct, a weakness that matters more as this era gives way to preference-based training.

![Diagram contrasting a full model copy per task with one frozen model plus small prefixes](https://arxiv.org/html/2101.00190v1/x1.png)

*Figure 1. The top half is era 1. The caption states the problem the whole era exists to solve: full finetuning "requires storing a full model copy for each task".*

### Impact and innovation

- **It established that a frozen model can be steered by learned activations alone**, with no weight edited anywhere.
- **The extrapolation result is the era's most interesting finding** and its least followed up: training fewer parameters generalized better to unseen categories, which is an argument about regularization rather than storage.
- **It created the soft-prompt branch of the field**, which prompt tuning then simplified.

### Limitations and what could be improved

- **The extrapolation win is partly bought with in-distribution loss.** On WebNLG seen categories, prefix-tuning scores 62.9 against 64.2 with GPT-2 medium and 63.4 against 65.3 with GPT-2 large. The paper leads with the unseen number.
- **A 200-vector prefix on 431-word articles is not free.** It consumes 200 positions of a fixed context window, a cost the parameter count does not capture and the paper does not price.
- **The low-data result depends on an initialization trick.** Initializing the prefix from the activations of real words significantly outperforms random initialization in low-data settings, by the paper's own ablation. The headline attributes the gain to the method.
- **An older method wins the flagship comparison.** On WebNLG unseen categories, adapters at 3 percent of parameters score 48.3 BLEU against prefix-tuning's 45.6 at 0.1 percent. On parameter efficiency prefix-tuning wins; on accuracy alone it does not.
- **What would improve it:** report the context-window cost alongside the parameter count, and run the unseen-category comparison at matched parameter budgets rather than matched method identity.

---

## Prompt tuning: the simplification, and the scale it needs (April 2021)

### Citation

Lester, Al-Rfou and Constant, EMNLP 2021 (pages 3045 to 3059) · [arXiv:2104.08691](https://arxiv.org/abs/2104.08691) · [code](https://github.com/google-research/prompt-tuning)

The repository was archived by its owner on 11 May 2026 and is read-only. This paper is constantly confused with prefix-tuning; the difference is in the mechanism below and it is not cosmetic.

### The question

Prefix-tuning acts at every layer and needs a helper network to train stably. How much of that machinery is actually necessary?

### Result

**The paper's answer:**

- **Attach the trainable vectors to the embedded input and nowhere else.** No per-layer prefixes, no reparameterization network. The finding is that this stripped-down version is not merely adequate but becomes equal to full finetuning once the model is large enough, which is what the title means by the power of scale.

**What the evidence showed:**

- **At 11 billion parameters, prompt tuning matches full finetuning on SuperGLUE while training 0.00368 percent of the model.** That is 409,600 trainable parameters out of 11.1 billion, described by the paper as over 20,000 times fewer task-specific parameters than the multi-task finetuning baseline.
- **Below that size there is a real gap**, which the paper concedes in its own title.
- **On domain shift it beats full finetuning.** Trained on SQuAD and evaluated on TextbookQA without further training, it scores 66.8 F1 against 54.3.
- **There is no table of the headline comparison.** The per-size crossover exists only as a plot. Any source quoting exact SuperGLUE scores per model size for this comparison is quoting a number the paper does not print.
- **Without a preparatory adaptation step the method fails outright.** On the standard checkpoint, mid-sized models "never learn to output a legal class label and thus score 0%", and the small model beats the base, large and XL models.

| Out-of-domain question answering, F1 | Full finetuning | Prompt tuning |
|---|---|---|
| TextbookQA | 54.3 | **66.8** |
| QQP transferred to MRPC | 81.2 | **84.3** |
| MRPC transferred to QQP | **70.9** | 69.7 |

### Mechanism

#### Data

- SuperGLUE: eight harder successors to GLUE, each cast as text-to-text and trained separately.
- SQuAD for training, with six out-of-domain question answering sets covering textbooks, biomedical text and film plots.

#### Setup

- T5 version 1.1 at five sizes from 77M to 11.1B, in a language-model-adapted form produced by 100,000 extra training steps.
- Default configuration: prompt length 100, initialized from the embeddings of the task's output class names.
- Prompt length and initialization both matter enormously at small sizes and stop mattering at 11B.

#### Method

1. **Create a matrix of trainable vectors**, one row per prompt position, each the width of a word embedding.
2. **Concatenate it to the embedded input** and run the model normally. This happens once, at the input, not at every layer.
3. **Train only that matrix**, with the entire model frozen.
4. **Optionally train several prompts on the same task and vote.** Because the model is shared, an ensemble of five prompts costs one forward pass at batch size five rather than five copies of an 11B model. On SuperGLUE this takes the average of five prompts from 90.5 to 91.3.

#### Metric

- **SuperGLUE score**: the mean of eight task metrics on the development set, mixing accuracy, F1 and exact match depending on the task.
- **F1 on question answering**: partial credit for overlapping the correct answer span, rather than requiring an exact string match.

### Impact and innovation

- **It reframed parameter efficiency as something that emerges with scale** rather than a compromise you accept, which changed how the field argued about these methods.
- **The domain-shift result is the era's strongest evidence that freezing acts as a regularizer**, not just a storage trick.
- **It made a single frozen backbone with a directory of tiny task files a credible serving architecture**, which is the shape the open-weights ecosystem later took.

### Limitations and what could be improved

- **The central claim rests on a plot with no table behind it.** For a result this widely cited, the absence of per-size numbers is a real reporting gap, and it is why the number people quote varies.
- **The failure mode without language-model adaptation is severe and under-discussed.** Two of five model sizes work on the standard checkpoint. The method as described requires a preparatory step most readers do not know about.
- **The 20,000-times comparison is against a multi-task baseline**, a different training setup from the single-task numbers elsewhere in the paper. The ratio is real; the comparison is not like for like.
- **Convergence is slow.** T5-XXL with a 100-token prompt takes 3 hours 51 minutes against 16 minutes for the small model, reported without being weighed against the storage saved.
- **What would improve it:** publish the numeric table behind the crossover plot, and report how many of the five sizes reach a usable result under each initialization.

---

## LoRA: the update as two skinny matrices (June 2021)

### Citation

Hu et al., ICLR 2022 · [arXiv:2106.09685](https://arxiv.org/abs/2106.09685) · [code](https://github.com/microsoft/LoRA)

The repository resolves and is not archived, contrary to a common claim; what exists is a 2021 snapshot branch alongside a live main branch. The arXiv comment field does not name ICLR, so the venue should be cited from the conference record. Versions v1 and v2 differ materially: v2 added the GLUE results and the adapter latency measurements.

### The question

Adapters add layers, so they add inference latency. Soft prompts consume context. Is there a form of the update that disappears completely once training is done?

### Result

**The paper's answer:**

- **Constrain the weight update to be low rank, so it can be written as two skinny matrices, then add it back into the frozen weight before deployment.** Because the update has the same shape as the weight it modifies, it can be folded in, so the served model has exactly the original shape and speed.

**What the evidence showed:**

- **On GPT-3 175B the per-task checkpoint drops from 350 GB to 35 MB**, roughly 10,000 times smaller. The paper is explicit that the large file does not go away: storing 100 adapted models costs about 354 GB rather than 35 TB.
- **Training memory falls from 1.2 TB to 350 GB**, because optimizer state is no longer kept for frozen weights.
- **A rank of one is enough.** Adapting the query and value matrices at rank 1 scores 73.4 on WikiSQL against 73.8 at rank 8, on GPT-3 175B. The paper calls this surprising, and it is.
- **At the smaller budget it loses to full finetuning on WikiSQL**, 73.4 against 73.8, overtaking only at the larger budget.
- **Adapters cost 20.7 to 30.3 percent extra inference latency at batch size 1.** LoRA costs none. This, rather than accuracy, is the paper's real argument.

| GPT-3 175B | Trainable params | WikiSQL | MNLI-m |
|---|---|---|---|
| Full finetuning | 175,255.8M | 73.8 | 89.5 |
| Adapters | 40.1M | 73.2 | 91.5 |
| LoRA | 4.7M | 73.4 | **91.7** |
| LoRA | 37.7M | **74.0** | 91.6 |

### Mechanism

#### Data

- GLUE for the encoder models, E2E table-to-text for GPT-2, and three tasks for GPT-3: WikiSQL (generate a database query from a question), MNLI (three-way entailment), and SAMSum (summarize a dialogue).

#### Setup

- RoBERTa base (125M) and large (355M), DeBERTa XXL (1.5B), GPT-2 medium and large, and GPT-3 175B.
- The GPT-3 budget is fixed at 18M trainable parameters, about 35 MB in half precision, which is rank 4 applied to two matrix types across all 96 layers.
- Only attention weights are adapted. The feed-forward blocks are frozen throughout and never tested.

#### Method

1. **Pick the weight matrices to adapt.** The paper adapts the query and value projections in attention.
2. **Represent the update as a product of two matrices**, one tall and thin, one short and wide, meeting at a small inner dimension called the rank.
3. **Initialize the first from a Gaussian and the second to zero**, so their product is exactly zero and training starts at the pretrained function.
4. **Scale the product by a constant divided by the rank**, so changing the rank does not require retuning the learning rate.
5. **Train only those two matrices.** At deployment, multiply them out and add the result into the frozen weight.

#### Metric

- **WikiSQL accuracy**: whether the generated database query is correct as a logical form.
- **MNLI-matched accuracy**: three-way entailment classification on the in-domain validation split.
- **Inference latency**: milliseconds for a single forward pass. This is the metric the adapter comparison turns on, and accuracy tables cannot show it.

![Percentage inference slowdown for adapters at various batch sizes and sequence lengths](https://arxiv.org/html/2106.09685v2/latency.png)

*Figure 5. The penalty is worst in the regime that matters for interactive serving, small batches and short sequences, which is the case adapters are least often benchmarked on.*

### Impact and innovation

- **Merging removed the last practical objection to parameter-efficient tuning.** No latency tax, no context consumed, no architectural change at serving time.
- **It turned a finetuned model into a swappable file of a few megabytes**, the form the entire open-weights adapter ecosystem adopted.
- **It became the default within about eighteen months**, absorbed into the mainline HuggingFace PEFT library and used as the base for the next era's quantized variant.

### Limitations and what could be improved

- **The zero-latency claim and multi-task batched serving are mutually exclusive**, and the paper says so: it is not straightforward to batch inputs for different tasks with different adapters in one forward pass. You either merge and get the speed, or keep them separate and get the flexibility.
- **Several reported wins are inside the reported noise.** RoBERTa-large averages 89.0 for LoRA against 88.9 for full finetuning, with per-task standard deviations on the small tasks reaching 2.5. Under the matched protocol used for the adapter baselines, LoRA averages 88.6 against 88.9.
- **The feed-forward blocks are never tested.** Later practice adapts them routinely, so the paper's ablation about which matrices matter was answered on an incomplete search space.
- **The advice people took from the matrix ablation is not what it says.** Adapting the value or output projection alone beats adapting the query or key alone, by about 3 points on WikiSQL. The finding is that spreading a fixed budget across more matrices beats concentrating it, not that query and value are special.
- **What would improve it:** a variance-reported comparison on the small GLUE tasks, and a rank ablation including the feed-forward blocks.

---

## The unified view: what happens when someone re-runs everything (October 2021)

### Citation

He, Zhou, Ma, Berg-Kirkpatrick and Neubig, ICLR 2022 (spotlight) · [arXiv:2110.04366](https://arxiv.org/abs/2110.04366) · [code](https://github.com/jxhe/unify-parameter-efficient-tuning)

The repository resolves and is not archived.

### The question

Four methods, four stories, all claiming to match full finetuning at about one percent of the parameters. Are they actually different, and does the claim survive a task harder than classification?

### Result

**The paper's answer:**

- **All of these methods compute a small vector and add it to a hidden state, and they differ along four axes**: how the vector is computed, which hidden state it modifies, whether it is inserted in sequence or in parallel, and how it is combined. Prefix-tuning and LoRA, described very differently by their authors, both turn out to be parallel insertions.
- **The framework predicts better combinations than any of the originals.** Mixing prefix-tuning at attention with a scaled parallel adapter at the feed-forward block gives a method that beats all four.

**What the evidence showed:**

- **On translation the compression story collapses.** At about 0.1 percent of parameters on English to Romanian with mBART-large, prompt tuning scores 21.0 BLEU and BitFit scores 26.4, against 37.3 for the authors' own full finetuning run.
- **Prefix-tuning is the exception and survives the same budget**, losing only 2.1 BLEU at 0.1 percent.
- **Closing the gap takes 6.7 percent of parameters, not 0.1.** Their combined method reaches 37.5 BLEU against 37.3, and 45.06 ROUGE-1 on summarization against their 44.81.
- **Parallel insertion beats sequential** by 1.7 ROUGE-2 on summarization and 0.8 BLEU on translation at a matched budget.

| WMT16 English to Romanian, mBART-large | Parameters trained | BLEU | Loss vs full finetuning |
|---|---|---|---|
| Full finetuning (their run) | 100% | **37.3** | |
| Prompt tuning | 0.1% | 21.0 | **-16.3** |
| BitFit | 0.1% | 26.4 | **-10.9** |
| Prefix-tuning, length 30 | 0.1% | 35.2 | -2.1 |
| Prefix-tuning, length 200 | 3.6% | 35.6 | -1.7 |
| Combined method | 6.7% | **37.5** | +0.2 |

### Mechanism

#### Data

- XSum for summarization, WMT16 English to Romanian for translation, and MNLI and SST-2 for classification. The point of the selection is that it spans generation as well as classification.

#### Setup

- BART-large for summarization, mBART-large for translation, RoBERTa-base for classification.
- The bottleneck dimension is swept over 1, 30, 200, 512 and 1024, which is what sets the parameter percentage on every comparison.
- Full finetuning was rerun rather than quoted, and the authors report they could not reproduce the published numbers exactly, noting that full finetuning is very sensitive to hyperparameters.

#### Method

1. **Express each existing method as a modification added to a hidden state.** Adapters, prefix-tuning and LoRA all reduce to a projection down, an optional nonlinearity, and a projection back up.
2. **Separate four design choices**: the functional form of the computation, which representation is modified, whether the module sits in sequence or in parallel with the block it modifies, and how the result is composed (simple addition, gated, or scaled).
3. **Show that prefix-tuning's projection matrices are low rank when the prefix is short**, which makes prefix length the same kind of knob as an adapter bottleneck.
4. **Build new methods by recombining the choices**, including a parallel adapter and a scaled parallel adapter.
5. **Rerun everything at matched parameter budgets** rather than comparing published numbers from different setups.

#### Metric

- **BLEU on translation** and **ROUGE on summarization**, both overlap scores against a reference. These are the metrics that expose the gap, because classification accuracy does not.

### Impact and innovation

- **It gave the field one vocabulary for methods that had been described as unrelated**, which is why later work can say "parallel adapter" and be understood.
- **It documented that the parity claims were an artifact of the benchmark**, not a property of the methods. Classification hid a gap that translation exposes.
- **The recombined method is the practical output**, and it is a demonstration that the framework is generative rather than merely descriptive.

### Limitations and what could be improved

- **The winning method needs 6.7 percent of parameters on generation**, which is 67 times the budget the era had been advertising. That is the paper's real finding and it is buried under a parity claim.
- **It does not beat published full finetuning, only its own run.** The combined method scores 45.06 ROUGE-1 against the literature's 45.14, and 37.5 BLEU against the literature's 37.7. The paper is candid that it could not reproduce the published baselines, which is itself worth knowing, but it means the parity claim rests on a weaker reference point.
- **The scaling factor is hand-tuned on the development set.** A trainable version does not work as well, so part of the improvement is a searched constant rather than a structural insight.
- **The conclusion that feed-forward modification beats attention modification has an exception in the paper's own figure**, which is noted and not explained.
- **What would improve it:** the same sweep on a third generation task, and a report of how much of the 6.7 percent figure is specific to translation's output vocabulary.

---

## Short entries

**BitFit** (June 2021) · [arXiv:2106.10199](https://arxiv.org/abs/2106.10199) · [code](https://github.com/benzakenelad/BitFit)
Trains only the bias terms, 0.09 percent of BERT-base and 0.08 percent of BERT-large. It matches full finetuning on the GLUE development average with BERT-large, 84.2 against 84.1, then loses on the test average, 80.9 against 81.2. The two largest GLUE tasks are where it breaks: QQP is 2.1 points down and MNLI 1.1. Its own SQuAD experiment shows the crossover, with full finetuning taking back the lead as training data grows. It belongs here as the floor of the compression race, and as evidence that dev-set parity does not always survive to test.

**Intrinsic dimensionality** (December 2020) · [arXiv:2012.13255](https://arxiv.org/abs/2012.13255)
Aghajanyan et al. measured how few dimensions a finetuning update needs to reach 90 percent of full finetuning performance, and found 207 for RoBERTa-large on MRPC. This is the theoretical license LoRA cites for assuming the update is low rank. The number is task-specific and model-specific, not a property of RoBERTa: the same model on QQP needs 774, and RoBERTa-base on MRPC needs 896. No code was released with the paper.

**(IA)3 and T-Few** (May 2022) · [arXiv:2205.05638](https://arxiv.org/abs/2205.05638)
Liu et al. train vectors that rescale internal activations rather than adding layers, at about 0.01 percent of parameters. On the RAFT benchmark, T-Few on T0 at 11B reaches 75.8 percent against a 73.5 percent human baseline and GPT-3 175B's 62.7, at over 1,000 times fewer inference operations than few-shot prompting. It marks the era's endpoint: a parameter-efficient method beating in-context prompting on both accuracy and cost, which is the argument era 3 was having.

**Compacter** (June 2021) · [arXiv:2106.04647](https://arxiv.org/abs/2106.04647)
Builds adapters from structured matrix products so that most weights are shared across layers. It trains 0.047 percent of T5-base and scores 86.47 on the GLUE average against 86.50 for full finetuning. Parity at roughly one two-thousandth of the parameters, on classification.

**AdapterFusion** (May 2020) · [arXiv:2005.00247](https://arxiv.org/abs/2005.00247)
Pfeiffer et al. train per-task adapters and then learn an attention mechanism over them, so a new task can draw on adapters trained for others. Across 16 tasks with BERT-base, single-task adapters alone beat full finetuning by 0.66 percent on average, with the largest fusion gains on small datasets. It is the first serious answer to composing adaptations rather than just storing them.

**P-tuning v2** (October 2021) · [arXiv:2110.07602](https://arxiv.org/abs/2110.07602)
Applies prompts at every layer rather than only the input, at 0.1 to 3 percent of parameters, and reports matching full finetuning from 300M to 10B. Its contribution over prompt tuning is that it works on sequence labeling tasks such as entity recognition and extractive question answering, where input-only soft prompts do poorly.

---

## What this era established

The storage problem BERT created was solved four different ways in three years, and all four worked on classification. The disagreement was about where the trainable object should live: inside the layer, in front of the sequence, at the input only, or inside the weight matrix. LoRA won in practice because merging removed the serving cost, not because it was the most accurate.

He et al. is the paper that changes what the era means. Read only the method papers and the lesson is that adaptation costs about 0.1 percent of a model. Read the audit and the lesson is that 0.1 percent buys parity on classification and loses 16 BLEU on translation, and that real parity on generation costs 6.7 percent. The compression figure everyone quotes was measured on the easiest available task.

Two findings point past the era. Prefix-tuning and prompt tuning both generalized better than full finetuning under domain shift, which says the constraint is doing something beyond saving disk. And every method here adapts a model to a task. None addressed the question the next era asked, which is whether you need a per-task artifact at all.

---

## Gaps and caveats in this section

- **Papers considered and left out.** Diff pruning is a genuine omission: it beats BitFit on the GLUE test average, 81.5 against 80.9, and it is the closest rival to the selective branch. It is left out because nothing downstream depends on it. UniPELT, AdapterDrop and LST are era members omitted for the same reason. Rebuffi et al. 2017, credited by several descendants as the origin of the adapter idea, is out of scope because this document covers language models, and its identifier was not verified.
- **Two anchors have no numeric table behind their headline.** Prompt tuning's per-size crossover is a plot, and no numeral is quoted from it here.
- **Figure coverage is thin and unevenly distributed.** BERT-era and unified-view papers have no retrievable raster figures at all. Only the layer-ablation heatmaps exist for Houlsby et al.; figures 1 through 5 of that paper have no named asset in the rendered HTML and are not linked rather than guessed at.
- **A placeholder image trap was found and avoided.** The URL pattern `assets/x1.png` under the ar5iv host returns a normal success code and a byte-identical placeholder file for both the prompt-tuning and LoRA papers. Every figure URL in this file was checked by content length and type, not by status code.
- **Version disagreements, unresolved.** Houlsby et al. says 0.4 percent on arXiv and 0.8 percent in the ICML camera-ready for the same experiment, and its introduction says 3 percent of parameters where the abstract and table say 3.6. BitFit's arXiv v2 and its ACL version report different numbers and relabel the parameter percentages in its subset table; the ACL version is cited here. Aghajanyan et al. has a different author order on arXiv than in the ACL Anthology.
- **Numbers extracted once rather than cross-checked**: the prompt-tuning parameter fraction of 0.00368 percent, the three DART rows in the prefix-tuning results, and the classification row of the unified view's RoBERTa table, where the two-column layout made the label-to-number binding ambiguous.
- **One code repository named in a paper does not resolve.** He et al., BitFit and Compacter all have working repositories; BitFit's repository is not cited anywhere in the paper body, so its status as the official artifact is inferred rather than stated.

[Back to overview](README.md) · [Next: the task becomes a sentence](03-the-task-becomes-a-sentence.md)
