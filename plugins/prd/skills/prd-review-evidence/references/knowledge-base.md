# P2 · Knowledge base evidence

Investigate only the steps, conditions, and outcomes that matching code has yet to establish for the current E ID. Exceptions apply when the user requests a knowledge-base-only check or a comparison of sources. Before searching, write down the known steps and gaps so a general overview cannot displace established facts.

## Find a usable entry

1. Start with the knowledge base the user specifies and visible project indexes. Then check accessible business knowledge bases, team wikis, or actively maintained module guides. Use available files, connectors, or document tools in read-only mode. Indexes are navigation aids only. Follow them to the original entry that records the behavior. Never send internal search terms to public search engines.
2. Start with business terms, trigger conditions, and expected outcomes. Narrow the search as needed with aliases, events, jobs, APIs, or state names. Check the original text and relevant conditions. Titles, summaries, tables of contents, and search similarity scores are insufficient.
3. Verify who maintains the entry, what it applies to, its version or effective period, how the behavior is triggered, its prerequisites, and the last update time. Keep access time separate from update time. Record missing details. Outdated material, entries of unclear applicability, and entries covering a different scenario cannot support recommendations for this scenario.
4. Classify material by the origin of its content. Maintained rule collections, business manuals, and module documentation may qualify as P2. Treat republished historical requirements, meeting decisions, and isolated agreements as [P3](documents.md). If code inspection is allowed and you find readable code for the target version, return to P1 and check the call chain. A snippet in a knowledge base alone cannot justify a higher tier.

## When to stop

- When you find an applicable entry, give the recommendation, its conditions, and the implementation outcome that still needs verification. Record the knowledge base name, entry, section or anchor, link or path, version or update time, access time, and reason for using a lower tier. Once you have a recommendation for an outcome, there is no need to keep collecting historical documents for it.
- If access is denied, no knowledge base is available, only indexes turn up, entries do not apply, or coverage is limited to some branches, record the actual limitation. Consult P3 only for remaining gaps. When sources at the same tier conflict, list each source and its conditions. Do not use P3 to resolve the conflict.
- If the user permits only a knowledge base search, stop here. Even if the knowledge base says “Released to production,” you cannot mark existing behavior as Verified without matching code.
