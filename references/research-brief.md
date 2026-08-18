# The research brief

Hand this to each researcher. Scope each one to **two or three papers, not a whole era**, and dispatch them all in one message so they run in parallel. Short agents are far cheaper than long ones because an agent re-reads its whole context on every call. Without subagents, use this as your own checklist, a few papers at a time.

Fill in the bracketed parts.

---

## Template

> You are a literature research agent. Research **[ERA NAME]** of **[FIELD]**: **[one sentence on what changed in this era]**, covering roughly **[TIME RANGE]**.
>
> Papers to verify and extract, plus any others you find that clearly belong:
>
> 1. [Paper, author, approximate year]
> 2. [...]
>
> For each paper, use web search and page fetching to VERIFY against the paper's own page and text, not against summaries, and return:
>
> - **Exact title**, first author plus et al., **exact identifier**, first-submission date (month and year), and published venue and year. Confirm the identifier actually corresponds to the title you are claiming.
> - **The research problem** in one plain sentence a beginner would understand.
> - **The key innovation and mechanism**, concretely and step by step: what does the method actually do, in what order.
> - **The experimental setup**: what the datasets contain and how large they are, which models at which sizes or versions, sample counts and repetitions, and any hyperparameter that carries the result.
> - **What the metric measures**, not just its name.
> - **Headline numbers**, quoted exactly as the paper reports them, each with: the benchmark and split, **the model that produced it**, the baseline it improves on, and the delta. Take these from the paper's own tables. If you cannot confirm a number from the paper itself, mark it UNVERIFIED and do not guess.
> - **Results that undercut the paper's own claim**, if any: benchmarks where it loses, ablations that weaken the story, caveats the authors report.
> - **Official code URL** if one exists, verified to resolve. Note if it is archived.
> - **The most important figure or table**: its number, one line on what it shows, and a working image URL if one exists. Do not guess figure URLs. Run `scripts/find_figures.py <id>` or read the paper's rendered HTML to find the real filenames, and confirm the image is a real figure rather than a placeholder.
> - **Why it mattered** for what came next, in one sentence.
> - **Anything you found misquoted in secondary sources**, with the correct version and the table it comes from.
>
> HARD LIMITS:
>
> - **Do not spawn subagents of your own.** Do the work yourself. Nested delegation multiplies cost sharply and a measured run turned 6 agents into 33 by recursive spawning.
> - **Stay under roughly 25 to 30 tool calls total.** Your context is re-read on every call, so a long agent costs far more than two short ones doing the same work. If you cannot finish inside the budget, return what you have plus a note on what is missing, rather than continuing.
>
> BUDGET, which applies to extraction and not to discovery:
>
> - **Per paper on the list above**, aim for roughly 6 to 10 fetches: the identifier page, the table carrying the headline numbers, the code repository, and a figure lookup. Stop as soon as the fields are filled. Do not read a full paper when the abstract page and one table answer the question.
> - **This budget does not apply to finding additional papers.** If you encounter a paper that several of the listed papers cite as their origin, or that a survey names as a turning point, report it even though it was not on the list. Missing an important paper is a much worse failure than spending a few extra fetches.
> - At the end, list **any paper you saw but did not cover, and why**. That list is how the writer catches a wrong selection.
> - Return **compact structured fields, not an essay**. Short phrases and bullets. Do not write polished narrative prose; it will be rewritten and the tokens are wasted.
>
> CRITICAL RULES:
>
> - Never fabricate or approximate an identifier, citation, or number. If uncertain, write UNVERIFIED.
> - Do not merge details from different papers.
> - Verify every identifier matches the title before using it.
> - Carry the model name with every number. A number without its model is unusable.
> - Note version disagreements: abstracts that differ between versions, titles that differ between preprint and published form, metadata that disagrees with the PDF.
> - Report what you could not verify, and why.
>
> Return structured markdown, one section per paper, dense and factual. Your output is data for a documentation writer, not a message to a person.

---

## Notes on using it

**Name the papers you already know, and invite more.** Listing seed papers keeps the researcher on the era; the invitation to add others is what surfaces the papers you did not know about. Both parts matter, and the second matters more. A researcher who only confirms your existing list can never correct a bad selection, which makes the whole run a slow way of writing down what you already believed.

**Read the "saw but did not cover" list every time.** It is the cheapest correction mechanism available. If a paper appears on that list from two different researchers, look at it yourself.

**Ask for the undercutting results explicitly.** Researchers default to reporting a paper's best face. The instruction to hunt for losses and caveats is what produces the material for the limitations sections, and it is the highest-value line in the brief.

**Ask for misquotes explicitly.** This is what builds the corrections file. Without the instruction it does not happen, because a researcher checking against the paper simply reports the right number and never mentions that the world says something else.

**Expect the eras to overlap at their seams.** A paper that belongs to two eras should be covered in the one where it had its effect, and mentioned in the other. Resolve this when you write, not during research.

**Read what comes back with judgment.** Researchers make mistakes and occasionally state something confidently that is wrong. Anything load-bearing, particularly a headline number you plan to put in the overview, is worth confirming yourself. If two researchers disagree, go to the paper.
