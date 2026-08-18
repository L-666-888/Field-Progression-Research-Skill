[Back to overview](README.md)

# Results that circulate in a wrong form

Every entry below was checked against the paper's own text or tables. These are not obscure errors. Most are the version of the result that appears in survey papers, lecture slides, and the introductions of later papers.

The pattern worth internalizing is at the end. The individual corrections will date; the failure modes will not.

---

## 1. "LoRA is 10,000 times fewer parameters"

**Circulated as:** a property of the method.

**What the paper says.** The figure is specific to one configuration: GPT-3 175B, rank 4, adapting two attention matrix types across 96 layers, giving 18 million trainable parameters against 175,255.8 million, with the Adam optimizer. On RoBERTa-base the same method trains 0.3M against 125M, about 400 times. The ratio is a function of model size and rank, not a constant.

## 2. "LoRA shrinks the model from 350 GB to 35 MB"

**Circulated as:** a statement about the model.

**What the paper says.** It shrinks the **per-task checkpoint**. The paper is explicit: "We still need the 350GB model during deployment", and storing 100 adapted models costs about 354 GB rather than 35 TB. The 35 MB is 18 million trainable parameters stored in half precision, and the paper states the precision.

## 3. "LoRA uses three times less GPU memory"

**What the paper says.** Training memory, from 1.2 TB to 350 GB on GPT-3 175B, because optimizer state is no longer kept for frozen weights. Nothing about inference memory. Relatedly, the "25 percent speedup" is a wall-time framing of a throughput change from 32.5 to 43.1 tokens per second per GPU, which is a 32.6 percent throughput increase. Quoting "25 percent higher throughput" is wrong.

## 4. Adapters match full finetuning "within 0.4 percent", or "within 0.8 percent"

**Circulated as:** whichever the citing author read first.

**What the paper says.** Both. The arXiv abstract of Houlsby et al. says 0.4 and the ICML camera-ready abstract says 0.8, for the same experiment. Table 1 supports 0.4, from 80.4 down to 80.0 on the GLUE test average with BERT-large. The same paper's introduction says 3 percent of parameters where its abstract and table say 3.6.

## 5. "He et al. showed prefix-tuning loses 16 BLEU at 0.1 percent of parameters"

**Circulated as:** an indictment of prefix-tuning.

**What the paper says.** That is **prompt tuning**, at 21.0 BLEU against 37.3 for full finetuning on English to Romanian. Prefix-tuning at the same budget scores 35.2, a loss of 2.1. The two are different methods from different papers, and the unified-view results separate them cleanly.

## 6. Prompt tuning and prefix-tuning treated as the same method

**What the papers say.** Prefix-tuning learns activations at **every transformer layer** and needs a reparameterization network for stable training. Prompt tuning learns vectors at the **input embedding layer only** and needs no such network. Prefix-tuning's own ablation is the proof they are not interchangeable: restricting its vectors to the input layer drops its score from 69.7 to 62.2 BLEU.

## 7. "BERT scored 93.2 F1 on SQuAD"

**What the paper says.** That is BERT-large as a **seven-model ensemble with data augmentation**, per the table caption. The single-model numbers are 90.9 development F1, and 91.8 test F1 with augmentation. The SQuAD 2.0 figure of 83.1, by contrast, genuinely is a single model.

## 8. "BERT scored 80.5 on GLUE", or 82.1

**What the paper says.** Both are in the paper and they are different quantities. 80.5 is the official leaderboard score in the abstract. 82.1 is the paper's own table average, which excludes a different task. Mixing them is the most common BERT-era error.

## 9. "BERT set the state of the art on eleven tasks"

**What the paper says.** On named entity recognition its test F1 is 92.8, below a prior system at 93.1. The claim holds on ten.

## 10. ULMFiT reduced error "18 to 24 percent on the majority of datasets"

**What the paper says.** The abstract says this. The paper's own results give 22, 23.7, 18.2, 4.8 and 2.0 percent, plus a sixth result the paper states is not statistically significant. Three of six land in the quoted band, which is not a majority.

## 11. The finetuning instability results, merged into one paper

**Circulated as:** a single finding, attributed to whichever of the three papers the author remembers.

**What the papers say.** They are distinct and their headline statistics are not interchangeable.

| Finding | Paper | Detail |
|---|---|---|
| **48 percent of runs below 55 percent accuracy** on RTE | Zhang et al. | BERT-large, 50 seeds |
| **Mean of 50.9 against a majority baseline of 53.0** on RTE | Mosbach et al. | BERT-large, 25 seeds |
| **2,100 runs, seed search beating published results by 7.3 points** | Dodge et al. | 625 runs per task on three tasks |
| **Cause is the optimizer's missing bias correction** | Zhang et al. | Not Mosbach's diagnosis |
| **Cause is vanishing gradients, not forgetting or small data** | Mosbach et al. | Not Zhang's diagnosis |

All three study BERT-large. Mosbach states he confirmed BERT-base is stable, so none of this describes the smaller model. Dodge et al. has no peer-reviewed venue; a stray keyword line in its rendered text is a style-file artifact, not a publication.

## 12. "FLAN beats GPT-3 on 20 of 25 tasks", cited to the preprint

**What the paper says.** Version 1 says 19 of 25. The change to 20 came from re-running one benchmark on the correct evaluation split, per the paper's own change log, not from a better model. Note also that "beats few-shot GPT-3 on 6 datasets" and "on 10 datasets" are both in the paper and answer different questions.

## 13. "FLAN is a T5 model", or "FLAN is Flan-T5"

**What the papers say.** FLAN is a 137B decoder-only model instruction-tuned from a different base. Flan-T5 comes from a separate 2022 paper with a different, much larger task mixture. Two artifacts, two papers.

## 14. "Super-NaturalInstructions covers 76 languages"

**What the paper says.** 76 **task types**, 55 languages, 33 domains, 1,616 tasks.

## 15. The Super-NaturalInstructions trivial baselines, omitted

**Circulated as:** an 11B model beating a 175B model by 9.9 points.

**What the paper says.** The 9.9 is correct. Two rows above it in the same table sit two parameter-free baselines the paper reports and almost nobody quotes.

| Method | English | Cross-lingual |
|---|---|---|
| Copy a random demonstration's output | 28.5 | **50.3** |
| GPT-3 175B | 45.0 | 51.3 |
| InstructGPT 175B | 52.1 | 52.8 |
| Tk-Instruct 11B | 62.0 | not reported |

A method with no parameters that ignores the input lands within one point of GPT-3 175B on the cross-lingual track. Any retelling that omits this misrepresents what the benchmark measures.

## 16. "Min et al. showed labels do not matter in in-context learning"

**What the paper says.** Replacing gold labels with labels drawn at random **from the correct label set** costs 0 to 5 percent absolute, averaging 2.6 on classification, on classification and multiple-choice tasks only. It does not show the label set is irrelevant: removing it costs some models 5 to 16 points. It does not show inputs are irrelevant: out-of-distribution inputs cost 3 to 16. It does not show format is irrelevant: breaking the input-label pairing makes demonstrations no better than none. Generation is explicitly untested and flagged as future work. The paper's own hedge is that the mapping "matters significantly less than one might think".

## 17. "LIMA showed 1,000 examples is all you need"

**What the paper says.** The result requires a strong 65B base model, 200 of the 1,000 examples written by the authors, manual checkpoint selection on a development set, and single-turn use. The same paper reports that in **6 of 10 multi-turn conversations the model stops following the prompt within three exchanges**, and that adding 30 dialogue examples takes excellent responses from 45.2 to 76.1 percent.

## 18. "LIMA beats GPT-4 43 percent of the time"

**What the paper says.** 43 percent is wins **plus ties**. Outright wins are 18 percent and outright losses are 57 percent.

## 19. "QLoRA finetunes a 65B model on a consumer GPU"

**What the paper says.** Two different experiments. The 65B result is a single 48 GB professional card over 24 hours. The consumer-card claim, under 12 hours, is the 33B model. The 780 GB to 48 GB figure is average memory for finetuning, not model size; the 65B checkpoint itself is 41 GB.

## 20. "QLoRA reaches 99.3 percent of ChatGPT"

**What the paper says.** That is an 80-prompt benchmark scored by a language model, and the same paper concludes "current chatbot benchmarks are not trustworthy", reports its judge's agreement with humans as weak, and shows the judge rating itself about 172 Elo points higher than people do. The paper also states it did not establish four-bit and sixteen-bit equivalence at 33B and 65B.

## 21. "InstructGPT's 1.3B model beat the 175B model, winning 85 percent"

**Circulated as:** two facts. Neither is quite right.

**What the paper says.** The 1.3B result appears **only as a point on a figure**. No numeric win rate for it exists in the text. The 85 percent figure belongs to a different comparison, 175B InstructGPT against 175B GPT-3. The 1.3B comparison is on the provider's own API prompt distribution, judged by the same roughly 40 screened contractors who produced the training data. The abstract's "100x fewer parameters" is a rounding of about 135 times.

## 22. "A 1.3B preference-trained model beat a 1.3B supervised model, 61 to 43"

**What the paper says.** The 43 belongs to the supervised model **ten times larger**, about 13B. That is the entire point of the comparison, and losing it makes the result sound trivial instead of striking. Separately, the paper controls for length and reports the corrected number, and its own figure caption states that length explains about a third of the gap at the larger size.

## 23. "Stiennon et al. used online data collection"

**What the paper says.** The opposite, in its own words: it transitions "entirely to the offline setting", alternating large batches. Online collection is the previous paper's approach, and this paper names it as the cause of that paper's quality-control failure.

## 24. "DPO matches or beats PPO"

**What the papers say.** The original evidence is one number: 61 percent against 57 on summarization, one temperature, one language-model judge, a 6B model. The sentiment result is a plot on a 774M model, and the dialogue task contains no comparison to reinforcement learning at all. Nothing above 6B was tested and no reasoning or code task was tested. On competitive programming with a 34B code model, direct optimization scores **0.0 percent** against a supervised starting point of 15.2 and tuned reinforcement learning at 22.4.

## 25. "GRPO is PPO with the KL moved into the reward"

**What the paper says.** The reverse. The standard pipeline puts the divergence penalty in the reward; the group-relative method moves it **out of the reward and into the loss**, with an always-positive estimator. What it removes is the learned value network, replaced by normalizing rewards within a sampled group.

## 26. "DeepSeekMath's 51.7 on MATH shows what GRPO does"

**What the paper says.** 51.7 is the full pipeline. The reinforcement learning stage contributes 4.9 of it, from a supervised checkpoint already at 46.8. The rest is a 120-billion-token mathematics corpus and supervised training.

## 27. "DeepSeek-R1 went from 15.6 to 71 percent, and hit 86.7"

**Circulated as:** one model, one metric. It is two of each.

**What the paper says.**

| Claim | Correct attribution |
|---|---|
| 15.6 to 71.0 | The **pure reinforcement learning variant**, not the shipped model, as a mean over 16 samples |
| 86.7 | The same variant under **majority voting over 64 samples**, a different and more expensive metric |
| 79.8 | The **shipped model's** pass@1 |
| "pass@1" | A mean over 4 to 64 sampled generations at temperature 0.6, never a greedy decode |

The pure variant is described in the same paper as having poor readability and language mixing, which is why the shipped model needed a supervised cold start.

## 28. "DeepSeek-R1 beat OpenAI's o1"

**What the paper says.** 79.8 against 79.2 on a **30-problem** benchmark, where one problem is 3.33 points. The same table shows it losing on three other benchmarks. Whatever that 0.6 is, it is not a result.

## 29. "R1 proved reinforcement learning beats distillation"

**What the paper says.** The opposite, in its own table. On a 32B base, over 10,000 steps of large-scale reinforcement learning reaches 47.0 on competition mathematics; supervised distillation from a stronger model into the same base reaches **72.6**. The paper's own conclusion is that smaller models relying on this kind of training "may not even achieve the performance of distillation".

## 30. "Lightman et al. solved 78 percent of MATH"

**What the paper says.** 78.2 percent of a **500-problem subset**, under **best-of-1860 reranking** with a frozen generator. It is not full MATH, not single-sample accuracy, and not a generation result. The subset exists because the other 4,500 test problems were used in training. The verifier-free control, majority voting, reaches 69.6 on the same setup.

## 31. "Yue et al. proved reinforcement learning teaches models nothing new"

**What the paper says.** Its first version came close, and the current version qualifies it to "the current training setup". The claim is that the trained model's solutions are **nearly** a subset of the base model's at large sample counts, with one benchmark showing a nonzero cell in the other direction. The same paper reports that **distilled models are the exception**, with coverage "consistently and significantly above" the base model. It also concedes that with an astronomically large sample budget even random sampling would eventually succeed. Published rebuttals exist and the dispute is unresolved.

## 32. "Random rewards work as well as real rewards"

**What the paper says.** On one model family, a random reward recovers 21.4 points against a correct reward's 29.1 on a 7B mathematics model, and a deliberately incorrect reward recovers 24.1. **On two other model families this does not reproduce at all**, and that contrast is the paper's actual finding. The authors state spurious rewards were "introduced solely for controlled analysis" and are not a recommendation, and their own data shows genuine rewards producing a different training signature.

## 33. "Tülu 3 showed RLVR gives large gains"

**What the paper says.** At 8B the verifiable-reward stage adds 3.3 points on grade-school math, 1.7 on competition math and 1.3 on instruction following. At 70B it adds **0.0** on grade-school math and 0.1 to the overall average. Its largest gain is 7.4 points on competition math at 405B. Also, the reward model is removed from the reward path and not from the system: the value network is still initialized from a trained reward model.

---

## The failure patterns behind these

Individual corrections date. These do not.

- **A number gets separated from its model.** The single most common failure in this list. 43 percent belongs to a 13B model, 0.4 percent belongs to a searched adapter size, 21.4 points belongs to one pretraining family. Carry the model with the number or the number means nothing.
- **A number gets separated from its baseline.** "Improves by 33 points" over an untuned model and "improves by 2.1" over a properly supervised one are the same technique. The second is the one that tells you whether to use it.
- **An ensemble or a rerank is quoted as a single run.** 93.2 is seven models. 78.2 is 1,860 samples reranked. 86.7 is 64 samples voted. Each reads as one forward pass.
- **The strict condition is dropped and the loose one kept.** Instruction tuning's 19-point gain is on the weakest of four held-out splits. LIMA's thousand examples work single-turn. Prompt tuning matches full finetuning at 11B and hurts below.
- **Wins plus ties becomes wins.** A 43 percent figure covering an 18 percent win rate and a 57 percent loss rate.
- **Versions disagree and citers pick one.** 0.4 against 0.8 percent, 19 against 20 of 25 datasets, two different titles for one paper, an abstract softened between versions. Check which version you are reading.
- **Two similar papers merge.** Three separate instability papers with three separate diagnoses. Two papers by the same first author in the same year from the same lab. Prompt tuning and prefix-tuning. The reinforcement-learned variant and the model that shipped.
- **The paper's own trivial baseline is skipped.** The highest-yield reading habit in this literature is to look for the row above the proposed method. A copier at 50.3, majority voting at 69.6, the first three sentences of an article beating a trained summarizer, a length-only reward matching a full pipeline. In nearly every case the paper published the number and the number did not travel.

[Back to overview](README.md)
