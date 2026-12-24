# P3 · Evidence from relevant documents or agreements

Use this tier for gaps that remain after checking source code and the knowledge base, or for materials the user specifies for comparison. Stay within the user's scope.

- Prioritize historical PRDs, design notes, API documentation, change logs, review minutes, or explicit team agreements directly related to the same business scenario and outcome. Use original sources supplied by the user, referenced by the project, or accessible within the authorized scope. Titles, secondhand accounts, and guesses about common practice cannot substitute for the source.
- Record the material's name, section or original wording, link or path, revision or date, access time, and applicable conditions. For manual excerpts, keep only the necessary quotation and its source. Mark statuses such as proposed, agreed, or deprecated only when the text establishes them. Recency alone does not show that a change took effect.
- Separate historical material from decisions for this release. Designs in older documents are for reference only. When the user or current PRD explicitly adopts an agreement, list the adopted part as a current requirement. This does not establish that the behavior already exists.
- Explain only what the material says, how it relates to the question, and which step still needs proof. When nothing usable is available, write “Unable to verify” and state what would enable verification. When versions disagree, list the differences and leave the product decision open.

For example, a historical proposal to aggregate data once a day establishes only the interval proposed at that time. To verify that aggregation actually runs daily, check the scheduling configuration and execution logic for the relevant version.
