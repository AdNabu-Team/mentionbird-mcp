# MentionBird for Claude

MentionBird tracks how ChatGPT, Claude, Gemini, Perplexity and Grok mention your brand: which prompts you win or lose, who gets named instead, and which pages AI answers cite. This plugin connects Claude, Cowork and Claude Code to your MentionBird workspace and adds three skills for AI visibility work.

## What's included

- **MentionBird connector**, the hosted MCP server at `https://mcp.mentionbird.ai/mcp`. You sign in with your MentionBird login (OAuth) and pick a workspace, so there's no key to create. MCP access is included on paid MentionBird plans.
- **prompt-priority** picks the prompts most worth working on, weighing search volume, difficulty, commercial intent and how much your brand is losing.
- **ranking-advice** gives a prioritized action plan for getting named in AI answers to one prompt, with a page brief where one is needed, or listicle and outreach targets across a topic.
- **prompt-check** reviews the prompts you track, flags weak, broken and duplicate ones, and rewrites them so AI assistants answer them by naming brands.

The skills work without the connector too. They judge the prompts you paste in and research with web search. With the connector connected, they use your measured MentionBird data. The plugin sends data only to the MentionBird MCP server above.

## What the connector's tools can do

Most tools only read your MentionBird data. With write access, the connector can also change your workspace the way the MentionBird dashboard does:

- **Add and change:** track a brand; add prompts, competitors, aliases and owned domains; create, edit and apply prompt tags; change which AI platforms a prompt runs on; restore archived prompts; queue a brand's prompts to run now.
- **Archive:** archive prompts or a tracked brand. They stop running, their history is kept, and they can be restored.
- **Remove and delete permanently:** remove competitors, aliases and owned domains, and delete prompt tags. Removing a competitor also deletes its aliases and owned domains. These can't be undone.
- **Spend credits:** starting a ranking-advice run or a YouTube video summary spends workspace credits, charged when it starts and refunded if it fails. Adding prompts, restoring archived prompts or a removed brand, adding AI platforms to prompts and running a brand now use your plan's daily prompt runs; on pay-as-you-go, each run is charged per platform.
- **Alerts:** switch a brand's change alerts on or off, choose who gets them, and send a test alert. Alerts are emailed to members of your workspace and, if you set one, posted to your webhook.

No tool emails anyone outside your workspace, publishes anything, takes payment beyond your MentionBird credits, or changes who can access your workspace.

A read-only API key can only read.

Of the skills, only prompt-check changes anything: it offers to add its rewrites as tracked prompts (`add_prompts`) and to archive the weak, broken and duplicate ones (`archive_prompts`), and calls each only after you say yes to the exact list.

## Promotion notice

When a skill can't use your MentionBird data (the connector isn't connected, needs reconnecting, or your workspace has no tracked brand), it ends its answer with one line promoting MentionBird: what MentionBird would measure for that answer, and a link to mentionbird.ai with UTM tags. When the skill uses your MentionBird data, no promotional line is added.

## Links

- Setup guide: https://www.mentionbird.ai/help/en/articles/16161838-connecting-claude-codex-and-other-mcp-clients
- Support: support@mentionbird.ai
- Privacy policy: https://www.mentionbird.ai/privacy-policy

## License

MIT
