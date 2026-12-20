# Interview

Short rounds of multiple-choice questions about the decisions that belong to the user. Usually two to four rounds; one round is at most four questions.

Where the rounds sit: rounds 1 and 2 in process step 3, round 3 at the end of step 4 once the diagnosis exists, round 4 in step 5 only if something is still open.

## Rules

- **Decisions only.** Anything the repository, the CI system or the pipeline record can answer is looked up, not asked. If you catch yourself asking for a fact, go and read it.
- **A question earns its place only if the answers lead to different plans.** Drop it otherwise; never pad.
- **The tables below are a bank, not a script.** Take the rows whose "ask when" holds. Aim for rounds of three or four questions: when a round would have one or two, merge it into the next one, unless those are the only decisions open. A project whose record already settles everything gets a single short confirmation round, or none.
- **Recommended option first,** labelled as recommended, chosen from what scouting found. Each option says in a few words what it leads to. Offer two to four options; the user can always answer in their own words.
- **Ground every question in a finding.** "Your checks take 4m 25s and tests are 46% of that" before "how much is speed worth".
- **Use the structured question tool** when the environment has one (four questions per call, options with short labels). Otherwise send the round as a numbered list with lettered options and wait.
- **Ask dependent questions only after their prerequisites are answered.** That is what the rounds are for.
- **Record answers** in the pipeline record at the end, so they are not asked again.
- **Stop when no open decision would change the plan,** even if that is after two rounds. Go to a fourth round only when the diagnosis exposed trade-offs that the earlier rounds did not cover.
- **Never recommend unasked** what the ask-each-time list in SKILL.md covers (visibility, spending, paid runners, protections, credentials, deletions). Put it as a question with its effect stated.

## Round 1: priorities and limits

Before any design. Pick the questions scouting left open.

| Topic | Ask when | Typical options |
|---|---|---|
| What matters most | Always, unless project docs rank it | Speed first, then cost / Cost first, then speed / Balanced with a stated budget |
| Budget and plan | The plan or spending limit is unknown, or usage is near the allowance | Stay inside the free or included allowance / A stated monthly cap / Cost is not a constraint |
| Where the project is headed in the next 6 to 12 months | Always for greenfield; for brownfield when growth would change the design | Stays one deployable with a small team / More services or packages / Many parallel contributors or agents / Going public or open source |
| Cost levers that change the project itself | Cost is a priority and the lever exists | Keep the repository and runners as they are / Open to a different runner host / Open to changing visibility or plan |
| Risk appetite on the main line | No merge rules exist, or they are loose | Main line always green, changes wait / Allow fast merges, fix forward / Depends on the environment |
| Who lands changes, and how many at once | Flow is unclear from history | One person / A small team / Several agents in parallel |
| Scope of this run | Brownfield with many findings likely | Audit and report only / Fix safety and quick wins / Full overhaul in stages |

## Round 2: flow and delivery

Greenfield: design choices. Brownfield: confirm intent behind what exists.

| Topic | Ask when | Typical options |
|---|---|---|
| Environments | Not defined, or only production exists | Staging then production / Production only with strong checks / Preview per change plus production |
| How production is released | No release process, or it is ad hoc | Manual promotion of a proven build / Automatic after staging is healthy / Tagged releases |
| Review requirement | Merge rules do not say | No human approval, checks decide / One approval / Approval only for risky paths |
| Local gate | No hook exists, or the team's stance is unknown | Run automatically before push / A command people and agents run themselves / Inside the landing command only |
| Hosting and deploy tool | Greenfield, nothing chosen | Use what the project docs name / Recommend one for this stack / Decide later, checks only for now |
| Vendor | Greenfield, repository host offers CI | The host's built-in CI / Another named vendor / No preference |
| Secrets model | Deploy credentials are long-lived or broadly scoped | Short-lived identity where supported / Scoped long-lived token / Leave as is |

## Round 3: trade-offs the diagnosis found

Built from findings. Each question states the measured cost of both sides.

| Trade-off | Ask when | Typical options |
|---|---|---|
| Parallel jobs cost more billed time for less waiting | A split would raise cost | Split, accept the extra cost / Tune the single job / Split only the slowest part |
| Reusing a build from the proving run | The deploy rebuilds what a check built | Reuse the verdict, rebuild on the main line / Reuse verdict and build (single trust domain) / No reuse |
| Cache the installed dependency tree | Install time is significant and the preconditions hold | Cache the package store / Cache the installed tree / No change |
| Cheaper runner class for light jobs | Light jobs exist and a cheaper class is offered | Move them, watch the limits / Keep one runner class |
| Bursts of parallel changes | History shows re-check pile-ups | Native merge queue / Batch landings / Accept serial landings for now |
| Tests outside the pipeline | Slow or browser suites exist | Keep on demand / Run on a schedule or before release / Run on every change |
| Scans and supply chain | No vulnerability scan, or unpinned third-party steps | Add a cheap scan to the always-run job / Dependency update automation / Not now |
| Dead storage | Old cache or artifact families found | Delete now / Let them expire |

## Round 4: scope and go-ahead

Only if something is still open after the plan is drafted.

| Topic | Ask when | Typical options |
|---|---|---|
| Order of work | Stages could be ordered differently | Recommended order / Fastest visible win first / Safety items only |
| How to treat findings that cost more | A recommended change raises cost or risk | Accept / Skip / Decide after measuring |
| Where to record decisions | The project has no pipeline record (this is the one place that question is asked) | In the existing engineering doc / A new short file / Do not record |

## When no one can answer

Follow the rule in SKILL.md. Write into the report only the rounds and questions that apply, each with its options and the option you assumed, so the user can correct them in one pass. Do not write out rounds you would have skipped.
