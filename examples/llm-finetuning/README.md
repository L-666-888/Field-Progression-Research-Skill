# How LLM finetuning got here

A verified history of language model finetuning and post-training, from January 2018 to August 2026. Written for someone technical who is new to this area. Every citation, number, code link and figure was checked against the paper itself, and anything that could not be confirmed is labeled rather than softened.

## The short version

Finetuning began as an accounting problem nobody wrote down. You pretrained one model, then updated all of its weights for each task you cared about and kept a separate full copy per task. The recipe took the state of the art on eleven benchmarks at once, and solving nine tasks that way cost nine copies of the model.

Everything after is a sequence of answers to one question: what decides whether an output is good? First a person labeled each example of one task. Then the same labels bought a much smaller artifact. Then people wrote instructions describing hundreds of tasks, and the model was trained to generalize to task types it had never seen. Then people stopped writing answers and just ranked two model outputs, which is cheaper and captures things a written answer cannot. Then a derivation showed the reward model in that loop was redundant. Then the judge became a program: on mathematics you can check the answer, on code you can run the tests, and a verifier costs nothing to call, which made reinforcement learning cheap enough to run for ten thousand steps.

Read the table top to bottom and you have the argument.

| Era | What decides an output is good | How much of the model moves |
|---|---|---|
| [1. One model per task](01-one-model-per-task.md) | A person labeling each example of one task | Every weight, one full copy per task |
| [2. The update shrinks to a file](02-the-update-shrinks-to-a-file.md) | The same labels | Under one percent, one small file per task |
| [3. The task becomes a sentence](03-the-task-becomes-a-sentence.md) | Existing datasets rewritten as instructions | Every weight, one copy for all tasks |
| [4. Preference replaces the label](04-preference-replaces-the-label.md) | A person comparing two outputs, compressed into a reward model | Every weight, plus a reward model and a reinforcement learning loop |
| [5. The recipe leaves the lab](05-the-recipe-leaves-the-lab.md) | A thousand curated examples, or another model's outputs | Under one percent, on a frozen four-bit base |
| [6. The judge becomes a program](06-the-judge-becomes-a-program.md) | A program that checks the answer | Every weight under reinforcement learning, no person in the loop |

Each step made supervision cheaper and more plentiful. Each step also removed a check on whether the thing being optimized was the thing anyone wanted, which is why [corrections.md](corrections.md) is as long as it is.

## Why anyone cared

In 2018, adapting a pretrained model meant updating all of its weights and saving the result. That is fine for one task. BERT reported state of the art on eleven, which means eleven separate 340-million-parameter files, all nearly identical to each other and to the model they came from.

Nobody wrote that cost down, because the framing hid it. BERT's own paper says its results "can be replicated in at most 1 hour on a single Cloud TPU." That sentence is about time and it is true. The word storage does not appear in the paper.

The first paper to price it did so in February 2019: solving the nine tasks of one benchmark by full finetuning requires **nine times the parameters of the pretrained model**, against 1.3 times if you freeze the model and train a small inserted module per task.

There is a second, quieter cost, and it is in the BERT paper itself. On entity recognition, freezing the entire model and training a small network on its outputs scores 96.1 development F1. Updating all 110 million weights scores 96.4. **A 0.3 point premium for a complete extra copy of the model.** The paper reports this as evidence that BERT's representations are flexible. Read the other way, it is the first published measurement of how little the era's central practice actually bought.

## How each paper is broken down

Every anchor paper in every era file uses the same six sections, so you can skim across thirty of them.

1. **Citation.** Authors, venue, verified links to paper and code, and any version or title warning.
2. **The question.** What they were trying to find out, in one sentence a curious person would ask.
3. **Result.** The paper's own proposed answer first, then the evidence, with the model and baseline attached to every number. Results that undercut the paper's own claim go here rather than buried later.
4. **Mechanism.** Split into the data, the setup, the method as numbered steps, and what the metric measures. This is where jargon gets defined.
5. **Impact and innovation.** What changed and what descends from it.
6. **Limitations and what could be improved.** An assessment, not a restatement of the paper's own limitations section, ending with the specific experiment that would settle the open question.

Section 6 is where most of the value is and it is also the part most easily wrong, so where a criticism is a published finding it is cited, and where it is a reading of the evidence it is written as one. Papers that matter but do not carry an era's argument appear as short entries at the end of each file.

## The eras

### [1. One model per task](01-one-model-per-task.md), 2018 to 2020

Pretrain once, then update every weight per task and keep a full copy of each. The recipe took the state of the art nearly everywhere at once, and it was unstable enough that BERT's own authors ran random restarts and reported the best without saying how many.

**The number that defines the era's limitation:** BERT-large finetuned on a small inference task with the standard recipe has a mean accuracy of **50.9 across 25 random seeds, against a majority-class baseline of 53.0**. The average run of the field's default procedure was worse than always guessing, and the cause turned out to be a missing bias-correction term in the reference optimizer.

Covers ULMFiT, BERT, Peters et al. on freezing against finetuning, T5's alternative-finetuning table, and the three instability papers, plus GPT-1, RoBERTa, STILTs, and Dai and Le.

### [2. The update shrinks to a file](02-the-update-shrinks-to-a-file.md), 2019 to 2022

Freeze the pretrained weights and train a small inserted module, or a few prepended vectors, or nothing but the bias terms. The trained fraction fell from 3.6 percent to under 0.01, and on classification almost nothing was lost.

**The number:** on a 175-billion-parameter model, LoRA takes a 350 GB per-task checkpoint down to **35 MB**, with no added inference cost once the update is merged.

**And the number that bounds it:** moved onto translation, the two most extreme compressions lose **16.3 and 10.9 BLEU**, and closing that gap takes 6.7 percent of parameters rather than 0.1.

Covers adapters, prefix-tuning, prompt tuning, LoRA and the unified-view audit, plus BitFit, intrinsic dimensionality, T-Few, Compacter, AdapterFusion and P-tuning v2.

### [3. The task becomes a sentence](03-the-task-becomes-a-sentence.md), 2020 to early 2023

GPT-3 argued finetuning was unnecessary because a large enough model could be prompted. The answer was to finetune on hundreds of tasks rewritten as natural-language instructions and measure generalization to unseen task categories.

**The number:** T0 at **11B matches or beats every GPT-3 model on 9 of 11 held-out datasets**, a sixteenfold size difference, with weights, prompts and data all released.

**And the finding that undercuts the era's instruments:** on one benchmark a **parameter-free heuristic that copies a random demonstration's output scores 50.3, against GPT-3 175B's 51.3**.

Covers Natural Instructions, FLAN, T0, Super-NaturalInstructions and Self-Instruct, plus GPT-3, the Flan Collection, Chung et al., Min et al. and Alpaca.

### [4. Preference replaces the label](04-preference-replaces-the-label.md), 2017 to 2023

Stop supervising the answer and supervise a comparison instead. Show a person two outputs, train a model to predict which they preferred, and optimize the language model against that predictor. Built in 2017 for simulated robots, reached language in 2019, produced ChatGPT's predecessor in 2022.

**The number:** a **1.3B preference-trained summarizer beats a supervised model ten times its size**, 61 percent against 43 when each is compared to human reference summaries, and both beat the human summaries they were distilled from.

**And the accounting:** a later paper trained a model with a reward that is **only a length target, with no quality signal at all**, and matched or beat standard preference training on two of three datasets.

Covers Christiano et al., Ziegler et al., Stiennon et al., InstructGPT and the length finding, plus the two Anthropic papers, Llama 2, the overoptimization scaling laws, and the open-problems survey.

### [5. The recipe leaves the lab](05-the-recipe-leaves-the-lab.md), 2023 to 2024

Every expensive component collapsed at once. The compute, the data and the algorithm each turned out to be partly optional, and post-training stopped requiring a frontier lab.

**The number:** QLoRA finetunes a **65B model on a single 48 GB GPU in 24 hours**, taking memory from over 780 GB to under 48 by keeping the base model in four bits and training only adapters.

**And the counter-argument:** imitation models converge to their teacher on style while capability does not follow, with factual question accuracy **falling from 17 to 10 on a 7B model** as imitation data grows.

Covers QLoRA, LIMA, the false-promise paper, DPO and the properly-tuned reinforcement learning reversal, plus LLaMA, Zephyr, SimPO and the length-controlled benchmark.

### [6. The judge becomes a program](06-the-judge-becomes-a-program.md), 2023 to August 2026

Replace the learned reward model with a verifier: check the answer, run the tests. Reinforcement learning becomes cheap enough to run for ten thousand steps, and models start producing reasoning chains tens of thousands of tokens long.

**The number:** DeepSeek's pure reinforcement learning variant, trained on a base model with **no supervised finetuning and no human reasoning demonstrations**, took a competition mathematics benchmark from 15.6 to 71.0 percent.

**And the critique:** on the model family most open results use, **a random reward recovers roughly three quarters of the gain** from a correct one, and that effect does not reproduce on other families at all.

Covers process supervision, GRPO, DeepSeek-R1, the coverage critique and spurious rewards, plus Tülu 3, the forgetting results, and a closing section on where the frontier actually sits in August 2026.

## Five things worth understanding if you read nothing else

**The compressible fraction was always tiny, and nobody looked for four years.** BERT's own table shows freezing the whole model costs 0.3 F1 on entity recognition. T5's table shows adapters coming within 1.6 exact match on question answering. Peters et al. showed freezing wins outright on every sentence-pair task for one pretrained model. All three were published before the parameter-efficient era began, in papers celebrated for full finetuning.

**Every evaluation instrument in this history was later shown to measure something adjacent to what it claimed.** On one instruction benchmark, copying a random demonstration's output nearly ties a 175B model. A summarizer that beats human reference summaries loses to the article's first three sentences. A reward with no quality signal at all matches a full preference pipeline. A competition benchmark has 30 problems, so a three-point difference is one problem. In nearly every case the paper introducing the metric also documented its failure mode, and the documentation did not travel with the number.

**Removing supervision structure works until the task gets hard.** Direct preference optimization deletes the reward model and matches reinforcement learning on short chat, then scores zero on competitive programming. Bias-only tuning matches full finetuning on small datasets, then loses on the two largest. Prompt tuning matches full finetuning at 11B and produces literally zero on some tasks below that. Instruction tuning helps above 68B and hurts below 8B. Each is presented as a method with a scope, and cited as a method.

**Papers routinely publish ablations that contradict their own recommendation.** ULMFiT's recommended recipe loses to a simpler variant on one of its three ablation datasets. Natural Instructions' negative examples cost up to 20 points. Super-NaturalInstructions' explanations hurt. FLAN's ten hand-written templates per dataset turn out not to matter. Llama 2's margin loss is worth half a point on average and its larger setting is worse than its smaller. Reading the ablation tables is the highest-yield habit in this literature.

**Distillation from a stronger model beats reinforcement learning on the same model, and this is measured twice from opposite directions.** DeepSeek reports that large-scale reinforcement learning on a 32B base reaches 47.0 on one benchmark while distilling a stronger model's outputs into the same base reaches 72.6. Yue et al., arguing that reinforcement learning does not expand the reasoning frontier, find distilled models are the one exception that does. Two papers on opposite sides of the argument reach the same conclusion, which is the strongest signal in this history about where capability comes from.

## Benchmarks and measures

You cannot interpret a number in this field without knowing what the benchmark tests and how it is scored.

| Name | What it is | What to watch for |
|---|---|---|
| **GLUE** | Nine English sentence-level tasks reported as one average | Two conventions exist. The official leaderboard score includes one problematic task; most papers' own tables exclude it. Mixing them is the most common BERT-era error. |
| **SuperGLUE** | Eight harder successors to GLUE | Some components were near-saturated by 2019, so the aggregate mixes saturated and unsaturated parts. |
| **SQuAD** | Answer a question by marking a span of a paragraph, scored by exact match and token overlap | Headline numbers are frequently ensembles with data augmentation. |
| **MMLU** | 57 multiple-choice exams across academic and professional subjects | Numbers quoted with chain of thought often mean chain of thought plus a sampling ensemble, a different and more expensive protocol. |
| **MATH and MATH-500** | Competition mathematics. MATH-500 is a 500-problem split | The other 4,500 test problems went into the training set of the paper that defined the split. |
| **GSM8K** | Grade-school math word problems, exact answer match | Saturates in the low 90s for frontier models, so late gains sit within noise. |
| **AIME** | Competition mathematics, **30 problems** in the standard set | One problem is 3.33 percentage points. Most reported gains here are one or two problems. |
| **HumanEval, APPS, CodeContests** | Program synthesis, scored by running tests | Different sampling protocols share similar names. Check how many samples were drawn and how many submitted. |
| **AlpacaEval** | 805 instructions, answers compared against a reference by a model judge | The length-controlled win rate statistically corrects for the judge's preference for long answers; the raw rate does not, and a verbosity instruction alone can move the raw rate by 41 points. |
| **MT-Bench** | 80 questions scored 1 to 10 by a model judge | An absolute score, not a win rate, and it does not separate the era 5 methods well. |
| **ROUGE and BLEU** | Overlap with a reference text | On summarization, returning the article's first three sentences beats the reference summaries under human evaluation. |
| **pass@1 and pass@k** | One sample correct, versus any of k correct | In the era 6 papers, pass@1 is usually a **mean over 4 to 64 samples**, not one greedy generation. The two are quoted interchangeably and are not the same thing. |
| **Elo** | A rating fitted from head-to-head win counts | Only differences within one comparison set are meaningful. Two era 4 papers report every headline this way and print no numeric tables at all. |

## How this was researched

Seventeen researchers worked in parallel, each scoped to two or three papers, each verifying every identifier against the paper's own abstract page by reading the title back, extracting numbers from the paper's own tables rather than from summaries, loading every code URL to confirm it resolves, and running a figure-extraction script rather than guessing image URLs. Each was instructed to hunt explicitly for results that undercut the paper's claim, and for numbers that circulate in a wrong form.

The verification standard: **a claim that could not be independently confirmed was labeled or dropped, never softened into a confident sentence.** Each era file ends with a gaps and caveats section listing everything in that category, and there is a lot of it: figures that exist only as vector graphics with no image file, numbers that live only in plots, papers with no released code, and several papers that contradict themselves between versions or between their text and their tables.

Two incidents shaped the method and are worth reporting. During the era 6 research, automated extraction of a headline table returned **fabricated numbers**, plausible and internally consistent and wrong, and a separate extraction pulled a value from a different model into a comparison row. Every number in that file was subsequently confirmed in two independent renderings or in the paper's own prose. Separately, a widely reachable image URL pattern was found to return a normal success code and a byte-identical placeholder image for two unrelated papers, so figures here were verified by downloading and inspecting the bytes rather than by checking status codes. Roughly half the papers covered have no extractable figure at all, and those are described in prose.

[corrections.md](corrections.md) collects 33 results that circulate in a form their source does not support, with the paper's actual numbers and a diagnosis of each. It closes with the eight failure patterns behind them, which outlast the individual corrections. It is the part of this document set you cannot get anywhere else.

Known gaps: repository states were checked on 18 August 2026 and will drift. Several venues could not be confirmed against a conference page because those sites block automated fetchers, and those are named in the relevant era file. Where a paper reports a result only as a figure, no numeral is quoted from it here. The August 2026 frontier section in era 6 is reported at survey depth rather than extraction depth, and says so.
