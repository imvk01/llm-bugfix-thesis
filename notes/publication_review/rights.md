# Dataset licensing and model-provider terms

## Dataset repositories and redistribution

### Takeaway
QuixBugs has an explicit MIT license. HumanEvalFix is the HumanEvalPack benchmark in the BigCode OctoPack project; the project and Hugging Face dataset identify MIT licensing, but HumanEvalPack's Python subset is explicitly identical to OpenAI HumanEval and component-level provenance should be retained. ConDefects states that dataset material is CC BY-SA 4.0 and toolkit code is MIT; its README's legal-compliance assertions are the authors' position, not independent legal clearance.

### Cited Findings
- The QuixBugs repository is a multilingual repair benchmark and its LICENSE grants permission to use, copy, modify, publish, distribute, sublicense, and sell, subject to retaining the copyright and permission notice; it disclaims warranties. [QuixBugs repository](https://github.com/jkoppel/QuixBugs); [LICENSE](https://github.com/jkoppel/QuixBugs/blob/master/LICENSE)
- OctoPack identifies HumanEvalPack as an extension of OpenAI HumanEval, with six languages and repair, explain, and synthesis tasks; it says the HumanEvalPack data and repository code are MIT licensed. Its README separately notes CommitPack samples carry originating repository licenses, but that caveat is explicitly about CommitPack/CommitPackFT. [OctoPack repository](https://github.com/bigcode-project/octopack)
- Hugging Face identifies the `bigcode/humanevalpack` dataset license as MIT and the Python split as 164 rows. The dataset card points to OctoPack and says the Python split is exactly the same as OpenAI Python HumanEval. [HumanEvalPack dataset page](https://huggingface.co/datasets/bigcode/humanevalpack); [dataset card](https://huggingface.co/datasets/bigcode/humanevalpack/blob/main/README.md)
- OpenAI's original `human-eval` repository contains an MIT LICENSE. [OpenAI HumanEval LICENSE](https://github.com/openai/human-eval/blob/master/LICENSE)
- ConDefects README states that data is CC BY-SA 4.0 and toolkit code is MIT, and links those license texts. Its repository includes separate `Code`, `Lib`, and `Tool` components. [ConDefects repository and README](https://github.com/appmlk/ConDefects); [LICENSE file](https://github.com/appmlk/ConDefects/blob/main/LICENSE)
- ConDefects states its source programs came from AtCoder, and argues its collection complies with U.S. DMCA and fair-use rules. Those are dataset-author assertions, not a ruling, third-party rights audit, or AtCoder permission grant. [ConDefects README](https://github.com/appmlk/ConDefects)

### Inferences
- For publication or a public artifact, cite the benchmark paper and repository, preserve notices, and provide separate license attribution for each component. MIT conditions are usually straightforward for distributing code/data copies, while CC BY-SA adds attribution and share-alike obligations to distributed/adapted dataset material; obtain institutional legal advice on whether a particular combined artifact is an adaptation.
- Avoid packaging full benchmark source files in a paper supplement unless necessary. Link to upstream and release only experiment code, prompts, metrics, and non-infringing derived results when that is enough for reproducibility. If redistributing dataset rows, include the applicable license and notices and document the exact version/split.

### Gaps
- The repository's broad MIT declaration for HumanEvalPack does not itself establish that every upstream translated HumanEval-X component or every contributed sample was cleared under the same terms. Confirm component provenance for the exact split and snapshot before substantial redistribution.
- I did not independently inspect all source files, commit history, AtCoder terms at the collection dates, or determine whether CC BY-SA applies to every individual ConDefects file and annotation. Dataset-card/repository declarations do not resolve copyright questions in source code submitted by third parties.

## Anthropic and OpenAI API use in research

### Takeaway
Research evaluation through the official APIs is generally distinct from using model outputs to train a competing model. Anthropic's current Commercial Terms prohibit using the service to build a competing product or train competing AI models; OpenAI's policies welcome research publications and its API terms assign outputs to customers, subject to having rights in inputs and other agreement terms. Disclose model/provider, exact model version/date, prompts/settings, and human review in the research paper; follow the target institution, funder, and venue policies as well.

### Cited Findings
- Anthropic Commercial Terms govern API keys, effective when accepted or first accessed. They say customers retain input rights, own outputs (as between the parties and subject to applicable law), and Anthropic may not train on Customer Content from Services. [Anthropic Commercial Terms](https://www.anthropic.com/legal/commercial-terms)
- Those terms prohibit accessing the service to build a competing product or service, including training competing AI models, or supporting another party's attempt, absent express approval. [Anthropic Commercial Terms](https://www.anthropic.com/legal/commercial-terms)
- OpenAI's Services Agreement (effective Jan. 1, 2026) governs API and business/developer services; the API data guide says API data is not used to train or improve models unless the customer opts in, but abuse-monitoring logs may retain prompts/responses up to 30 days by default, with listed exceptions. [OpenAI Services Agreement](https://openai.com/en-GB/policies/services-agreement/); [API data controls](https://developers.openai.com/api/docs/guides/your-data)
- OpenAI business terms state the customer retains input rights, owns outputs as between the parties (subject to law), and must have all rights/licenses/permissions to submit inputs; customer is responsible for output use and accuracy. [OpenAI Business Terms](https://openai.com/policies/may-2025-business-terms/)
- OpenAI's Sharing & Publication Policy expressly welcomes research publications related to the API. Its separate first-party written-content policy calls for clear AI-role disclosure and human responsibility when publishing content created in part with the API; it is framed around first-party written content, so whether it applies directly to a scholarly paper reporting experimental outputs is not explicit. [OpenAI Sharing & Publication Policy](https://openai.com/policies/sharing-publication-policy/)
- OpenAI policy prohibits representing AI output as human-generated; general OpenAI terms require users to have rights/licenses/permissions for submitted content. [OpenAI Terms of Use](https://openai.com/en-GB/policies/row-terms-of-use/)

### Inferences
- Sending benchmark source code to an API requires permission to submit that input; public availability alone is not permission. The licenses listed above appear to permit ordinary research use, but research teams should check their exact dataset component licenses, provider agreement in force on the run date, account type, and institutional procurement terms.
- Publishing prompts, outputs, or model-generated patches may reproduce benchmark code. An API provider's assignment/ownership language does not grant rights to third-party input text reproduced in outputs. Review outputs for copied benchmark material and distribute only when the underlying license allows it.
- A sound methods disclosure should state provider and endpoint, model identifier/version, access date or date range, prompt and decoding parameters, number of runs, any human selection/editing, and that the model produced the relevant outputs. This is practical research transparency; the cited provider policies do not establish a universal journal-specific disclosure rule.
- API evaluation/benchmarking should not be turned into output collection for training or distilling a competing model without checking provider terms and obtaining written permission where required, particularly for Anthropic.

### Gaps
- Provider terms and usage policies can change; verify the terms accepted by the actual account at the time of use. The cited OpenAI Business Terms page is an older dated page, while its Services Agreement is effective Jan. 1, 2026; the exact signed/accepted agreement controls.
- No target journal, university, ethics board, or funder policy was specified, so venue-specific AI disclosure and data protection requirements remain unresolved. The general provider materials do not provide a universal scholarly disclosure template.
- Whether repeated benchmarking of a provider's model is allowed in a particular competitive/evaluation context under Anthropic's broad restriction could depend on purpose and implementation; the terms do not expressly carve out all academic benchmarking. Seek written clarification if the study is designed to train, distill, or commercially reproduce a competing model/service.
