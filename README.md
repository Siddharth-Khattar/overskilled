# overskilled

A personal collection of agent skills, possibly too many. Each skill is a self-contained folder that teaches a coding agent one job, and the skills here don't need to have anything to do with each other. They are written in the open [Agent Skills](https://agentskills.io) format, so Claude Code loads them directly while other agents that support the format may be able to use them as well.

## Skills

| Skill | What it is for |
| :- | :- |
| [`lean-ci`](skills/lean-ci/) | Designs, audits and speeds up CI and delivery pipelines on any stack, so they stay fast, cheap and safe without checking less. |

## Install

The simplest way to get everything is to install the repository as a Claude Code plugin. Inside a session:

```text
/plugin install overskilled --marketplace Siddharth-Khattar/overskilled
```

Or from your shell, in two steps:

```bash
claude plugin marketplace add Siddharth-Khattar/overskilled
claude plugin install overskilled@overskilled
```

Plugin skills are namespaced, so `lean-ci` runs as `/overskilled:lean-ci`. Since the plugin carries no pinned version, an update picks up whatever is on the default branch.

If you only want one skill, clone the repository and link its folder into your personal skills directory. Claude Code follows the symlink, so a `git pull` keeps the skill current:

```bash
git clone https://github.com/Siddharth-Khattar/overskilled.git
ln -s "$PWD/overskilled/skills/lean-ci" ~/.claude/skills/lean-ci
```

Copying the folder works too, and putting it under a project's `.claude/skills/` instead makes it available to everyone working on that project. Other agents can be pointed at the same folder wherever they look for skills, since the frontmatter keeps to the `name` and `description` fields the standard defines.

## Adding a skill

1. Read [docs/writing-skills.md](docs/writing-skills.md) first: it covers the layout, the description that triggers the skill and how to test it.
2. Create `skills/<name>/SKILL.md`, where `<name>` matches the `name` field.
3. Test it on at least two different repositories or situations and revise it until a fresh agent can follow it without guessing.
4. Add a row to the table above.

## How skills get tested

A skill isn't trusted until a fresh agent, one with no memory of how it was written, has run it on at least two different repositories or situations and reported where the instructions were unclear. The skill gets revised after each round. Its description is checked too, against realistic requests that should trigger it and near-misses that shouldn't.

## License

MIT. See [LICENSE](LICENSE).
