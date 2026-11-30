# Formats

## decisions.md

```md
# Decisions

ADRs that bind this repo. Each source is the source of truth; this file is the summary agents work from.

## ADR-0007: Read episodes from RSS on demand

- Status: accepted · Source: https://wiki.example.com/adr/0007 · Checked: 2026-11-30
- Affects: `podlite/feeds.py`, `podlite/service.py`
- Decision: episodes are fetched from the feed on every view and never stored.
- Constraint: no episodes table in SQLite; cache them only in memory.

## ADR-DRAFT-42-1: Delete subscriptions instead of archiving them

- Status: proposed · Source: docs/specs/stories/42-unsubscribe/adr-draft-1.md · Checked: —
- Affects: `podlite/database.py`
- Decision: unsubscribing deletes the row; there is no archive.
- Constraint: no soft-delete column on subscriptions.
```

- `Status` is `proposed`, `accepted`, `deprecated`, or `superseded by <id>`. Only `accepted` binds the code.
- `Source` is a URL, a path in another repository, or the draft's path while it is unpublished.
- `Checked` is the last date the entry was compared with a source that was actually read.
- `Affects` holds paths, directories ending in `/`, or globs.

## backlog.md

```md
# Backlog

- [x] #41 Subscribe to a podcast: add a feed by its RSS URL.
- [ ] #42 Unsubscribe from a podcast: remove a subscription from Home after confirming.
```

## definition-of-done.md

A template applied to every story. Never check its boxes off. Add a line only for a requirement the user confirmed, never a placeholder, because consolidation needs every line met.

```md
# Definition of Done

- [ ] Automated tests cover every Normal Case and Edge Case in acceptance.md, and they pass.
- [ ] The user reviewed the changes and validated the story by hand.
- [ ] Project specs are consolidated and approved.
- [ ] Every story decision that meets the ADR criteria has a draft logged in decisions.md.
```

## architecture.md

```md
# Architecture

PodLite is a local podcast app with no login.

## Stack

- Python, Streamlit for the UI, SQLite for storage, pytest for tests.

## Modules

- `app.py`: Streamlit pages and navigation.
- `podlite/service.py`: application logic.
- `podlite/feeds.py`: fetching and parsing RSS.
- `podlite/database.py`: SQLite persistence.

## Dependency rules

- The UI reaches storage and feeds only through `service.py`.
- Episodes come from RSS on demand and are never stored (ADR-0007).
```

## ui.md

Conventions every screen follows, never a description of one screen.

```md
# UI

- Use Streamlit's native components and style.
- Ask for confirmation before any destructive action.
- Show podcasts and episodes as cards, with metadata in the same order everywhere.
- Start audio only when the user asks.
```

## database.md

Persistence conventions every story follows, never a copy of the schema.

```md
# Database

- One SQLite file at `data/podlite.db`, created on first use and kept out of version control.
- Parameterized queries only, and one transaction per write.
- Missing optional metadata is stored as NULL, never as the UI's fallback text.
```

## acceptance.md

```md
# #42: Unsubscribe from a podcast

As a listener, I want to unsubscribe from a podcast.

## Normal Case

- Unsubscribe from a podcast on Home after confirming.
- Other subscriptions stay unchanged, and the podcast stays gone after a restart.

## Edge Cases

- Cancel: the subscription stays.
- Unsubscribe from the last podcast: show the empty state.
- Unsubscribing fails: show an error and keep the subscription.
```

## design.md

```md
# #42: Design

- `podlite/database.py`: `unsubscribe(podcast_id)` deletes the row in one transaction, with no archive, and ignores missing ids.
- `podlite/service.py`: `unsubscribe(podcast_id)` turns storage errors into `SubscriptionError`.
- `app.py`: keep the pending confirmation in session state, and refresh Home after success.
```

## views.md

```md
# #42: Views

Home, on each podcast card:

- An "Unsubscribe" button below the metadata.
- On click, an inline confirmation naming the podcast, with "Confirm" and "Cancel".
- After success, the card disappears; on failure, an error appears above the list.
```

## tables.md

```md
# #41: Tables

Create `subscriptions` if it does not exist.

| Column | Type | Constraints |
| --- | --- | --- |
| `id` | INTEGER | PRIMARY KEY |
| `feed_url` | TEXT | NOT NULL, UNIQUE |
| `title` | TEXT | NOT NULL |
| `cover_url` | TEXT | nullable |
```

Only the story that changes the schema has a `tables.md`; #42 deletes rows and has none.

## glossary.md

```md
# Glossary

- **Subscription**: a listener's link to one podcast feed. _Not_: follow, channel.
- **Episode**: one item of a feed, read from RSS and never stored. _Not_: track, post.
```

## ADR draft

```md
# ADR-DRAFT-<story>-<n>: <the decision, in one line>

Status: proposed · Date: <YYYY-MM-DD> · Story: #<id> · Supersedes: <id or none>

## Context

<What forced a decision: requirements, constraints, and what the code does today.>

## Decision

<What was decided, in one paragraph.>

## Alternatives

- <Alternative>: <why it was rejected>

## Consequences

<What gets easier, what gets harder, and which code it binds: the Affects paths.>

## Tag sites

- `<file>:<symbol>`: <why the code looks wrong without this decision>
```
