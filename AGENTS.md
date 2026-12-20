# overskilled

A collection of unrelated agent skills in the Agent Skills format.

- Each skill lives in `skills/<name>/SKILL.md`; the folder name equals the `name` field.
- Follow `docs/writing-skills.md` when adding or changing a skill.
- When a skill is added, renamed or removed, update the table in `README.md`.
- Skills are discovered from `skills/` by the plugin manifests in `.claude-plugin/`; after changing those manifests, run `claude plugin validate .` from the repository root.
