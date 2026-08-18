<!-- style-check: skip-file -->
<!-- This file names the patterns it bans, so the checker would flag it
     endlessly. Every other file in the repository is checked normally. -->

# Writing style

Two goals at once: sound like a person wrote it, and stay readable for someone new to the field. They mostly pull in the same direction.

## The rule that erodes first, so put it first

**Bullets and short labelled phrases are the default. Prose is the exception, used when an idea genuinely needs connective tissue that bullets would destroy.**

This is the rule that decays over a long writing session. The writer settles into paragraphs, the file grows, and the content gets harder to scan while looking more impressive. It is the most common failure of this entire skill.

Use bullets or a table for:

- Findings and results, always
- Any comparison of more than three numbers, always a table
- Lists of caveats, limitations, contributions, or consequences
- Anything a reader will return to rather than read once

Use prose for:

- The argument connecting papers or eras
- A mechanism that only makes sense as a narrative
- One or two sentences of context before a list

Test: if a paragraph contains three or more parallel items, it should have been bullets. If a paragraph states more than two numbers, it should have been a table.

Concrete target from real runs: around **20 bullets per 1,000 words** reads well. At **4 per 1,000** the document has drifted into prose and needs restructuring, not editing. `scripts/check_structure.py` measures this.

## Highlight the phrase that carries the point

A reader scanning a long document needs to find the claim without reading every line. **Bold the phrase that carries the point**, then explain in plain text after it.

Bold these:

- The claim opening a bullet in Result, Impact, or Limitations
- The finding in a lead sentence, when a section opens with prose
- A number that the surrounding sentence exists to deliver
- The winning cell in a table

Do not bold:

- Scattered words inside a sentence, which produces noise and hides the real signal
- Whole sentences, since a bolded paragraph highlights nothing
- Every bullet in a list, for the same reason

Test: if you read only the bolded text in a section, you should get the section's argument. If you get a word salad, the bolding is decorative rather than structural.

Result, Impact, and Limitations are all bullet sections. `scripts/check_structure.py` fails a paper whose Result, Impact, or Limitations section has neither bullets nor a table, and warns when a bullet section highlights nothing.

## Readable for a beginner

**Define every specialized term the first time it appears**, inline, in a clause. Not in a footnote and not on another page.

> ...evaluates candidates on cheap, noisy **minibatches** (small random subsets of the validation set) of the data...

Each page also opens with a short glossary of the terms used throughout it. Terms that recur across the whole document set go in the hub's glossary instead.

**Explain what a dataset is, not just its name.** "GSM8K" tells a newcomer nothing. "GSM8K, grade-school math word problems" tells them enough to interpret every number that follows.

**Explain what a metric measures.** F1, precision@1, pass@1, exact match: one clause each, the first time.

**Prefer the concrete.** A worked example beats a definition. When a paper's famous result is a specific string, quote the string.

**Do not assume the reader knows why anything mattered.** State the problem before the solution, in terms that make sense without the field's assumptions.

## Structure and rhythm

**Bullets to organize, prose to connect.** Use bullets for parallel items, comparisons, and anything a reader will scan or return to. Use prose when an idea needs connective tissue that bullets destroy. A page of only bullets reads like notes; a page of only prose is hard to navigate.

**Tables for numbers.** Any comparison of more than three figures belongs in a table.

**Vary sentence length.** Real writing alternates short and long. Uniform mid-length sentences are the clearest signal that no one revised the text.

**Lead with the finding.** In every section, the first sentence should carry the point. Setup comes after.

## Things to cut

These are the patterns that make writing read as machine-generated. The list comes from Wikipedia's "Signs of AI writing", maintained by WikiProject AI Cleanup.

**Em dashes and en dashes.** Cut all of them. Replace with a period, a comma, a colon, or parentheses. This is the single most reliable tell and it costs nothing to avoid. Scan the finished text for `—` and `–` before delivering.

**Inflated significance.** "Marks a pivotal moment", "underscores its importance", "represents a shift", "setting the stage for". If a paper mattered, say concretely what changed.

**Promotional adjectives.** Groundbreaking, revolutionary, remarkable, powerful, seamless, robust.

**The AI vocabulary.** Delve, crucial, pivotal, showcase, testament, tapestry, landscape (figurative), realm, intricate, foster, garner, underscore, leverage (as a verb), harness. They cluster; one is nothing, three is a signature.

**Copula avoidance.** "Serves as", "stands as", "boasts". Use is, are, has.

**Rule of three.** Forcing ideas into groups of three to sound comprehensive. If there are two, write two.

**Negative parallelism.** "Not just X, but Y." "It isn't about X, it's about Y."

**Trailing participles that add nothing.** "..., highlighting the importance of...", "..., reflecting a broader trend...". If the clause carries no new information, cut it.

**Signposting.** "Let's dive in", "let's explore", "here's what you need to know". Do the thing instead of announcing it.

**Section-opening restatements.** A heading followed by one line restating the heading. Start with content.

**Generic upbeat endings.** "The future looks bright." End on the last concrete fact.

**Bolded inline headers in lists.** `- **Performance:** Performance was improved` reads as generated. Either write a real sentence or use a table.

**Title Case In Headings.** Use sentence case.

**Emoji.** None.

**Curly quotes.** Use straight quotes. Scan for `"` and `"` before delivering.

**Hedging stacks.** "It could potentially possibly be argued." Say it or do not.

## Things to keep

These read as human and the temptation is to edit them out:

- **Specific, hard-to-fabricate detail.** An exact string, an odd number, a repository star count, an archived date.
- **Unresolved tension.** Two good papers that contradict each other, reported as contradicting rather than smoothed into agreement.
- **A flat statement that something is a weakness**, including in work you admire.
- **Asides and self-corrections** where they genuinely help.
- **Uneven depth.** Dwell where it matters, compress where it does not. Uniform paragraph length is a tell.

## Tone

Technical reference writing. Neutral and plain is correct here; do not inject enthusiasm or first-person opinion into descriptions of results.

The exception is the limitations sections, which are explicitly your assessment. There, write with a clear voice and take a position. "This is the paper best positioned to have measured it, and it does not" is better than "further investigation may be warranted".

## Before delivering

- No em dashes or en dashes anywhere
- No curly quotes
- Headings in sentence case
- Every specialized term defined at first use
- Every number carries its model and baseline
- Sentence lengths vary
- No section opens by restating its heading
- Bold used on claims, not scattered

A quick mechanical pass catches most of it:

```bash
grep -n $'—\|–' docs/*.md          # em and en dashes
grep -niE '\b(crucial|pivotal|delve|showcas|testament|underscore|tapestry|realm|intricate|fostering|garner|serves as|stands as|boasts)' docs/*.md
```
