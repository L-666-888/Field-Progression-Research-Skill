# Adapting to fields outside computer science

The workflow is field-agnostic. The verification tooling is not: the bundled scripts understand arXiv, because that is where the machine learning literature lives. Everything else transfers with a change of source.

What must hold in any field:

1. Every identifier is checked against the title on the publisher's own page.
2. Every number carries the conditions that produced it.
3. Unconfirmed claims are labeled, never softened.
4. Figures are verified by content before being embedded.

## Where to verify, by field

| Field | Primary identifier | Verify against | Notes |
|---|---|---|---|
| Machine learning, physics, maths | arXiv ID | arxiv.org/abs/ID | Bundled scripts work directly. Check for a published version too, since titles change. |
| Computational linguistics | ACL Anthology ID | aclanthology.org | The canonical record for the field. Preprint and published versions often differ. |
| Biomedicine, life sciences | PMID, DOI | pubmed.ncbi.nlm.nih.gov, doi.org | Check for retractions and expressions of concern. This matters more here than anywhere else. |
| Chemistry, materials | DOI | doi.org, publisher site | Supplementary information often holds the real experimental detail. |
| Medicine, clinical | PMID, trial registry ID | pubmed, clinicaltrials.gov | Verify the registered protocol against the published outcome. Outcome switching is common and reportable. |
| Economics, social science | DOI, working paper number | NBER, SSRN, RePEc, journal site | Working paper and published versions can differ substantially in results, not just wording. |
| Cross-field | DOI | Semantic Scholar, Crossref, OpenAlex | Good for finding citation relationships and later disputes. |

## The parts of the scripts that are arXiv-specific

`find_figures.py` builds arXiv HTML and ar5iv URLs from an arXiv ID. To adapt it, change the two URLs it constructs to your publisher's HTML endpoint. The extraction logic (pull image sources, pair with captions, download, screen for placeholders) is generic and does not need touching.

`verify_assets.py` is fully generic. It reads whatever URLs are in your markdown and checks the bytes. The only field-specific part is `PLACEHOLDER_HASHES`, which lists known "conversion failed" images. If your publisher serves its own placeholder, download it once, take its md5, and add it there. That is a two-line change and it is worth doing before you write anything.

## Field-specific things worth checking

**Medicine and biology.** Check retraction status on every paper, every time. Check whether the trial was pre-registered and whether the reported primary outcome matches the registered one. Effect sizes with confidence intervals are the number to record, not p-values.

**Any field with a replication literature.** Look for direct replications and report them. In fields with known replication problems, a famous result's replication status is more important than its original effect size and belongs in the result section rather than the limitations.

**Fields where industry publishes.** Separate peer-reviewed work from technical reports and engineering blogs, and label which is which. A vendor's own evaluation of its own product is evidence, but of a different kind.

**Fields with preprint culture.** Date by first preprint, since that is when the idea entered the field. Note the publication date separately.

**Fields without preprints.** Publication date is the date. Be aware that review delays of a year or more mean the chronology of publication can differ from the chronology of discovery, and say so if it matters to your story.

## Adjusting era structure

The default of 4 to 6 eras covering a few decades fits a fast-moving field. For a field with a century of history, either widen the eras or narrow the scope. Narrowing is usually better: a verified history of one technique beats a superficial history of a discipline.

For slow-moving fields, an era may be defined by an instrument or a dataset becoming available rather than by a paper. That is fine. The rule is that the era has a thesis, not that it has a founding paper.
