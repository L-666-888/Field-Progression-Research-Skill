# Field Progression Research Skill

**Point it at a research field. Get back a verified, readable history of how that field actually moved.**

Not a summary of papers. An argument about what changed at each turn, which result forced the next one, and where the field still disagrees with itself, supported by evidence that was checked rather than recalled.

Every citation is confirmed against the publisher's own page. Every benchmark number is pulled from the paper's own tables and carries the model and baseline that produced it. Every code link is loaded to confirm it resolves. Every figure is downloaded and inspected. Anything that cannot be confirmed is labeled UNVERIFIED rather than quietly smoothed into confident prose.

It also writes down what it got wrong on the way: a corrections file of results the field routinely misquotes, and a per-era record of which papers were considered and rejected.

## What you get

```
README.md              overview, the through-line table, links to each era
01-<era>.md            one file per era
02-<era>.md
...
corrections.md         results that circulate in a wrong form, with the correct version
```

Every paper is written up in the same six sections, so you can skim across twenty papers or read one closely:

```
### Citation                  authors, venue, links, code, version warnings
### The question              one sentence, plainly asked
### Result                    the paper's proposed answer, then the evidence
### Mechanism
    #### Data                 what the dataset actually contains
    #### Setup                models, sizes, sample counts, key settings
    #### Method               numbered steps
    #### Metric               what it measures and why it matters
### Impact and innovation     what changed, what descends from it
### Limitations and what could be improved
```

Findings go in bullets and number comparisons go in tables, because a wall of prose is where readers lose the thread. Specialized terms are defined the first time they appear. Three of the four bundled scripts exist to keep those properties from eroding over a long writing session.

## See it before you install it

**[examples/llm-finetuning](examples/llm-finetuning/)** is real, unedited output: a history of LLM finetuning across 6 eras, 41,000 words, 64 verified papers, and 29 documented misquotes. Read the [overview](examples/llm-finetuning/README.md), or jump straight to [corrections.md](examples/llm-finetuning/corrections.md), which is the part you cannot get anywhere else.

## Why it exists

Most AI-generated literature reviews fail in the same three ways, and this skill is built around preventing each one.

**Fabricated or mismatched citations.** A plausible-looking paper ID attached to the wrong paper is the most common failure in this genre. The skill verifies every identifier against the title on the publisher's own page, and drops anything it cannot confirm instead of hedging it.

**Numbers separated from their conditions.** Most misquoted results in circulation are a real number that lost its model or its baseline along the way. A famous prompt-engineering result is widely reported as an "8x improvement" when the paper reports 8.4 percentage points, on a model most write-ups name incorrectly. The skill carries the model and the baseline alongside every number, and collects the errors it finds into a corrections file.

**Broken figures that pass every check.** Paper hosting services answer requests for figures they failed to convert with HTTP 200, content-type `image/png`, and an image reading "no image available". Status-code checks pass and the document is broken. The bundled verifier downloads and inspects the bytes.

The corrections file usually turns out to be the most useful artifact, because it is the part a reader cannot get anywhere else.

## Install

**Claude Code** (CLI, desktop app, or IDE extension):

```bash
git clone https://github.com/L-666-888/Field-Progression-Research-Skill ~/.claude/skills/field-progression
```

**The destination folder must be named `field-progression`**, matching the skill's own name, even though the repository is named differently. The command above already does that.

On Windows, `~/.claude/skills/` resolves to `C:\Users\<you>\.claude\skills\`. If you run Claude Code with a custom `CLAUDE_CONFIG_DIR`, install into `<that directory>/skills/` instead.

Restart your session. The skill loads automatically and triggers on requests like "trace the history of X" or "how did Y evolve". You can also invoke it by name with `/field-progression`.

**Project-scoped instead of global:** clone into `<your-project>/.claude/skills/` to make it available only in that project.

**Claude apps and other agents:** the skill is plain markdown plus four standalone Python scripts. Any agent that can read files and browse the web can follow `SKILL.md` directly. For the Claude web and desktop apps, zip the folder and upload it under Settings, Capabilities, Skills.

## Requirements

Deliberately minimal, so it works on a default setup:

- **Web search and page fetching.** Any agent with browsing.
- **Python 3.7+** for the four scripts. Standard library only, nothing to install.
- **Subagents are optional.** With them, the skill dispatches many short researchers in parallel, which is both faster and substantially cheaper. Without them, it works sequentially and produces the same output.
- **No other skills required.** The verification protocol and writing standards are bundled, not borrowed. It does not depend on any research or editing skill being installed.

## The scripts

All four run standalone. You can use them without the skill.

**Find the real figure URLs for a paper**, with captions, screened for placeholders:

```bash
python scripts/find_figures.py 2201.11903
```

```
=== 2201.11903 ===
  [arxiv-html] 1 candidate image(s)
    OK OK                   208,496 B  https://arxiv.org/html/2201.11903v6/new-pull-figure-landscape.png
        caption: Figure 1: Chain-of-thought prompting enables large language models to tackle...
```

It also tells you when a paper's figures are vector graphics with no image file anywhere, which is common and which no amount of URL guessing will solve.

**Verify a finished document set** by content rather than by status code:

```bash
python scripts/verify_assets.py docs/
python scripts/verify_assets.py docs/ --links    # also check external links
```

Checks remote images (downloaded, hashed, screened for known placeholders, confirmed to be real image bytes), local images, internal links, and duplicate images embedded under different captions, which usually means a wrong URL was copied. Exits non-zero on failure, so it works in CI.

Point it at finished output, not at `templates/`. The templates contain deliberate placeholder links and will report failures.

**Check the template held:**

```bash
python scripts/check_structure.py docs/
```

Verifies the six sections are present and ordered, that Mechanism carries its four labelled parts, that every Result section has bullets or a table, and that bullet density and file length have not drifted into prose. This is the check that catches the slow erosion of a template over a long writing session, which is the most common way this kind of document goes wrong.

**Enforce the writing rules:**

```bash
python scripts/check_style.py docs/
python scripts/check_style.py docs/ --strict    # warnings become failures
```

Catches em dashes, curly quotes, emoji, the AI vocabulary, title-case headings, and runs of bolded label bullets. Paper titles used as headings are exempt, and a file can opt out with `<!-- style-check: skip-file -->`. It checks the mechanical tells only. It cannot tell you whether the argument is any good.

## Repository contents

| Path | What it is |
|---|---|
| `SKILL.md` | The workflow the agent follows |
| `references/verification.md` | Anti-fabrication protocol, the misquote taxonomy, the figure trap |
| `references/document-structure.md` | Full templates for the overview, era files, and corrections |
| `references/writing-style.md` | Readable-for-beginners rules, and the patterns that make writing read as machine-generated |
| `references/research-brief.md` | The brief handed to each per-era researcher |
| `references/adapting-to-fields.md` | Using it outside computer science: which databases and identifiers |
| `scripts/find_figures.py` | Figure discovery and placeholder screening |
| `scripts/verify_assets.py` | Whole-document asset and link verification |
| `scripts/check_structure.py` | Template compliance and scannability enforcement |
| `scripts/check_style.py` | Mechanical enforcement of the writing rules |
| `templates/` | Skeletons for each output file |
| `examples/` | Real output from a full run, with its gates passing |

## What the scripts do and do not do

Worth knowing before you run them on anything sensitive.

- **They write no files and run no other programs.** No `subprocess`, no `eval`, no deletion. They read markdown and print a report.
- **They read no credentials.** No environment variables, no `.netrc`, no cookies, no auth headers.
- **`check_style.py` and `check_structure.py` are entirely offline.**
- **`find_figures.py` contacts two hardcoded hosts only**, `arxiv.org` and `ar5iv.labs.arxiv.org`, with read-only GET requests.
- **`verify_assets.py` fetches the URLs found in your markdown.** That is the point of it, but it means that if a draft contains a private, signed, or tokenized URL, the script will request it. With `--links` it requests every external link, not just images. Do not point it at documents containing secrets in URLs.
- **No telemetry.** Nothing is reported anywhere. The User-Agent names the tool and its purpose and carries nothing about you.

## Scope and honest limits

- **It cannot make a field simple that is not.** Narrowing the topic beats widening it. A verified history of one technique is worth more than a superficial history of a discipline.
- **The limitations sections are judgment, not fact.** They are the assessment of whoever ran the skill. The output labels which criticisms are cited from later published work and which are the author's own reading.
- **Verification reduces fabrication, it does not eliminate it.** Check anything load-bearing before you cite it, particularly a headline number you intend to repeat.
- **The scripts understand arXiv out of the box.** Other fields need a different lookup source. `references/adapting-to-fields.md` covers what to change, and the whole-document verifier is already field-agnostic.

## Contributing

Useful additions, roughly in order of value:

- **New placeholder hashes.** If you find another host that serves a "conversion failed" image with a success code, add its md5 to `PLACEHOLDER_HASHES` in `scripts/verify_assets.py`.
- **Field adapters** for `find_figures.py`, for PubMed, ACL Anthology, or a publisher HTML endpoint.
- **New misquote patterns** for `references/verification.md`, if you find a category of error not already listed.

Issues and pull requests welcome.

## Credits

The list of machine-writing tells in `references/writing-style.md` is adapted from [Wikipedia:Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), maintained by WikiProject AI Cleanup, which catalogues these patterns from a large volume of observed cases. The text here is rewritten, but the underlying observations are theirs.

## License

MIT. See [LICENSE](LICENSE).
