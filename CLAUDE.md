# CLAUDE.md

## i18n-first

- i18n-first: never hard-code user-facing English (templates, components, Python, JS, emails, API/MCP messages for people). Use the repo's translation layer; if none exists for this surface, flag it in the PR rather than hard-coding. Use English as the source. Keep glossary terms in English: Prompts, Sources, Searches, Agents, MCP, MentionBird, engine names, plan names, API, REST, webhook, Slack. Exempt (stay English, fixed): MCP tool names/descriptions/schemas and machine-facing API error codes and field names. Use plural forms for counts and placeholders for full sentences, never concatenated fragments.
