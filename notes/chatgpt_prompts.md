# Prompts for ChatGPT Plus (university proposal process)

Use these in ONE new ChatGPT chat, in this order. Wait for each answer before sending the next prompt.
Copy everything between the lines.

**Files to attach to the first message** (click the + / paperclip in ChatGPT):
1. `Thesis_Proposal.pdf` (your finished proposal, in the Thesis folder)
2. `Sample thesis proposal (6).docx` (the university sample, in Downloads)
3. `FinalTopic.pdf` (your topic summary, in the Thesis folder)

**Important:** ChatGPT can invent journal facts, impact factors and references. Check every journal
name, impact factor and paper it mentions (journal website, Google Scholar) before you use it.
Never let it change your result numbers: they come from your real experiments.

---

## Prompt 1: context and journal

```
I am an M.Sc. Software Engineering student at the University of Europe for Applied Sciences.
Attached are (1) my finished master's thesis proposal, (2) the university's sample proposal, and
(3) my short topic summary.

Important context: my experiments are already complete. All numbers, figures and tables in my
proposal are real results from 12,080 runs (5 LLMs x 4 prompting strategies x 604 Python bugs from
QuixBugs, HumanEvalFix and ConDefects). Do not change any numbers and do not invent data.

Thesis title: "Can Small and Low-Cost LLMs Fix Real Bugs? Context, Test Feedback and Cost on Old
and New Benchmarks"

Step 1: We want to make sure this proposal matches the university's process. First, identify a
subscription-based, impact-factor journal that is suitable for this work. I currently target
Empirical Software Engineering (Springer). Compare it with 2-3 alternatives (for example
Information and Software Technology and Journal of Systems and Software) in a table: scope fit,
publisher, subscription or open access, typical review time, and whether they publish empirical
studies of LLMs for program repair. Recommend one and explain why. If you are not sure about an
impact factor or a review time, say so instead of guessing.
```

## Prompt 2: research questions

```
Step 2: Here are my 5 research questions (the guide mentions 7, but 4-5 are enough for my thesis,
so please keep it at 5):
RQ1: How well do small local LLMs (1.5B-7B) and low-cost API LLMs fix bugs from the buggy code
alone, and how does repair success change with model size and type?
RQ2: How much do input/output examples (context), an iterative test-feedback loop, and their
combination improve repair success, and does the effect depend on model size?
RQ3: What are the costs in tokens, money and time per fixed bug, and which model-strategy pairs give
the best cost-effectiveness for practitioners?
RQ4: Do repair results on older public benchmarks overstate performance compared with newer bugs,
and how much of the difference is explained by bug difficulty?
RQ5: Why do generated patches fail, and do failure types differ between models and benchmarks?

Review them for the chosen journal. Are they clear, answerable with my data, and publication-ready?
Suggest small wording improvements only where needed, and explain each change.
```

## Prompt 3: figures and tables

```
Step 3: The university process asks for 4 publication-ready figures/tables per research question,
with captions. My proposal already has these (section 9), built from real data. For each RQ, check
my 4 figures/tables: is each one the right type of figure for its message, is the caption clear,
and is anything important missing? Suggest improvements to captions or figure choice. Do not create
dummy data or new numbers.
```

## Prompt 4: methodology

```
Step 4: Review my methodology (section 6) as a stepwise, bullet-point methodology. Check that it
covers the generic method, the datasets, and each research question. List anything that a reviewer
at the chosen journal would expect but is missing (for example threats to validity, reproducibility,
statistical tests).
```

## Prompt 5: introduction, objectives, contributions, abstract

```
Step 5: Based on everything above, review my introduction, research objectives, research
contributions and abstract. Point out weak or unclear sentences and suggest improvements. Keep all
numbers exactly as they are in my proposal.
```

## Prompt 6: can I publish this?

```
Step 6: I would like to publish this work. Please answer these questions for a master's student in
Germany:
1. Can I publish my thesis idea and results as a journal article, and when: before, during or after
   the thesis is graded?
2. Should my supervisors (Prof. Dr. Raja Hashim Ali and Dr. Iftikhar Ahmed) be co-authors, and what
   should I agree with them first?
3. Is it a problem for originality or plagiarism checks if the thesis and the article contain the
   same text and results? How should I handle that?
4. Should I post a preprint (e.g. on arXiv) first, and what are the pros and cons?
5. What do I need to check about the licences of the datasets (QuixBugs, HumanEvalFix, ConDefects)
   and about the terms of use of the API models I used?
6. Are there faster options, such as a workshop or conference paper, before the journal article?
Give a short step-by-step publication plan.
```

---

## After ChatGPT answers
- Save the answers (copy them into a document).
- Show me anything you want to change in the proposal; I will update it and keep the numbers correct.
- Check the university's rules on AI use and mention ChatGPT use if they require it.
