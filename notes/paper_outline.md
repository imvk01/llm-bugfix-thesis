# Journal article plan (target: Empirical Software Engineering)

A structure for the article, not article text. Write it with your co-authors after agreeing authorship
(see `notes/publication_review/`). Check the journal's current "Submission guidelines" page before you start:
template, length, data availability statement and AI-use rules can change.

## Working title
Can Small and Low-Cost LLMs Fix Real Bugs? Context, Test Feedback and Cost on Old and New Benchmarks

## Sections and what goes in them
| Section | Content | Reuse from the thesis/proposal |
|---|---|---|
| Abstract | Context, objective, method, results, conclusion (EMSE often uses a structured abstract) | Proposal abstract numbers |
| 1 Introduction | Problem, gap, 5 RQs, contributions | Proposal sections 1-4, 8 |
| 2 Background and related work | APR, LLM repair, feedback loops, contamination | `notes/literature_notes.md` |
| 3 Study design | Benchmarks, models, strategies C0-C3, prompts, test oracle, statistics | Proposal section 6, Appendix B, F |
| 4 Results (RQ1-RQ5) | One subsection per RQ, answer first | Figures/tables 1.1-5.2 in `results/proposal/` |
| 5 Discussion | Practical guidance, small vs API models, Haiku giving up, benchmark gap | Thesis chapter 5 |
| 6 Threats to validity | Internal, construct, external, conclusion; AI-assigned labels (no second rater); API nondeterminism | Proposal section 10 |
| 7 Conclusion | Answers to RQ1-RQ5, future work | Thesis chapter 7 |
| Data availability | Link to the repository (or a Zenodo snapshot with DOI) and dataset licences | README "Data licences" |
| Declarations | Funding (none), competing interests, author contributions (CRediT), AI-use statement | |

## Choose fewer figures than the proposal
A journal article usually shows the strongest 6-8 items. Suggested set: Table 2.1 (main results), Figure 1.1,
Figure 2.2 (feedback rounds), Figure 3.1 (accuracy vs time), Table 3.2 (recommendations), Figure 4.1 + Table 4.1
(benchmark gap), Table 5.2 (failure labels). Move the rest to an online appendix.

## Before submission checklist
- [ ] Authorship and author order agreed with Prof. Dr. Raja Hashim Ali and Dr. Iftikhar Ahmed
- [ ] University rules on publishing before/after grading checked
- [ ] AI-assigned failure labels and the missing second rater disclosed as a limitation
- [ ] Every number checked against `results/analysis/report.md`
- [ ] Repository public (or a Zenodo snapshot with DOI) and README reproduces the results
- [ ] Dataset licences and attribution stated; benchmark code in results kept under its original licence
- [ ] AI-use statement written according to the journal's policy
- [ ] Journal template used; references complete; figures readable in black and white
- [ ] Cover letter: what is new (small vs low-cost API models, cost per fix, old vs new benchmarks, failure taxonomy)
