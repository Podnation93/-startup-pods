# startup-pods

An [MCP](https://modelcontextprotocol.io) server that exposes tools for
**agent swarms** and **the council**.

- **Agent swarms** — spawn and manage groups of agents, then fan tasks out
  across every agent in a swarm and collect their results.
- **The council** — convene a weighted panel of advisors that deliberates on a
  question, casts votes (aye / nay / abstain), and returns a verdict.

## Install

```bash
pip install -e ".[dev]"
```

## Run

The server speaks MCP over stdio:

```bash
startup-pods
```

Register it with an MCP client (e.g. Claude Desktop / Claude Code):

```json
{
  "mcpServers": {
    "startup-pods": {
      "command": "startup-pods"
    }
  }
}
```

## Tools

### Swarms

| Tool | Description |
| --- | --- |
| `create_swarm(name, objective?)` | Create a new swarm. |
| `list_swarms()` | List all swarms and their status. |
| `get_swarm(swarm_id)` | Inspect a swarm, its agents, and task history. |
| `add_agent(swarm_id, name, role?)` | Add an agent to a swarm. |
| `dispatch_task(swarm_id, prompt)` | Fan a task out to every agent and collect results. |
| `terminate_swarm(swarm_id)` | Terminate a swarm and take its agents offline. |

### Council

| Tool | Description |
| --- | --- |
| `council_roster()` | Show the current council members. |
| `set_council(members)` | Replace the roster (`[{name, perspective, weight?}]`). |
| `council_deliberate(question)` | Deliberate and vote; returns verdict + ballots. |

A deliberation tallies **weighted** votes against a quorum and returns one of
`passed`, `rejected`, `tied`, or `no_consensus`, along with every member's
ballot and rationale.

## Wiring in real agents

The orchestration, tally, and verdict logic is real and fully tested. The single
seam where a real LLM / agent backend plugs in is:

- `SwarmRegistry(runner=...)` in `swarms.py` — `runner(agent, prompt) -> str`
- `Council(voter=...)` in `council.py` — `voter(member, question) -> (Vote, rationale)`

By default these return deterministic placeholders so the server runs and tests
pass with no external dependencies.

## Test

```bash
pytest
```
