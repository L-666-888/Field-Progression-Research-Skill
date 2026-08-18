# Document structure

Hub and spoke. One overview that carries the argument, one file per era, one corrections file.

```
README.md              the hub
01-<era-slug>.md       era files, numbered so they sort
02-<era-slug>.md
...
corrections.md         results that circulate in a wrong form
```

Number the era files. Readers navigate by order, and unnumbered files sort alphabetically into nonsense.

---

## The overview (README.md)

This file has to work for someone who reads only this file. Sections in order:

**Title and one-line framing.** What the document covers and who it is for.

**The short version.** Two or three paragraphs stating the argument, then the through-line as a table. The table is the most valuable object in the whole document set, because it is the part a reader can hold in their head.

The through-line table has one row per era and two or three columns tracking what changed along the field's main axis. Worked example:

| Year | What was being optimized | Who did the optimizing |
|---|---|---|
| 2019 | A fill-in-the-blank template | A researcher, by hand |
| 2020 | The wording of that template | Mined from a corpus, then gradients |
| 2022 | The instruction sentence | Another language model |
| 2024 | Instructions and examples jointly | Bayesian search over a surrogate |

Follow it with a line like "read the table top to bottom and you have the argument".

**Why anyone cared.** The founding problem, in plain language, with the one concrete detail that makes it vivid. Assume no background.

**The structure of the breakdowns.** State the six-section per-paper format so readers know what to expect and can skim across papers.

**The eras.** One block each: heading with a link to the era file, two or three sentences of what changed, the single most striking number, and the list of papers covered.

**A handful of things worth understanding if you read nothing else.** Three to five load-bearing insights that cut across eras. These are yours, not any paper's.

**A glossary of benchmarks or standard measures**, as a table, with what each one tests and why it recurs. Readers cannot interpret a single number without this.

**How it was researched.** Method, verification standard, and where the gaps are. Short, but it is what makes the document citable.

---

## An era file

**Navigation line** at top and bottom, linking back to the hub and on to the next era.

**Title stating the thesis**, not the date range. "Reasoning gets unlocked" beats "2022".

**Two or three sentences** on what this era changed.

**Words used throughout this page.** A short glossary, three to eight terms, defined in one line each. This is what makes the file readable by a newcomer, and it is cheap to write.

**Ordering note** if the order is not obvious. Chronological by first submission is usually right, but say so.

**The papers**, each in the six-section structure below.

**What this era established.** A short close tying the papers together and setting up the next era. Name the specific finding that forces what comes next.

**Gaps and caveats.** Everything you could not verify. See `verification.md`.

---

## The six-part paper structure

Use this for every paper, in this order, with these exact headings. Consistency is what lets a reader skim across twenty papers, and `scripts/check_structure.py` enforces it.

```
### Citation
### The question
### Result
### Mechanism
    #### Data
    #### Setup
    #### Method
    #### Metric
### Impact and innovation
### Limitations and what could be improved
```

### Citation

Authors, venue, year, link to the paper, link to code, on its own. Keep it separate from the question so a reader scanning for sources can find it without reading prose.

Add here: version or title warnings, whether code exists, and whether the repository is archived.

### The question

**One or two sentences** in plain language on what they were actually trying to find out. Phrase it as a question a curious person would ask, not as a research objective. One sentence is usually enough; use a second when the question needs a scrap of context to make sense without it.

### Result

**Two things, in this order, both in bullets.**

**First, the answer the paper proposes** to the question you just asked. This is the paper's own thesis stated plainly: the method it puts forward, the claim it argues, or the position it takes. One or two bullets. A reader who stops here should know what the paper says, not just how well it scored.

**Then the evidence**: the headline numbers, what they were measured against, and the results that qualify or undercut the claim.

The distinction matters. "Show the reasoning steps in your examples" is the answer. "GSM8K went from 17.9 to 56.9 on PaLM 540B" is the evidence. A Result section with only the second half tells you a technique worked without telling you what the technique was.

Use a table whenever you compare more than three numbers. Bold the number that matters. A Result section with no bullets and no table fails the structure check, because a wall of prose is where readers lose the thread.

Include here rather than hidden later:

- The result that undercuts the paper's own claim, if one exists
- Whether the headline is a best case, and what the typical case is
- What the number is *not*, when it is commonly misread

### Mechanism

How they got the result, in **four labelled parts, each with its own heading**. Merging these into one paragraph is the most common drift and it makes the section unusable for reference.

**#### Data.** What the datasets actually contain, in plain language. "GSM8K, grade-school math word problems" not just "GSM8K". Include size when it affects how much to trust the result.

**#### Setup.** Models and their sizes or versions, sample counts, repetitions, seeds, and any hyperparameter that carries the result.

**#### Method.** Numbered steps. Someone should be able to follow what happens in what order. This is where you explain the idea properly and where jargon gets defined.

**#### Metric.** What it measures and why that choice matters. A number is uninterpretable without this.

Put the figure at the end of Mechanism. Keep the alt text short and put the explanation in an italic caption line below the image, one that tells the reader what to look at rather than restating the title. "Note the second bar" is worth more than "results across techniques".

### Impact and innovation

**Bullets, with the claim bolded.** What changed, what descends from it, and what it made possible. Include practical consequences, not just citations. If a repository has notable adoption, that is evidence.

### Limitations and what could be improved

**Bullets, one weakness per bullet, with the claim bolded.** This is the section that makes the document worth more than the abstracts, and it is your assessment rather than the paper's own limitations section.

Ways in, roughly in order of how often they find something:

- **What does the evaluation avoid?** Tasks, scales, or conditions that would plausibly have been tested and were not.
- **What does the baseline choice flatter?** A method compared against a weak or under-tuned baseline is a common and hard-to-detect problem.
- **Is the comparison matched?** Compute, data, and supervision are the usual mismatches. Methods that spend more at inference are routinely compared to methods that spend less.
- **Does the headline framing hide something?** Best cases quoted as typical, improvements over the wrong reference point, ensembles quoted as single runs.
- **Is the mechanism actually established?** Papers often demonstrate that something works without showing *why*, then get cited for the why.
- **What did later work find?** Reproduction failures, contradicting results, and challenges to the framing. Cite these.
- **Cost.** Often the real limitation and often absent from the paper.

End with a **what would improve it** line: the specific experiment or reporting change that would settle the open question. This is what turns criticism into something useful.

Distinguish your judgment from cited findings. Where later published work confirmed a weakness, cite it. Where it is your reading, write it as your reading.

---

## Not every paper gets the full treatment

Giving twenty papers six sections each produces a document nobody finishes, and costs several times what it needs to. Split papers into two tiers.

**Anchor papers**, three to five per era, get the full six-section treatment. These are the papers the era's thesis rests on. If you removed one, the story would break.

**Short entries**, the rest, get three to six lines each at the end of the file: citation, one line on what it showed with its headline number and model, one line on why it belongs. They keep coverage honest without inflating the file.

Choosing tiers is a judgment call and it is the single most effective lever on both length and cost. When unsure, ask: does the era's argument change if this paper is a footnote? If no, it is a short entry.

## Word budgets

Targets, not limits, but treat a large overrun as a signal that prose has replaced structure.

| File | Target | Hard warning |
|---|---|---|
| Overview | 1,500 to 2,500 words | over 3,500 |
| Era file | 3,000 to 5,000 words | over 7,000 |
| Corrections | 800 to 2,000 words | over 3,000 |

A real run drifted to 7,000 to 9,000 words per era and dropped from 21 bullets per 1,000 words to 4. It contained *less* verified content than the shorter reference document, because prose padding displaced tables. Length is not thoroughness.

`scripts/check_structure.py` warns on both the word count and the bullet density.

---

## The corrections file

Often the most valuable single artifact, because it cannot be obtained anywhere else.

One entry per misquoted result:

```markdown
## N. <the claim, as people say it>

**Circulated as:** the wrong version, stated plainly.

**What the paper says.** The correct version, with the table it comes from.

[table if useful]

Then one or two lines on exactly what went wrong: dropped model attribution,
dropped baseline, dropped "up to", points read as multiples, or version drift.
```

Close with a **general lesson** section naming the failure patterns, since individual corrections date but the patterns do not.

---

## Formatting conventions

- **Tables** for any comparison of more than three numbers. Bold the number the sentence is about.
- **Bullets** to organize and to keep a reader oriented in a long section. Prose when an idea needs connective tissue that bullets destroy. Neither exclusively.
- **Bold sparingly**, on the claim of a bullet, not scattered across a sentence.
- **Figure captions** point at what to notice.
- **Navigation links** at the top and bottom of every file. A reader who lands mid-document must be able to get back.
- **Define every specialized term** on first use, inline, in a clause. Do not make the reader leave the page.
