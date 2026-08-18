# Examples

Real output from this skill, unedited except where noted. Read one before installing anything: it shows what the skill actually produces, which is more informative than any description of it.

## [llm-finetuning](llm-finetuning/)

A history of LLM finetuning, from the one-model-per-task era through to reinforcement learning with verifiable rewards.

- **6 eras**, 31 anchor papers with the full six-section treatment, plus 33 short entries
- **~41,000 words** across 8 files
- **64 unique papers cited**, every identifier verified against the publisher's own page
- **29 corrections** documenting results that circulate in a wrong form

Start at [llm-finetuning/README.md](llm-finetuning/README.md) for the overview and the through-line table, then follow the links into whichever era interests you.

### Why this is worth a look before you install

**The corrections file is the part you cannot get elsewhere.** It documents claims that circulate in a wrong form, each with the correct version and the table it comes from. One example from it: "DeepSeek-R1 beat OpenAI's o1" rests on 79.8 against 79.2 on a **30-problem** benchmark, where a single problem is worth 3.33 points, and the same table shows R1 losing on three other benchmarks.

**The gaps sections report the research's own failures.** Era 6 discloses that automated table extraction produced plausible, internally consistent, wrong numbers during the run, and that it was caught only by extracting the same table twice. Era 2 records a placeholder-image trap where a hosting service returned a success code and a "no image available" graphic.

**Every era names the papers it left out and why.** Era 2 flags diff pruning as a genuine omission and gives the number it beats BitFit by. That is the difference between a paper that was considered and rejected and one that was never seen.

### Honest limits of this example

- It was produced in about an hour of wall-clock time by a fleet of parallel researchers, and it cost real money. See the Cost and scale section of `SKILL.md` for measured figures.
- Two papers a specialist would expect are missing: RLAIF and Self-Rewarding Language Models. Neither appears in a left-out note, so those are unnoticed omissions rather than deliberate ones.
- OpenAI's o1 is absent from the reinforcement learning era by design, because it published no methods disclosure and this skill does not write from sources it cannot verify. It appears only in the corrections file.
- The eras are not chronologically disjoint. Era 4 opens in 2017, before eras 2 and 3 begin, because reinforcement learning from human feedback developed as a parallel line rather than a successor.

### Reproducing it

```bash
python ../../scripts/check_structure.py llm-finetuning/
python ../../scripts/check_style.py llm-finetuning/
python ../../scripts/verify_assets.py llm-finetuning/
```

All three exit clean on this example. `verify_assets.py` re-downloads every figure and checks the bytes, so it also tells you whether the linked images are still alive.
