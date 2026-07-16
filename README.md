# Digentic

**A configurable digest engine that reads your feeds and tells you what is worth your time.**

Point it at a set of RSS feeds, describe in plain English what you care about, and Digentic pulls new items on a schedule, uses Claude to filter and summarize them against your interests, and delivers a short digest so you can vet what is worth a deep read before diving in.

> 🚧 **Status: early development.** The design is scoped and the build is starting feature by feature. This README describes what Digentic is and how it is put together. The roadmap below tracks what is built, in progress, and planned.

## The problem

Keeping up with a fast-moving field means drowning in feeds. arXiv alone pushes hundreds of papers a day, and that is before newsletters, blogs, and release notes. Most of it is noise for any given person, but the signal is buried in the volume, so you either skim everything shallowly or miss things.

Digentic is a triage layer in front of that firehose. It does not try to replace reading. It decides what is worth reading, summarizes it so you can judge fast, and leaves the deep read to you.

## What it is, and what it is not

- It **triages and summarizes**. It filters items by relevance to a stated interest profile and writes a short summary plus a "why it matters" line for each survivor.
- It does **not** evaluate research quality or correctness. That needs the full source and real judgement. Digentic is a filter and a summary, not a reviewer.

## Design principle: sources and interests are config, not code

The pipeline is generic. Everything that changes per use case lives in configuration:

- **Feeds**: a list of RSS or Atom feed URLs.
- **Interest profile**: a plain-English description of what matters to you, which is what Claude filters against.
- **Delivery**: the channel and schedule.

Swap the config and the same workflow serves any topic. The primary demo is generative-AI and ML research (arXiv), but a "startup and product news" profile is one config away. Standardizing on RSS as the input is what makes this near free: most of the world already publishes it.

## Tech stack

| Layer | Choice | Why |
| --- | --- | --- |
| Orchestration | [n8n](https://n8n.io), self-hosted via Docker | Visual workflow automation. The whole pipeline is one canvas, easy to reason about and versioned as an exported JSON file. |
| LLM | Claude (Haiku) | Cheap and fast for filtering and summarizing. Prompt caching on the shared interest-profile context keeps cost near zero. Provider-swappable. |
| Sources | RSS / Atom feeds | Nearly everything publishes RSS, so adding a source is a config change, not new code. |
| State | SQLite or a Google Sheet | Remembers already-seen items so nothing is summarized twice, and stores raw item text so a retrieval layer can be added later. |
| Delivery | Discord or email | Where the finished digest lands. |

## Architecture

```mermaid
graph LR
    CFG["config
    feeds + interest profile"] --> P
    T["schedule
    (daily)"] --> P
    subgraph P["n8n pipeline"]
      F["fetch feeds"] --> D["dedupe
      vs seen items"]
      D --> S["score relevance
      (Claude)"]
      S --> SU["summarize
      (Claude)"]
      SU --> A["assemble digest"]
    end
    P --> OUT["deliver
    Discord / email"]
    D <--> ST[("state store")]
```

On each run the pipeline reads the configured feeds, drops items already recorded in the state store, asks Claude to score the rest against the interest profile, summarizes the ones above the threshold, assembles the digest, and delivers it.

## Configuration

The only things that change per use case are the feeds and the interest profile, plus delivery. Kept deliberately small.

```jsonc
{
  "feeds": [
    "https://export.arxiv.org/rss/cs.LG",
    "https://export.arxiv.org/rss/cs.CL"
  ],
  "interest_profile": "RAG, LLM evaluation, agent orchestration, retrieval. Skip pure theory and vision-only papers.",
  "relevance_threshold": 6,
  "delivery": { "channel": "discord", "schedule": "daily 08:00" }
}
```

## Roadmap

Build a walking skeleton first, then add configurability and robustness.

- **Phase 1**: walking skeleton. One feed, fetch new items, summarize each with Claude, deliver to Discord.
- **Phase 2**: config-driven. Move feeds and the interest profile into config, loop over multiple feeds, add the relevance-scoring and threshold step.
- **Phase 3**: dedupe and state, so runs never repeat content.
- **Phase 4**: prove it is agnostic. Add a second config and show the swap works, then polish the digest format.
- **Phase 5** (optional): "ask my archive". A small retrieval feature over stored items that answers a question grounded in what you have already seen, with citations.

## License

[MIT](LICENSE)
