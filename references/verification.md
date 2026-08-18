# Verification

The rules here exist because each one was learned by getting something wrong. They are ordered by how much damage the mistake causes.

## The one rule everything else serves

**A claim you cannot independently confirm gets dropped, not softened.**

The tempting move is to write "reportedly", "approximately", or "around 30%" when you are unsure. That converts a gap in your knowledge into a confident-looking sentence, and the reader has no way to tell which of your sentences were checked. Once one fabricated citation is found, every other citation becomes suspect, including the correct ones.

Gray zone equals fail. Either confirm it, label it UNVERIFIED, or leave it out.

## Verifying a paper exists and is what you think it is

For every paper, confirm all of these against the paper's own page, not against a summary:

- **Identifier matches title.** Fetch the abstract page for the ID and read the title. A plausible ID attached to the wrong paper is the single most common failure, because IDs look interchangeable.
- **Author shorthand.** First author plus "et al." Confirm the first author.
- **First submission date**, which is what dates the idea. Publication is often a year later and dating by publication scrambles the chronology.
- **Venue and year**, if peer reviewed. Say "arXiv preprint" plainly when there is no venue rather than implying one.
- **Code URL resolves.** Do not link a repository you have not loaded. Note when a repo is archived, since that is often the most telling fact about a method's fate.

### Version drift is real and it will embarrass you

The same paper can disagree with itself across versions. All of these were found in one project:

- A paper whose v1 and v2 abstracts report **different headline numbers** from different numbers of tasks.
- A paper whose arXiv abstract field says one task count and whose camera-ready PDF says another, because the authors updated the source and not the metadata.
- Papers whose arXiv title and published title differ, sometimes by a word that changes the meaning.
- A paper whose v1 and v2 are so differently framed they are effectively two papers under one title.

So: state which version you read when versions disagree, and never assume the abstract on the landing page matches the PDF.

## Numbers

**A number without its model and its baseline is a rumor.**

Every benchmark figure you record must carry:

1. The number
2. The **benchmark and split** (test versus dev matters, and so does a subset)
3. The **model that produced it**, at its exact size or version
4. The **baseline it improves on**, and what that baseline is
5. Whether it is a best case or a typical case

Most misquotes in circulation are caused by dropping item 3 or item 4.

### The four ways numbers go wrong

Watch for these when you read secondary sources, and avoid them in your own writing.

**Model attribution is dropped.** A result produced by one model gets attributed to a more famous one. Check which model was the subject and which was merely a tool in the pipeline; papers that use one model to optimize another are especially prone to this.

**Baseline attribution is dropped.** "Improves by 31%" against the method's own starting point becomes "31% better than competing methods". Always ask: better than *what*.

**"Up to" is dropped.** A best case across many tasks becomes the typical case. When a paper says "up to 35x", find the per-task numbers and report the range. Often the task with the biggest win on one axis has the smallest win on another, which the combined claim hides.

**Points become multiples.** An 8.4 percentage point gain becomes "8x". Watch the units in your own writing too.

### Report the results that hurt

If a paper's own tables show it losing somewhere, say so in the result section, not buried in limitations. It makes every other number you report more credible, and it is usually the most interesting thing on the page. A method that wins on three benchmarks and loses on the fourth is a more useful finding than a clean sweep.

## Figures, and the trap that status codes set

**Checking that an image URL returns HTTP 200 does not tell you the image works.**

Paper hosting services convert LaTeX to HTML, and when the conversion fails to produce a figure they may answer requests for that figure with a normal success code, a correct content type, and a placeholder image reading "no image available". Every automated check passes. The document looks fine to you and broken to the reader.

This happened on a real project: eleven of twenty-nine embedded figures were placeholders, all verified "working" by a status-code check, and it was only caught when a human clicked one.

### How to get figures right

**Never guess a figure URL.** The obvious pattern (`.../assets/x1.png`) is wrong for most papers, and guessing fails silently for the reason above.

Instead:

```bash
python scripts/find_figures.py 2201.11903
```

That reads the paper's rendered HTML, extracts the image sources actually referenced, pairs each with its nearest caption, downloads each, and screens for placeholders. You then pick the figure you want by reading its caption.

Then verify the finished document set:

```bash
python scripts/verify_assets.py docs/
```

### Three things worth knowing about paper figures

- **Many figures have no image file at all.** Plots and diagrams compiled from LaTeX are vector graphics with no raster asset in any rendering. No URL exists and no amount of searching will find one. When that figure matters, describe it in prose. When it does not, leave it out.
- **Check more than one rendering.** A paper's figures may be available in one service and absent from another, and coverage changes over time as services backfill older papers. If one source has nothing, try the other before giving up.
- **The same bytes under two URLs means a copy-paste error.** The asset verifier flags this, because it is invisible to every other check.

## Sources, ranked

1. **The paper's own tables and text**, read directly. Everything else is a lead to be confirmed here.
2. **The official publisher or preprint page**, for identifiers, dates, and venue.
3. **The official code repository**, for implementation claims and adoption signals.
4. **Later papers that reproduce or dispute the result.** These are valuable and under-used. A competitor reporting they could not reproduce a number is a real finding and belongs in the limitations.
5. **Vendor documentation and engineering blogs**, when the claim is about a product. Label them as vendor-authored, because they are not peer reviewed.
6. **Secondary coverage.** Use only to find leads. Never as a source for a number.

Some sources return 403 to automated fetchers while working fine in a browser. If you cannot fetch something, say you could not fetch it rather than filling the gap.

## Building the corrections file

While researching, keep a note every time a secondary source disagrees with the paper. By the end you will have a list, and that list is often the most useful thing you produce, because it is the part a reader cannot get anywhere else.

For each entry, write: how it circulates, what the paper actually says, which table it comes from, and one line on why the error happens. Close the file with the general lesson, since the individual corrections date quickly but the failure patterns do not.

## What to disclose at the end of every era file

A short "gaps and caveats" section listing:

- Anything marked UNVERIFIED and why verification failed
- Papers with no official code, or no extractable figures
- Numbers extracted once rather than cross-checked
- Version disagreements
- Sources that were unreachable

This section costs you nothing and is the difference between a document that can be cited and one that cannot.
