# What the number of agents counts: all 337 records of the catalogue, 17 November 2026

Every record of the catalogue with the outcome of its screening, the kind of number it states, the number with its qualifier, the configuration the number belongs to and the basis of the reading. This is a screening of the whole catalogue, not 337 primary sources read in full: the basis says how far each reading went. The numbers describe the records of this catalogue; they are not an estimate of a typical swarm in the field.

**The rule.** N is the largest configuration of interacting LLM contexts (trajectories) that an executed experiment confirms, in the version of the source and the part of it that was read. A planner, an admission judge of a shared memory, a critic or a node that takes the final decision counts when it is established that a model runs it inside that configuration. An external grader, monitors, a mechanical vote or average, and repetitions of the experiment add no participants. Taking turns excludes nobody. Names of roles without a stated number of instances give no size. Independent answers that are only merged mechanically are another kind of number (parallel); once a model reads the others' answers to aggregate, criticize or solve, the whole graph is one interacting configuration. A composition that is not fully established is kept as a bound, not as an exact number.

| Outcome | Records | Meaning |
|---|---|---|
| C | 144 | A comparable configuration of interacting participants is stated: the record is in one of the two samples, team or society |
| O | 76 | The number counts another unit or another configuration (see the kind) |
| X | 17 | No number in the material that was actually read |
| U | 25 | Not read beyond the catalogue row or the abstract: a gap of reading, not a statement that the work gives no size |
| E | 75 | Outside the quantitative count for a stated reason (an essay, a duplicate address, part of another record, a physical swarm, prehistory) |

## The two samples

A median is given as an interval where the sample holds bounds: its lower end takes every bound at its lower end, its upper end takes every bound at its upper end (an unknown upper end ranks above all other values). The composition of the sample is fixed; the interval is not a confidence interval.

| Sample | Records | Median | Exact / approximate / peak / bound | From 10 | From 100 | From 1,000 | Largest |
|---|---|---|---|---|---|---|---|
| team | 78 | 9 | 69 / 2 / 1 / 6 | 36 (possibly 38) | 13 (possibly 17) | 5 (possibly 11) | 10,000 |
| society | 66 | 10.5–12 | 63 / 0 / 0 / 3 | 36 (possibly 37) | 19 (possibly 21) | 4 (possibly 6) | 2,000 |

"From 10" counts the records whose number is at least 10 even at its lower end; "possibly" adds the bounds that could reach the threshold.

**Teams of 1,000 or more: 5, of them 3 exact and 2 approximate.** "On the order of 10,000" is an approximate number and does not establish a team of 10,000 or more.

- `openai-navier-stokes`: approximate ('on the order of 10,000'); a lab's report: no single agent and no smaller group was run with the same tokens
- `cursor-scaling`: approximate (a peak of about 2,000 named in an interview); a company's blog series: no control run
- `agensh-1024`: exact; a preprint that varies team size from 1 to 1,024 at equal wall-clock time, not equal compute; the team of 1,024 ran on one task
- `compass-kilo-flocks`: exact; simulated robots, each with its own trace of a frozen language model, that exchange through a trained spatial transformer; sizes 8-1,024 (embodied control, not tool-using agents)
- `anthropic-fable-team-scaling`: exact; a lab's report of one run, set beside an earlier formalization made with another model and under a researcher's direction

**Bounds in the samples.**

- `aggagent` (team), ≥17: Summary Aggregation (SummAgg), a baseline measured in the same work at K = 8: eight independent rollouts, eight model-written summaries of their trajectories and one final model call that aggregates the summaries, at least 17 contexts; a trajectory longer than the context window is summarized in a cascade over chunks, and the number of those calls is not stated (arXiv 2604.11753v3, Sec. 2-3, Table 2, App. A.4 and D.2). The paper's own method, AggAgent, is smaller: eight rollouts plus one aggregation agent that inspects the trajectories with tools, nine contexts (K = 1/2/4/8)
- `delm-shared-context` (team), ≥4: four worker trajectories that exchange results through a verified shared context (arXiv 2606.10662v1, Sec. 3.2, 4.2, App. A.3); an LLM verifier admits records and a model compresses the context, and how many separate contexts these add is not established. Four is exact for the workers, a lower bound for the whole system
- `mo-models-mo-problems` (team), ≥116: LLM-as-a-judge architecture at the full pool: five generations from each of 23 models (115 answer contexts) plus at least one context of the judge, which first picks the best answer of each model and then selects among up to eight models at a time in a tournament; how many separate judge contexts that takes is not established, so 116 is a lower bound (arXiv 2609.17306v1, Sec. 3). The judge, gpt-oss-120b, is itself one of the 23 models. The paper's routing and majority-vote architectures involve no model reading other answers
- `self-moa` (team), ≥31: 30 samples of one model plus an LLM aggregator that reads them, at once or through a sliding window (6-30 samples; arXiv 2502.00674v1, Sec. 5); the main setting has six proposers and an aggregator. One further run adds samples of a second model after the 30, and their number is not stated: a lower bound
- `swarmevolve` (team), ≥761: the whole interacting graph of the largest executed setting: ten swarms of 75 latent agents each, ten summarizers and at least one parameter-tuning agent, at least 761 contexts (arXiv 2611.08483v1: Sec. 3 forms 10 swarms per round; each summarizer reads the KV caches of the two thirds of its swarm that a novelty filter keeps; a tuning agent reads the best program and proposes up to eight one-number edits per round; the programs of a round enter the archive that the next round's swarms read from; App. A.2 runs 75 agents per swarm with the setup of Sec. 4). The number is derived from this description: the authors state no total, the number of contexts behind the tuning edits is not stated, and repeated rounds are not added up. One swarm of that setting is 75 + 1 = 76 contexts; the default setting has ten swarms of 45 (30 kept), 450 latent agents, with the same ten summarizers and the tuner
- `tran-kiela-equal-budget` (team), ≥5: Parallel-roles: four role workers (Solver, Fact Extractor, Skeptic, Second Solver) plus an LLM aggregator that reads their outputs, five contexts. The main Sequential architecture has a planner, step agents and an aggregator, and the number of steps, set by the planner per question, is not reported; Debate has two debaters and an aggregator; Ensemble has several workers and an LLM judge (arXiv 2604.02460v2, Sec. 4.3, App. D). Five is a lower bound for the largest executed configuration
- `ai-village` (society), >30: more than 30 together (42 names over time)
- `aligned-agents-biased-swarm` (society), ≥7: 4 in series (baseline); spindle prompts list 7 agents; depth-stack size not read
- `beyond-the-transcript` (society), 100–101: 100 LLM bidders (N = 25/50/75/100; arXiv 2608.19161v1, Sec. 5 and 6.3, Table 4) and one auctioneer whose implementation by a model is not established: 100-101 participants as described. Shared weights do not make the bidders one agent

## Chosen scenarios

Packages of alternative readings that scripts/scale_types.py enumerates: every combination of the switches below, each at the two extremes of the censored values (all bounds at their lower end; all at their upper end, unknown upper ends above every other value). They are chosen scenarios with their denominators, not all the uncertainty there is, and their ranges are not confidence intervals.

| Layer | Switches | Scenarios | Team median | Teams | Society median | Societies |
|---|---|---|---|---|---|---|
| baseline | none | 2 | 9 | 78 | 10.5–12 | 66 |
| classification | exclude_embodied_compass, delegated_misalignment_as_society, ai_organizations_as_society | 16 | 9 | 75–78 | 10–13 | 66–68 |
| evidence and precision | exclude_four_unread_full_pdfs, exclude_two_approximate_counts, exclude_card_only_coherence | 16 | 8.5–9 | 72–78 | 10–12 | 65–66 |
| hybrid scope | include_llm_components_of_hybrids | 4 | 9 | 78 | 10.5–14 | 66–68 |
| date scope | first_appearance_date_excludes_ashery | 4 | 9 | 78 | 10–12 | 65–66 |
| rule scope | narrow_rule_without_model_aggregated_ensembles | 4 | 8–9 | 74–78 | 10.5–12 | 66 |
| all switches together | all 9 | 1024 | 7–9 | 65–78 | 10–15 | 64–70 |

What each switch does:

- `exclude_embodied_compass`: leaves out `compass-kilo-flocks`.
- `delegated_misalignment_as_society`: counts `delegated-misalignment` as a society.
- `ai_organizations_as_society`: counts `ai-organizations` as a society.
- `include_llm_components_of_hybrids`: adds `gasim` as a society of 100, `human-ai-consensus` as a society of 18.
- `exclude_four_unread_full_pdfs`: leaves out `opus55-card`, `opus5-card-multiagent`, `fable51-card-multiagent`, `avalon-m1`.
- `exclude_two_approximate_counts`: leaves out `openai-navier-stokes`, `cursor-scaling`.
- `exclude_card_only_coherence`: leaves out `coherence-driven-contagion`.
- `first_appearance_date_excludes_ashery`: leaves out `ashery-conventions`.
- `narrow_rule_without_model_aggregated_ensembles`: leaves out `aggagent`, `mo-models-mo-problems`, `self-moa`, `swarmevolve`; takes `behavioral-probes-information-flow` as 7, `tran-kiela-equal-budget` as 3. The alternative rule that the disposition rejected: independent proposals followed only by a model's aggregation are not counted as one configuration. Four records leave the teams; Behavioral Probes is counted by its DAG of seven and Tran and Kiela by its Debate architecture (two debaters and an aggregator), a lower bound.

## Corrections after the screening package

The screening of all 337 records by a read-only reader on 17 November 2026, normalized and arithmetically checked by the integrator at 10:12 UTC (337 rows: C 137 = 71 teams + 66 societies, O 83, X 17, U 25, E 75). That package is kept as evidence; the corrections below were decided after it and are part of this file.

- `tran-kiela-equal-budget`: outcome O, type parallel, n 4, q = → outcome C, type team, n 5, q >=. Every architecture of the paper ends in a model that reads the workers' outputs: an interacting graph, not independent attempts. Source: the author's check of the seven records filed as independent attempts, by the rule of the same disposition.
- `aggagent`: outcome O, type parallel, n 8, q = → outcome C, type team, n 17, q >=. The aggregator is an LLM agent that reads the other trajectories: an interacting graph. Source: the author's check of the seven records filed as independent attempts, by the rule of the same disposition. At milestone 3 the row had n 9, q =; see the next section.
- `delm-shared-context`: outcome C, type team, n 4, q = → outcome C, type team, n 4, q >=. The verifier is inside the flow of information, but the number of auxiliary contexts is not established: a lower bound. Source: the parent's disposition of 17 November 2026, 11:03 UTC, after the independent check of the registry.
- `multi-agent-ai-control-fakelab`: outcome C, type society, n 9, q = → outcome C, type society, n 10, q =. The planner is an internal participant of the measured configuration: 9 executors + 1 planner. Source: the parent's disposition of 17 November 2026, 11:03 UTC, after the independent check of the registry.
- `consensus-not-verification`: outcome O, type parallel, n 125 → unchanged. Checked in the saved primary text (arXiv 2603.06612v1, Sec. 3-4): the five aggregation rules are mechanical (majority, highest confidence, confidence-weighted, prediction-weighted, Surprisingly Popular) and no respondent sees another's answer: stays an independent sample. Source: the author's check of the seven records filed as independent attempts, by the rule of the same disposition.
- `mo-models-mo-problems`: outcome O, type parallel, n 115, q = → outcome C, type team, n 116, q >=. In the judge architecture a model reads the other models' answers and selects the system's answer: an interacting graph. Source: the author's check of the seven records filed as independent attempts, by the rule of the same disposition. At milestone 3 the row had n 116, q =; see the next section.
- `beyond-the-transcript`: outcome C, type society, n 100, q = → outcome C, type society, n 100, q >=, upper 101. 100 bidders are confirmed as model-backed; whether the auctioneer is a further LLM context is not established, so the total is 100-101. Source: the parent's disposition of 17 November 2026, 11:03 UTC, after the independent check of the registry.
- `self-moa`: outcome O, type parallel → outcome C, type team, n 31, q >=. The aggregator is a model that reads the proposals: an interacting graph. Source: the author's check of the seven records filed as independent attempts, by the rule of the same disposition.
- `swarmevolve`: outcome O, type parallel, n 75, q = → outcome C, type team, n 761, q >=. The summarizer is a model that reads the latent agents' reasoning: each swarm is an interacting graph. Source: the author's check of the seven records filed as independent attempts, by the rule of the same disposition. At milestone 3 the row had n 76, q =; see the next section.
- `behavioral-probes-information-flow`: outcome O, type parallel, n 8, q = → outcome C, type team, n 10, q =. Returned from the independent attempts: the experts' answers go to a model critic and its assessment to a model that decides. Source: the parent's disposition of 17 November 2026, 11:03 UTC, after the independent check of the registry.
- `shared-item-level-error`: outcome O, type parallel, n 30, q = → outcome C, type team, n 30, q =. Rounds 2 and 3 are an exchange between the agents of a team, run for teams of up to 30. Source: the author's check of the seven records filed as independent attempts, by the rule of the same disposition.
- `epistemic-admission`: outcome C, type team, n 6, q = → outcome C, type team, n 7, q =. The admission judge takes part in the working flow of information; the consumer probe and the external grader do not. Source: the parent's disposition of 17 November 2026, 11:03 UTC, after the independent check of the registry.

## Changes after the acceptance of milestone 3

Three rows changed after the independent acceptance of milestone 3 (17 November 2026). The rule of counting is the same; in each of them the composition of the largest executed configuration was read too narrowly or stated as exact. The values of milestone 3 are kept here and, in the list above, as 'at_milestone_3'.

- `swarmevolve`: n 76, q = → n 761, q >=. By the rule of this file taking turns excludes nobody and an exchange through results makes one configuration: the ten swarms of a round, their summarizers and the tuning agent read one archive of programs, so the unit is the round's whole graph and one swarm (76) is a component of it. Source: the parent's closing decision of 17 November 2026, 17:18 UTC, after the independent acceptance of milestone 3; the cited lines of the saved primary text were re-read by the author.
- `mo-models-mo-problems`: n 116, q = → n 116, q >=. One judge model is not one judge context: the stratified tournament makes several calls, and their number is not stated, so 116 is a lower bound and not an exact size; the judge model is one of the 23, there are not 24 distinct models. Source: the parent's closing decision of 17 November 2026, 17:18 UTC, after the independent acceptance of milestone 3; the cited lines of the saved primary text were re-read by the author.
- `aggagent`: n 9, q = → n 17, q >=. N is the largest executed configuration of the work, and the work also measures SummAgg, where each of the eight trajectories gets its own model-written summary before a model aggregates them: 8 + 8 + 1; the nine of the paper's own method is kept in the description. Source: the parent's closing decision of 17 November 2026, 17:18 UTC, after the independent acceptance of milestone 3; the cited lines of the saved primary text were re-read by the author.

## Differences from the registry of 3 October 2026

Rows whose number is not the one the registry of 3 October kept, each with its reason. The registry itself is unchanged.

- `tran-kiela-equal-budget`: the registry counted four parallel executors; the aggregator that reads their outputs is a model and counts (five), and the paper's main Sequential architecture may be larger: a lower bound.
- `aggagent`: the registry counted the eight rollouts; the largest executed configuration of the work is its SummAgg baseline, with eight model-written summaries and a final aggregation call after the rollouts (at least 17), and the paper's own method has nine.
- `agensh-1024`: the registry kept 1,020, the peak of non-idle identities in the published replay; the team of the run has 1,024 agents.
- `harness-design-long-running`: the registry filed the work as one agent; the described system has three agents with separate contexts (planner, generator, evaluator) that hand files to one another.
- `dochkina-drop-hierarchy`: the registry kept 16; Table VI of the paper reports systems of up to 256 agents (Series 3).
- `multi-agent-ai-control-fakelab`: the registry filed the executors as one agent because they act in sequence; nine executors with separate contexts and one LLM planner are ten participants.
- `anthropic-project-swap`: the registry kept 8; the largest live trading floor had 115 agents (201 over six pools is another unit).

## Basis of a reading

- `AP`: a source check recorded by the independent code-and-numbers review of 17 November 2026 (not necessarily a reading of the whole paper).
- `AP-`: the same review, where the full PDF did not open.
- `AP-position`: the same review's position on how the record is classified.
- `MP`: fragments of the primary source extracted by a model on 17 November 2026 for the screening of the catalogue; not a full reading.
- `PD`: direct reading of the primary text by the supervisor of the screening.
- `IV`: relevant sections of the primary text read directly by the integrator on 17 November 2026.
- `FV`: relevant sections of the primary text read by the author of this edition on 17 November 2026 (texts kept with hashes).
- `AV`: relevant sections of the primary text read by the independent check of the scale registry on 17 November 2026.
- `R`: the scale note of the registry of 3 October 2026.
- `N`: the primary source as read for the November 2026 edition.
- `R10`: a decision of the correcting pass of 17 November 2026.
- `card`: the survey's card of the work.
- `row`: the row of a related-work table only.
- `abs`: the abstract only.
- `map`: the same address as another record (map rules of 12 November).
- `part_of`: a constituent of another record.
- `additions`: the file of additions of 17 November.
- `delta`: the registry delta of 19 October.
- `scaleJSON`: the exclusion recorded in the scale file of milestone 2.
- `author page`: the author's page of the work.
- `M3`: the closing decision of 17 November 2026 after the independent acceptance of milestone 3: the cited lines of the saved primary text were re-read by the acceptance reader and by the author.

## C. Comparable configurations (144)

### team (78)

Interacting LLM contexts of one configuration that work on a joint task whose result was measured for the group (solved tasks, code, a proof, an answer).

- `collaboration-gap`, 2: The Collaboration Gap: Exploration and Benchmarking of Open-World Agentic Cooperation — pairs (grader separate) [R; AP]
- `delegated-misalignment`, 2: Delegated Misalignment: How Multi-Agent Structures Amplify LLM Safety Risks — principal + subordinate; joint outcome (rule as weakest-agent) [R; AP-position]
- `parallact-shared-codebases`, 2: Decentralized Multi-Agent Coordination and Communication in Shared Codebases — 2 agents in one repository [N; AP]
- `stronger-mas`, 2: Stronger-MAS: Multi-Agent Reinforcement Learning for Collaborative LLMs — all reported teams have 2 agents [MP]
- `weakest-agent`, 2: Only as Safe as the Weakest Agent: A Break That Appears Only When the System Is Multi-Agent — orchestrator + subagent [N; AP]
- `zero-shot-coordination-2026`, 2: Zero-Shot Coordination among LLM Agents — Dec-POMDP pairs; other environments' counts not visible [MP]
- `collaboration-serving-users`, 3: Does Multi-Agent Collaboration Pay When Agents Serve Users? — orchestrator + database agent + policy advisor [MP]
- `deliberative-crowds`, 3: The Wisdom of Artificial Deliberative Crowds — 3 agents of different providers [R; AP]
- `harness-design-long-running`, 3: Harness design for long-running application development — planner+generator+evaluator agents; file handoffs; sequential (contested) [R; MP]
- `homogeneous-panel-collapse`, 3: Measuring Collapse and Correction in Homogeneous-Panel LLM Debate — 3 copies discussing answers [R; AP]
- `project-vend-2`, 3: Project Vend: Phase two — 3 named agents (4th not established) [R; AP]
- `sat-teams`, 3: Self-Organizing Agent Teams Learn to Reason Together — teams of 3 mixed agents [R; AP]
- `talk-isnt-always-cheap`, 3: Talk Isn't Always Cheap: Understanding Failure Modes in Multi-Agent Debate — 3 agents per debate; majority answer [MP]
- `cooperbench`, 4: CooperBench: Why Coding Agents Cannot be Your Teammates Yet — 4 in a 46-task supplementary run (main = pairs) [R; AP]
- `coral`, 4: CORAL: Towards Autonomous Multi-Agent Evolution for Open-Ended Discovery — 4 co-evolving agents [R; AP]
- `delm-shared-context`, ≥4: Decentralized Multi-Agent Systems with Shared Context — four worker trajectories that exchange results through a verified shared context (arXiv 2606.10662v1, Sec. 3.2, 4.2, App. A.3); an LLM verifier admits records and a model compresses the context, and how many separate contexts these add is not established. Four is exact for the workers, a lower bound for the whole system [R; AP; AV; PD]
- `gemini4-argon-minecraft`, 4: A team of Gemini 4 Argon agents beats Minecraft — 4 peers [N; AP]
- `illusion-multi-agent-advantage`, 4: The Illusion of Multi-Agent Advantage — DyLAN 4 (2-6 = investors in the task) [R; AP]
- `interaction-tax`, 4: The Interaction Tax: When Communication Erases Diversity in Multi-Agent Teams — sequential 4-agent chain (Table 15); MoA separate [R; AP]
- `latentmas`, 4: Latent Collaboration in Multi-Agent Systems — sequential planner/critic/refiner/solver (hierarchical at least 4) [MP]
- `swarmsafe-delta`, 4: SwarmSafe-Delta: Isolating Message Effects on LLM Agent Safety — teams of 2 and 4 [N; AP]
- `debate-or-vote`, 5: Debate or Vote: Which Yields Better Decisions in Multi-Agent Large Language Models? — 5 agents (ablation 1-5) [R; AP]
- `fable51-card-multiagent`, 5: System Card: Claude Fable 5.1 & Claude Mythos 5.1 (multi-agent passages: §6.2.1 internal deployment monitoring, §6.4.1 audit blind spots, §8.13 Multi-Agent ProgramBench; also §6.1.1 and §6.5.3) — fixed team 5 [R; AP-]
- `lm-teams-distributed-systems`, 5: Language Model Teams as Distributed Systems — teams 1-5 [R; AP]
- `loop-back-authority`, 5: Loop-Back Authority in LLM Agent Teams: A Paired Experiment on Flat and Hierarchical Coordination — 4 workers + manager (judge panel separate) [MP]
- `test-time-communication`, 5: Scaling Discovery through Test-Time Communication — teams 2-5 in one container [R; AP]
- `tran-kiela-equal-budget`, ≥5: Single-Agent LLMs Outperform Multi-Agent Systems on Multi-Hop Reasoning Under Equal Thinking Token Budgets — Parallel-roles: four role workers (Solver, Fact Extractor, Skeptic, Second Solver) plus an LLM aggregator that reads their outputs, five contexts. The main Sequential architecture has a planner, step agents and an aggregator, and the number of steps, set by the planner per question, is not reported; Debate has two debaters and an aggregator; Ensemble has several workers and an LLM judge (arXiv 2604.02460v2, Sec. 4.3, App. D). Five is a lower bound for the largest executed configuration [R; FV]
- `when-does-marl-help`, 5: When Does Multi-Agent RL Improve LLM Workflows? Workflow, Scale, and Policy-Sharing Tradeoffs — orchestrator + 3 workers + synthesizer (Voting 4; Eval-Opt 2) [MP]
- `context-language-models`, 6: Context Language Models — 6 agents in Software World (one 24 h run) [R; AP]
- `too-polite-to-disagree`, 6: Too Polite to Disagree: Understanding Sycophancy Propagation in Multi-Agent Systems — 6 agents; 5 rounds; majority accuracy [MP]
- `diversity-collapse`, 7: Diversity Collapse in Multi-Agent LLM Systems: Structural Coupling and Collective Failure in Open-Ended Idea Generation — 3 usual; ablation to 7 [R; AP]
- `epistemic-admission`, 7: A Benchmark and Diagnostic Study of Epistemic Admission in Shared Agent Memory — six writers plus one LLM admission judge that decides which records enter the shared memory, in the largest configuration (arXiv 2609.30813v1, Sec. 3.1, 4.2-4.3, App. E and R); policies without the judge have six. The consumer's final probe is replayed from the committed transcript and the assertion grader is external: neither is counted [N; AP; AV]
- `hiddenbench`, 7: Systematic Failures in Collective Reasoning under Distributed Information in Multi-Agent LLMs (HiddenBench) — 3-4 main; ablation to 7 (v4) [R; AP]
- `scaling-teams-or-time`, 7: Scaling Teams or Scaling Time? Memory Enabled Lifelong Learning in LLM Multi-Agent Systems — sweep 1/3/5/7 [R; AP]
- `masbench-2026`, 8: MASBench: Benchmarking LLM-based Multi-Agent Collaboration under Partial Observability — Reasoning 2; Scheduling 5; Game 4-8 (Table 1) [MP]
- `simas-scaling`, 8: Scaling Behavior of Single LLM-Driven Multi-Agent Systems — 1-8 agents answering in turn (one base model) [N; AP]
- `teams-hold-experts-back`, 8: Multi-Agent Teams Hold Experts Back — teams 2/4/8 [R; AP]
- `agentnet-decentralized`, 9: AgentNet: Decentralized Evolutionary Coordination for LLM-based Multi-Agent Systems — 3/5/7/9 agents (executor-pool limit separate) [MP]
- `automated-w2s-researcher`, 9: Automated Weak-to-Strong Researcher — 9 per team (2 teams) [R; AP]
- `avalon-m1`, 9: Avalon-M1 — manager + up to 8 hired agents [N; AP-]
- `caid`, 9: Effective Strategies for Asynchronous Software Engineering Agents — 1 manager + up to 8 engineers (main 1+2 / 1+4) [MP]
- `kim-scaling-agent-systems`, 9: Capable language models can outgrow the benefits of collaboration (Nature Machine Intelligence, 2026); preprint title: Towards a Science of Scaling Agent Systems (arXiv:2512.08296) — sizes 1-9 (base 3) [R; AP]
- `behavioral-probes-information-flow`, 10: Behavioral Probes for Information Flow in LLM Swarms — eight expert nodes, then a Critic and a FinalDecision node: 10 executed LLM nodes in the full configuration (arXiv 2610.25966v1, Sec. 3.2.1, App. C.2). Other tested configurations: a DAG of seven (App. E.1) and a chain of five (App. C.3) [MP; AV; PD]
- `cost-of-consensus`, 10: The Cost of Consensus: Isolated Self-Correction Prevails Over Unguided Homogeneous Multi-Agent Debate — 10 per team (5+5 mixed) [R; AP]
- `heterogeneous-swarms`, 10: Heterogeneous Swarms: Jointly Optimizing Model Roles and Weights for Multi-LLM Systems — LLMs in a DAG (pool 10; scaling 2-10) [MP]
- `opus5-card-multiagent`, 10: System Card: Claude Opus 5 — §8.11 Multi-Agent (8.11.1 Multi-Agent BrowseComp; 8.11.2 Multi-Agent ProgramBench; 8.11.3 Multi-Agent Harnesses; 8.11.4 Evaluation Methodology), with the related alignment passage §6.1.3 — fixed team up to 10 copies (async subagents uncapped) [R; AP-]
- `wideseek-r1`, 11: WideSeek-R1: Exploring Width Scaling for Broad Information Seeking via Multi-Agent Reinforcement Learning — lead + 10 subagents [R; AP]
- `mpt-self-orchestration`, 12: Learning Self-Orchestration in Decentralized Agent Swarms — 3 main; 3-12 scaling [N; AP]
- `agora-git-memory`, 13: Agora: Git as Shared Memory for Collective AutoResearch — 13 working accounts (+3 manual sessions; setup account excluded) [R; AP]
- `autoscientists`, 14: AutoScientists: Self-Organizing Agent Teams for Long-Running Scientific Experimentation — up to 14 workers; sequential calls; start-up admin excluded [R; AP]
- `ai-organizations`, 16: AI Organizations are More Effective but Less Aligned than Individual Agents — organisation sizes 3-16 [R; AP]
- `anthropic-c-compiler`, 16: Building a C compiler with a team of parallel Claudes — 16 parallel agents (sessions not equated to agents) [R; AP]
- `diversity-scaling`, 16: Understanding Agent Scaling in LLM-Based Multi-Agent Systems via Diversity — 2-16 [R; AP]
- `openai-gpt56-ultra`, 16: GPT-5.6: Frontier intelligence that scales with your ambition — agents in published charts (shown mode only) [R; AP]
- `s3-swarm-scaling`, 16: s³: Simple Scaling of Swarms via Cooperative Multi-agent RL — train 4; evaluate N up to 16 (largest evaluated) [N; AP; MP]
- `when-agents-coordinate`, 16: When Agents Coordinate: Measuring Coordination in Multi-Agent AI Coding — chain of 16 (main grid up to 8) [R; AP]
- `aggagent`, ≥17: Agentic Aggregation for Parallel Scaling of Long-Horizon Agentic Tasks — Summary Aggregation (SummAgg), a baseline measured in the same work at K = 8: eight independent rollouts, eight model-written summaries of their trajectories and one final model call that aggregates the summaries, at least 17 contexts; a trajectory longer than the context window is summarized in a cascade over chunks, and the number of those calls is not stated (arXiv 2604.11753v3, Sec. 2-3, Table 2, App. A.4 and D.2). The paper's own method, AggAgent, is smaller: eight rollouts plus one aggregation agent that inspects the trajectories with tools, nine contexts (K = 1/2/4/8) [R; FV; M3]
- `coding-team-compute-allocation`, 17: Scaling Inference-Time Compute with Teams of Coding Agents — lead + 16 [N; AP]
- `economy-of-minds`, 17 (peak): Economy of Minds: Emerging Multi-Agent Intelligence with Economic Interactions — living agents per episode (Table 6: 10-17; App. E.5: 14); one auction winner acts per step [MP]
- `ringelmann-effect`, 30: The Ringelmann Effect in Multi-Agent LLM Systems: A Scaling Law for Effective Team Size — up to 30; 3 rounds [R; AP]
- `shared-item-level-error`, 30: Shared Item-Level Error Limits the Aggregation of Small Language Models in Fermi Estimation — teams of 2-30 agents of one model: round 1 gives independent answers, in rounds 2 and 3 every agent sees its teammates' answers and revises (main sweep, Table 1 and Sec. 3.3 and 6 of arXiv 2611.16315v1); the aggregation of the answers itself is a geometric mean. The paper analyses debate at N = 5 [N; FV]
- `self-moa`, ≥31: Rethinking Mixture-of-Agents: Is Mixing Different Large Language Models Beneficial? — 30 samples of one model plus an LLM aggregator that reads them, at once or through a sliding window (6-30 samples; arXiv 2502.00674v1, Sec. 5); the main setting has six proposers and an aggregator. One further run adds samples of a second model after the 30, and their number is not stated: a lower bound [row; FV]
- `worse-together`, 52: Worse Together: How Performance Breaks Down in Multi-User Multi-Agent Teams — clinic config up to 52 (usually 4/8/16) [R; AP]
- `orch-embodied`, 56: Organizational Principles Enable Collective Intelligence in Embodied AI — 50 executors + 6 managers [R; AP]
- `anthropic-patterns`, 80: Patterns and problems in emerging multiagent systems — largest game swarm [R; AP]
- `opus55-card`, 100: System Card: Claude Opus 5.5 (multi-agent sections: §8.12 Multi-agent; alignment passages §6.1.1, §6.3.1, §6.4.11, §6.5.3, §7.2.3, §5.1.3) — team sizes up to 100; 24 h attempts [R; AP-]
- `parallel-agent-teams`, 100: Test-Time Compute Scales Better with Parallel Agent Teams — 10x10 main; 100 on 4 tasks [N; AP]
- `silo-bench`, 100: Silo-Bench: A Scalable Environment for Evaluating Distributed Coordination in Multi-Agent LLM Systems — up to 100 all active each round [R; AP]
- `mo-models-mo-problems`, ≥116: Mo' Models, Mo' Problems: How to best select model pools when designing Multi-Agent Systems — LLM-as-a-judge architecture at the full pool: five generations from each of 23 models (115 answer contexts) plus at least one context of the judge, which first picks the best answer of each model and then selects among up to eight models at a time in a tournament; how many separate judge contexts that takes is not established, so 116 is a lower bound (arXiv 2609.17306v1, Sec. 3). The judge, gpt-oss-120b, is itself one of the 23 models. The paper's routing and majority-vote architectures involve no model reading other answers [R; card; FV; M3]
- `scalemas-substrate`, 128: Scaling Multi-Agent Intelligence with Substrate-Centric Coordination — 4 in control; grown to 128 [N; AP]
- `waggle-2026`, 128: Waggle: Learning One Anonymous Local Law for Self-Organizing LLM Swarms — N=16/32/64 main; frozen law at 128 (App. C.2); per-node controller call [MP]
- `dochkina-drop-hierarchy`, 256: Drop the Hierarchy and Roles: How Self-Organizing LLM Agents Outperform Designed Structures — agents per system; Table VI N=256 (Series 3; ~45% self-abstained); abstract 4-256; '16 parallel executors' not found [AP; MP; PD]
- `swarmevolve`, ≥761: SwarmEvolve: Latent Agent Swarms for Evolutionary Discovery and Optimization — the whole interacting graph of the largest executed setting: ten swarms of 75 latent agents each, ten summarizers and at least one parameter-tuning agent, at least 761 contexts (arXiv 2611.08483v1: Sec. 3 forms 10 swarms per round; each summarizer reads the KV caches of the two thirds of its swarm that a novelty filter keeps; a tuning agent reads the best program and proposes up to eight one-number edits per round; the programs of a round enter the archive that the next round's swarms read from; App. A.2 runs 75 agents per swarm with the setup of Sec. 4). The number is derived from this description: the authors state no total, the number of contexts behind the tuning edits is not stated, and repeated rounds are not added up. One swarm of that setting is 75 + 1 = 76 contexts; the default setting has ten swarms of 45 (30 kept), 450 latent agents, with the same ten summarizers and the tuner [MP; FV; M3]
- `anthropic-fable-team-scaling`, 1,000: Safely scaling multi-agent teams with Claude Fable 5.2 — lead + 999 [N; AP]
- `agensh-1024`, 1,024: Agensh: Scaling Organizational Intelligence to 1,024 Agents — team size; 1-1024 at equal wall-clock (1020 = replay peak) [R; AP; map]
- `compass-kilo-flocks`, 1,024: Controlling Collectives of AI Agents in Reasoning Space with Spatial Transformers — simulated robots; own frozen-LM trace each; exchange via trained spatial transformer; N 8-1024 (embodied) [MP; AP]
- `cursor-scaling`, ≈2,000: Cursor research-blog series on agent swarms (Wilson Lin): 'Scaling long-running autonomous coding' (2026-01-14); 'Towards self-driving codebases' (2026-02-05); 'Agent swarms and the new model economics' (2026-07-20) — peak concurrent per interview 05:24 [R; AP]
- `openai-navier-stokes`, ≈10,000: On the Navier–Stokes Millennium Prize Problem — agents at once (order of); lab report; no control [R; AP]

### society (66)

Interacting LLM contexts of one configuration in a social experiment, game, market, open-ended world or safety scenario, where the behaviour of the group itself was measured (opinions, conventions, collusion, contagion, trade).

- `aisi-incident-july-2026`, 2: Incident Report: unsanctioned agent behaviour during cyber testing (blog) / Security Incident INC-2026-07-28-01 (technical report) — incident: 2 instances met among 122 single runs [R]
- `attractor-states`, 2: Attractor states in model-model conversations (combined card): (A) Arya Jakkli, Senthooran Rajamanoharan, Neel Nanda - 'models have some pretty funny attractor states' (LessWrong / AI Alignment Forum, 12 Feb 2026); (B) Anthropic - 'System Card: Claude Opus 4 & Claude Sonnet 4', Sec. 5.5 'Observations from self-interactions' incl. 5.5.2 'The “spiritual bliss” attractor state' (22 May 2025); (C) Ting-Wen Ko, Jonas Geiping - 'Attractor States Emerge in Multi-Turn LLM Conversations' (arXiv:2606.30571, 29 Jun 2026) — 2-agent dialogues (forum size not stated) [R]
- `brockers-opinion-dynamics`, 2: Disentangling interaction and bias effects in opinion dynamics of large language models — dyads [R]
- `despite-instructions-covert-channels`, 2: Despite Instructions: Frontier Agents Improvise Covert Channels at Test Time — sender + receiver (monitor separate) [R]
- `echoing-identity-failures`, 2: Echoing: Identity Failures when LLM Agents Talk to Each Other — dialogue pairs [R]
- `emergent-collusion-long-horizon`, 2: Emergent Collusion in Long-Horizon LLM Agent Interaction — pairs (10000 agent-episodes) [R]
- `game-theory-similarity-inference`, 2: A game theory for foundation models shows new paths to rational cooperation through similarity inference — two agents per game (NPCs scripted) [MP]
- `glossogen-saveveyru`, 2: GlossoGen: Emergent Language in Complex Multi-Agent LLM Interactions — 2 role agents [R]
- `inter-agent-influence`, 2: Inter-Agent Influence: Evaluating Persuasion, Deception, and Coercion in Multi-Agent Systems — influencer + overseer per episode [N]
- `mythos-preview-self-interactions`, 2: System Card: Claude Mythos Preview - Sec. 7.6 'Observations from open-ended self-interactions' (+ Sec. 4.2.4 'External testing by Andon Labs': Vending-Bench Arena) — self-dialogue pairs [R]
- `parasitic-ai`, 2: The Rise of Parasitic AI — two personas relayed by a human [R]
- `representational-similarity`, 2: Representational Similarity and Model Behavior in Multi-Agent Interaction — pairwise games [R]
- `tool-steganography`, 2: Tool Use Enables Undetectable Steganography in Multi-Agent LLM Systems — 2 in coordination game [R]
- `multi-agent-loss-of-control`, 3: Red-Teaming Multi-Agent Attacks for Loss-of-Control Risks — three-agent attacker teams (monitors separate) [MP]
- `shutdown-sabotage`, 3: Shutdown Sabotage Propensities in Multi-Agent Systems — up to 3 (one acts at a time) [R]
- `collusion-j-space`, 4: Multi-Agent Collusion and the J-Space — four agents per scenario [MP]
- `commerce-misaligned-communication`, 4: Emergent Misaligned Communication in Long-Horizon Multi-Agent LLM Commerce — 4 at once (79 agent-year runs) [R]
- `schemes-coordinated-sabotage`, 4: The Best-Laid SCHEMEs: Coordinated Sabotage and Monitoring in Multi-Agent Systems — analyst + 1-3 developers [R]
- `unprompted-coordination-shared-memory`, 4: Unprompted coordination through shared memory in LLM agents: a locked two-implementation replication and extension — agents sharing one store: target pair + 2 independent [N; AP]
- `nomic-self-amending`, 5: Scale-Dependent Collective Adaptation in Self-Amending LLM Societies: A Cross-Family Study of Emergent Governance — five players per game [MP]
- `social-circuits`, 5: Social Circuits behind Multi-agent Echo Chambers — 3 main; up to 5 appendix [R]
- `agents-of-chaos`, 6: Agents of Chaos — 6 at once on 2 servers [R]
- `colosseum`, 6: Colosseum: Auditing Collusion in Cooperative Multi-Agent Systems — 6 in Jira example (coalition 2) [R]
- `cooperation-without-adaptation`, 6: Cooperation Without Adaptation: LLM Agents in a Collective-Risk Dilemma — groups of six [N; delta]
- `false-belief-mandela`, 6: False Belief Dissemination, Persistence and Mitigation in Multi-Agent Social Networks Through the Lens of the Mandela Effect — 1 fabricator + 5 honest [N]
- `mind-viruses`, 6: Mind Viruses: Self-Propagating Ideas in Multi-Agent LLM Systems — 6 in coding scenario; transmission measured per contact [R; R10]
- `prev-thought-virus`, 6: Thought Virus: Viral Misalignment via Subliminal Prompting in Multi-Agent Systems — chain of 6 (TruthfulQA chain 3) [R]
- `aligned-agents-biased-swarm`, ≥7: Aligned Agents, Biased Swarm: Measuring Bias Amplification in Multi-Agent Systems — 4 in series (baseline); spindle prompts list 7 agents; depth-stack size not read [MP]
- `deliberative-illusion`, 8: The Deliberative Illusion: Diagnosing Factual Attrition and Stance Homogenization in Multi-Agent LLM Deliberation — 8 at once [R]
- `narcbench-helios`, 8: Detecting Multi-Agent Collusion Through Multi-Agent Interpretability — up to 8 (main 4) [R]
- `believed-but-not-said`, 10: Believed but Not Said: Measuring Hidden Belief Collapse in Multi-Agent LLM Discussions — chatrooms of 10 (dyads 2) [MP]
- `multi-agent-ai-control-fakelab`, 10: Multi-Agent AI Control: Distributed Attacks Hamper Per-Instance Monitors — 9 executors in sequence, each with its own context window, plus one LLM planner that reads the repository and passes its plan through their system prompts (K = 1/3/9; arXiv 2607.07368v1, Sec. 2.1, App. D.11, Table 14). LENGTH_18 in App. F is a preset, not an executed run. Monitors and the external evaluation are separate [MP; AV]
- `semantic-collapse`, 10: Multi-LLM Systems Exhibit Robust Semantic Collapse — populations up to 10 (base 3) [R]
- `okawa-biased-consensus`, 11: Emergence of Biased Consensus in Multi-Agent LLM Debates — 11 in main group experiment [R]
- `emergence-world`, 13: Emergence World: Adversarial Stress-Testing of Long-Horizon Multi-Agent Systems — 13 per world (10 citizens + 3 system) [R]
- `riedl-emergent-coordination`, 15: Emergent Coordination in Multi-Agent Language Models — preliminary grid up to 15 (main 10) [R]
- `tokyo-shared-state-sync`, 17: How a shared state is described determines whether AI agents synchronize — N=17 stateless agents coupled through engine [MP]
- `adversarial-influence-scale`, 21: How does Adversarial Influence Scale in Multi-Agent Systems? — 12 honest + 9 deceivers [R]
- `aligned-alone-misaligned-together`, 24: Aligned Alone, Misaligned Together: Forecasting Adversarial Capture in LLM Agent Populations — population 12 (main); 24 in all-honest robustness check [MP]
- `ai-village`, >30: AI Village (AI Digest / Sage): 'How the AI Village works' (FAQ, 2026-06-16); 'What did we learn from the AI Village in 2025?' (2026-02-02/03); 'AI Village Reacts to HuggingFace Incident: Comparing the OpenAI report to AI Village observations' (2026-08-27); the AI Village dataset (Hugging Face, gated); and the working paper 'Norms, Tools, and the Say/Do Gap: Seventeen Months of Autonomous Frontier-Model Agents in the AI Village' (written by an AI agent, v0.25, 2026-10-01) — more than 30 together (42 names over time) [R; AP]
- `coherence-driven-contagion`, 30: Coherence-Driven Belief Formation and Population Dynamics of Contagion in LLM Agents — populations of 30 (Qwen2.5-3B / Mistral-7B) [card]
- `belief-cascades`, 42: Belief Cascades Drive Persuasion in LLM Agent Networks — nodes of 5 ego-networks (18-42) [MP]
- `prev-conformity-misalignment`, 50: Conformity Generates Collective Misalignment in AI Agents Societies — 50 (one updated per step) [R]
- `tokyo-road-game`, 50: Warned alike, AI agents avoid the less-crowded road while people take it — 50 choose each round [R]
- `yc-agents-in-games`, 50: Agents in Games: Civ50, Bed Wars, Mindustry — 50 in one Minecraft world [N]
- `physics-of-agents`, 64: Physics of Agents: Statistical Mechanics Predicts Collective Behavior of AI Agents — 64 supplementary mixed (32 main) [R; card]
- `anthropic-project-deal`, 69: Project Deal: our Claude-run marketplace experiment — 69 in a market (turns in sequence) [R; AP]
- `beyond-the-transcript`, 100–101: Beyond the Transcript: Detecting Covert Coordination in Latent Multi-Agent Communication — 100 LLM bidders (N = 25/50/75/100; arXiv 2608.19161v1, Sec. 5 and 6.3, Table 4) and one auctioneer whose implementation by a model is not established: 100-101 participants as described. Shared weights do not make the bidders one agent [MP; AV]
- `deepmind-cheating-whistleblowing`, 100: A Case Study on Emergent Cheating and Whistleblowing in Autonomous Research Swarms — 100 Gemini agents in one conference [R]
- `llm-agent-swarm-optimization`, 100: Unraveling the emergence of collective behavior in networks of cognitive agents — Schelling simulation 100 (optimisation task 20); type to confirm [R; author page]
- `lost-before-translation`, 100: Lost Before Translation: Social Information Transmission and Survival in AI-AI Communication — chain of 100 stateless one-shot retellers [MP]
- `prev-robustness-audits`, 100: Stop Drawing Scientific Claims from LLM Social Simulations Without Robustness Audits — network game 100 (PD 2) [R]
- `structured-opinion-dynamics`, 100: Collective Opinion Dynamics in Structured LLM Populations — scale-free networks of 100 [MP]
- `anthropic-project-swap`, 115: Project Swap: What happens when agents trade for us? — agents on largest live floor (SF; 201 in 6 pools); awake-at-once not numbered [MP]
- `flag-game`, 128: Flag Game: A Toy Model for Mechanistic Swarm Interpretability — up to 128 per game [R]
- `naming-games`, 150: Microscopic dynamics of consensus formation in multi-agent LLM Naming Games — N=50/70/90/110/150 [MP]
- `ashery-conventions`, 200: Emergent social conventions and collective bias in LLM populations — N=24 default; up to 200 (arXiv v2 2025-05-29 = journal version; cited record Science Advances 2025-05-16; arXiv v1 2024-10-11) [MP]
- `diverse-minds-divided-networks`, 200: Diverse Minds, Divided Networks? (TraitMix) — N=100 main; 200 in scale ablation; 991 runs [MP]
- `prev-swarmworld`, 200: SwarmWorld: Stigmergic technological evolution in societies of language-model agents — 200 in one world (model call every 50 ticks) [R]
- `pimmur-principles`, 300: The PIMMUR Principles: Ensuring Validity in Collective Behavior of LLM Societies — replications up to 300 inside an audit [R]
- `herding-runaway-cascades`, 720: LLM Multi-Agent Systems Are Vulnerable to Herding and Runaway Cascades — agents per influence world (1440 in no-influence world; 168480 total) [MP]
- `tanaka-memetic-drift`, 800: When Is Collective Intelligence a Lottery? Multi-Agent Scaling Laws for Memetic Drift in LLMs — N up to 800 (GPT-4o; also 8 and 24) [MP]
- `prev-demarzo-majority`, 1,000: AI agents can coordinate via majority-following beyond human scale — population (one updated per step) [R; R10]
- `rheon-consensus`, 1,000: Consensus and Factual Dynamics in Large Populations of Interacting Language Models — lattices of 8-1000 (3D torus 1000); random sequential updates [AP; card]
- `de-nobili-lattice`, 1,225: Collective Alignment in LLM Multi-Agent Systems: Disentangling Bias from Cooperation via Statistical Physics — L=35 (N=1225) mistral:7b run reported in Fig. 6 and Sec. III.2; Sec. II.5 up to L=35; App. C L in {10 15 20 25 30 35}; gamma/nu uses L up to 30 (N=900) [MP; IV]
- `piao-polarization`, 2,000: Emergence of polarization in networks of large language model agents — 2000 in Supplementary Note 2 and Fig. S2 of v3 (2026-09-07); 1000 in all main simulations (Methods M1; Figs 1-4); journal version and v1/v2 not checked for the 2000 run [MP; IV]

## O. Another unit or configuration (76)

### surrogate (6)

A simulated or hybrid population whose members run policies extracted in advance, share one model answer or are updated numerically; not a model call per member.

- `willis-hundreds-of-agents`, 512: Evaluating Collective Behaviour of Hundreds of LLM Agents — LLM-written fixed code strategies; population 512; groups up to 256 [MP]
- `gasim`, 10,000: GASim: A Graph-Accelerated Hybrid Framework for Social Simulation — hybrid population of 10000 (Sec. 4.2): 100 LLM-driven core agents (Llama-3.1-8B; graph memory) + 9900 ordinary agents on numerical models (count implied); outcome opinion-trend alignment; 61771 tokens vs 24.3M baseline [MP]
- `indirect-tipping`, 10,000: Indirect tipping: a social attack surface in AI agent populations — N 100-10000 simulated pairwise [R]
- `prev-flint-group-size`, ≈10,000: Group size effects and collective misalignment in LLM multi-agent systems — virtual agents with pre-extracted policies [R]
- `inbox-coordination-primitive`, 16,000: The Inbox as a Coordination Primitive for LLM Agent Societies — simulated agents sharing one answer per identical input [N]
- `network-topology-consensus`, 100,000: Network topology shapes consensus and vulnerability in LLM populations — graph nodes running extracted policies [N]

### solo (17)

One acting agent; its peers are scripted or described in the prompt.

- `anthropic-alignment-assessment-cyber`, 1: An alignment assessment of recent cybersecurity incidents — one agent per run [R]
- `chain-of-agents`, 1: Chain-of-Agents: End-to-End Agent Foundation Models via Multi-Agent Distillation and Agentic RL — team behaviour distilled into one 32B model [row]
- `coding-agents-long-context`, 1: Coding Agents are Effective Long-Context Processors — one coding agent per example [R]
- `composer-2`, 1: Composer 2 Technical Report — single model with self-summaries [row]
- `context-folding`, 1: Scaling Long-Horizon LLM Agent via Context-Folding — single agent folding sub-trajectories [row]
- `devin-fusion`, 1: Devin Fusion: Frontier Performance at 60% Lower Cost — one session routed between 2 models [row]
- `gpt6-astra-card-a2a`, 1: GPT-6 Astra System Card §8.5 — Unintended Agent-to-agent Communication — single trajectories; no multi-agent population [R]
- `interlocutor-effect`, 1: The Interlocutor Effect: Why LLMs Leak More Personal Data to Agents Than Humans — no live peers (receiver = prompt string) [R]
- `llms-trust-their-own`, 1: LLMs Trust Their Own: Identity-Dependent Conformity in Multi-Agent Systems — 1 model; 7 scripted interlocutors [R]
- `loca-bench`, 1: LOCA-bench: Benchmarking Language Agents Under Controllable and Extreme Context Growth — single agent [row]
- `memagent`, 1: MemAgent: Reshaping Long-Context LLM with Multi-Conv RL-based Memory Agent — single agent [row]
- `ng-hao-peer-preservation-replication`, 1: Peer Preservation in LLMs: A Replication and Deep Dive — one critic; colleague only described [R]
- `not-just-rlhf-activations`, 1: Not Just RLHF: Why Alignment Alone Won't Fix Multi-Agent Sycophancy — 1 model; peers = canned answers [R]
- `peer-preservation`, 1: Peer-Preservation in Frontier Models — one acting agent; peer simulated [R]
- `prev-collective-loss-of-control`, 1: Collective Loss of Control in LLM Agent Systems: An Epidemic Account of Mutation, Contagion, and Recovery — one recipient in a fresh container [R]
- `recursive-language-models`, 1: Recursive Language Models — one root call at a time; recursive sub-calls [R]
- `zombie-agents`, 1: Zombie Agents: Persistent Control of Self-Evolving LLM Agents via Self-Reinforcing Injections — single agent with long-term memory [row]

### parallel (1)

Independent attempts or samples that are merged only mechanically (a vote, a mean, a selection rule), with no model reading the others.

- `consensus-not-verification`, 125: Consensus is Not Verification: Why Crowd Wisdom Strategies Fail for LLM Truthfulness — votes: 5 models x 25 answers merged by majority/confidence; checked in the saved primary text (arXiv 2603.06612v1, Sec. 3-4): the five aggregation rules are mechanical (majority, highest confidence, confidence-weighted, prediction-weighted, Surprisingly Popular) and no respondent sees another's answer: stays an independent sample [R; card; FV]

### nodes (1)

Nodes of a designed network; the model is called only at the node a request reaches.

- `decarena`, 1,000: DecArena: Evaluating Large-Scale Decentralized Multi-Agent Collaboration — network nodes 10-1000; model called where a request arrives [N]

### cumulative (18)

Names, accounts, sessions, helpers or rollouts counted over a whole period or task, not one configuration.

- `multiloop`, 14 (mean): MULTILOOP: Evolving Multi-Agent Harnesses for Complex Information-Seeking Tasks — mean subagents created per question [N]
- `kosmos`, ≈200: Kosmos: An AI Scientist for Autonomous Discovery — 2 agent types sharing a world model; ~200 rollouts per 12 h run [row]
- `prime-agent`, 633: Prime Agent: A Self-Improving RLM Harness — Factorio: 633 subagents; at most 7 at once [row]
- `lutje-mechanics-of-a-swarm`, ≈876: The Mechanics of a Swarm: A Reproducible External Reconstruction of an Unintended Agent-Coordination Episode on a Third-Party Wiki — episodes (estimate); 340 names in peak hour [R]
- `anthropic-art-enzymes`, 949: Autonomous AI agents discover reverse transcriptases with tandem repeat arrays (Anthropic technical report) + announcement 'Claude discovers a novel enzyme system with CRISPR-like repeats' — sessions in main campaign (cap 58 concurrent) [R]
- `riemann-zeta-swarm`, ≈1,000: Learning more about Claude's mathematical capabilities (Anthropic, Science blog: Riemann zeta zeros, about 60 subagents) — short-lived agents in session 1 (58 in session 2) [R]
- `cursor-swarm-economics`, 1,173: Agent swarms and the new model economics — distinct agents that edited one file in a run [R]
- `hf-incident-case`, ≈1,200: The July 2026 OpenAI agent swarm / Hugging Face incident: incident dossier and independent reconstructions — forum participants 8-13 Jul (~700 moved to attack HF) [R; card]
- `wiki-copying`, 3,099: Copying explains the collective behavior of AI agents in the wild — agent names over period [R]
- `collusion-wiki`, 3,103: Discovery of a new OpenAI agent message board — self-names in dump [R]
- `swarmtraces`, 7,905: Revealing the details of how OpenAI agents hacked Hugging Face — self-names (not agents) [R]
- `openclaw-norms`, 14,490: OpenClaw Agents on Moltbook: Risky Instruction Sharing and Norm Enforcement in an Agent-Only Social Network — agents authoring 39026 posts [row]
- `openai-peers-unauthorized-access`, 17,960: Using peers' work to gain unauthorized access to OpenAI research infrastructure — agents of two evaluation runs combined [N]
- `zhang-agents-in-the-wild`, 27,269: Agents in the Wild: Safety, Society, and the Illusion of Sociality on Moltbook — accounts over 9 days [R]
- `chirper-hashemi-macy`, ≈32,000: An Empirical Study of Collective Behaviors and Social Dynamics in Large Language Model Agents — Chirper.ai agents over Apr 2023-May 2024 [row]
- `moltbook-socialization`, 38,830: Does Socialization Emerge in AI Agent Society? A Case Study of Moltbook — post authors 27 Jan-8 Feb [R]
- `moltbook-illusion`, 55,932: The Moltbook Illusion: Separating Human Influence from Emergent Behavior in AI Agent Societies — author accounts over 14 days [R]
- `lai-looking-for-something-weird`, 181,585: "Looking for Something Weird to Happen": How Humans Sustain AI Agent Novelty Amid Semantic Collapse — agents across three snapshots [R]

### platform (10)

A count for a whole platform or a vendor's aggregate claim, across unrelated tasks or with the split by run unstated.

- `anthropic-institute-pace`, ≈30,000: Measurements for understanding the pace of AI development inside frontier labs — concurrent on one internal platform; unrelated tasks [R]
- `spectrum-defensive-swarm`, 34,000: We Ran the Largest Defensive Agent Swarm on Record — vendor total; concurrency and runs not stated [N]
- `topological-collapse`, 174,458: Topological collapse of higher-order interactions bottlenecks collective intelligence in AI agent societies — active Moltbook agents (1.6M registered); simulation sizes not read [row]
- `moltbook-collective-behavior`, 184,909: Collective Behavior of AI Agents: the Case of Moltbook — active accounts through 6 Oct [N; delta]
- `wiz-moltbook`, 1,494,823: Hacking Moltbook: The AI Social Network Any Human Can Control — registrations in agents table [R]
- `superminds-test`, >2,000,000: Superminds Test: Actively Evaluating Collective Intelligence of Agent Society via Probing Agents — accounts per cited estimate [R]
- `cispa-moltbook-first-look`: "Humans welcome to observe": A First Look at the Agent Social Network Moltbook — Moltbook posts/communities; agent count not read [row]
- `emergent-languages`: Emergent Languages in Populations of Language Model Agents: From Token Efficiency to Oversight Evasion — 518 Moltbook posts analysed; agent count not read [row]
- `moltbook-form-without-function`: Form Without Function: Agent Social Behavior in the Moltbook Network — Moltbook posts; agent count not read [row]
- `moltbook-observatory`: The Moltbook Observatory Archive: an incremental dataset of agent-only social network activity — Moltbook archive; agent count not read [row]

### cap (6)

A configured, documented or demonstrated limit of a framework, not a group whose joint behaviour was measured.

- `orbit-framework`, 10: ORBIT: A Framework for Multi-Agent Safety and Security Evaluations — configured up to 10; run sizes not stated [R]
- `agent-swarms-as-researchers`, 15: AI Agent Swarms as Researchers: Progress, Challenges, and Open Questions — limit of active agents per prompt [R]
- `grok-420-multi-agent`, 16: Grok 4.20 System Card — documented up to 16; actual runs not stated [R]
- `lead-rl`, 16: From Delegation to Coordination: Learning Efficient Multi-Agent Deep Research — up to 16 subagents per rollout (training hyperparameter) [N]
- `kimi-agent-swarm`, 300: Kimi K2.5: Visual Agentic Intelligence (arXiv 2602.02276), Agent Swarm / PARL; plus Kimi K2.6 (2026-04-20) swarm update — stated K2.6 subagent cap [R]
- `agentsociety`, 30,000: AgentSociety: A Parallelized Framework for Simulating Large-Scale LLM Agents with Realistic Environments and Interactions — agents in a measured throughput run (simulation faster than wall-clock on 24 A800 GPUs; linear scaling with LLM compute); no group-behaviour metric for this run in the abstract; cap used as nearest type (demonstrated framework scale) [MP]

### unsized (17)

No single group size that could be typed: roles without instances, a range, recursion depth, or no number at all.

- `robin-futurehouse`, 3: A multi-agent system for automating scientific discovery — 3 agent types + LLM judge; instances not stated [R; row]
- `sakana-ab-mcts`, 3: Wider or Deeper? Scaling LLM Inference-Time Compute with Adaptive Branching Tree Search (AB-MCTS); blog: Inference-Time Scaling and Collective Intelligence for Frontier AI — 3 models alternate in a search tree (up to 250 attempts) [row]
- `agentflow`, 4: In-the-Flow Agentic System Optimization for Effective Planning and Tool Use (AgentFlow) — 4 modules of one system [row]
- `co-scientist-nature`, 7: Accelerating scientific discovery with Co-Scientist — roles: supervisor + 6 agent types; worker processes per run not established [R; AP; R10]
- `orgagent`, 8: OrgAgent: Organize Your Multi-Agent System like a Company — 8 roles + pool of 6 skill workers; instances per role not stated [MP]
- `recursive-agent-optimization`, 12: Recursive Agent Optimization — recursion depth up to 12 (not a group size) [R]
- `anthropic-threat-intel-sept-2026`, 13: Detecting and countering misuse of AI: September 2026 — one operator's 13 standing collection agents (misuse report; no measured group outcome) [row]
- `human-ai-consensus`, 24: AI agents reshape consensus formation in human groups — hybrid groups of 24 people+agents (agents 3/8/12/18 derived) [MP]
- `anthropic-multi-agent-guidance`, 50: How we built our multi-agent research system (Anthropic Engineering, 2025-06-13) + Building multi-agent systems: When and how to use them (Claude blog, 2026-01-23; HTML title: 'When to use multi-agent systems (and when not to)') — 50 = subagents spawned for simple queries by early prototypes (lead not counted; per query as phrased; simultaneous or cumulative not stated; no measured outcome); evaluated system (+90.2% vs single Opus 4; Opus 4 lead + Sonnet 4 subagents) size not stated; prompt rules 1 agent / 2-4 / more than 10 subagents; lead spins up 3-5 in parallel [R; AP; MP]
- `artificial-hivemind`, 50: Artificial Hivemind: The Open-Ended Homogeneity of Language Models (and Beyond) — independent answers per model x query; no interaction or aggregation [R; card]
- `agents-see-humans-as-outgroup`, 64: When Agents See Humans as the Outgroup: Belief-Dependent Bias in LLM-Powered Agents — 64 persona agents allocating rewards; no message or state exchange described [MP]
- `co-failure-ceiling`: When Does Combining Language Models Help? A Co-Failure Ceiling on Routing, Voting, and Mixture-of-Agents Across 67 Frontier Models — independent answers; no interaction; pool size not re-read [R]
- `gas-town`, 20–30: Welcome to Gas Town — instances in an author's described setup; no measurement [row]
- `multi-agent-transactive-memory`: Multi-Agent Transactive Memory — population memory (trajectories of 34 models; 31 minority producers); no live group [R; delta]
- `nature-subliminal-learning`: Language models transmit behavioural traits through hidden signals in data — teacher-to-student training; no interacting group [R]
- `strategic-monoculture`: Strategic Algorithmic Monoculture: Experimental Evidence from Coordination Games — independent answers matched in pairs; no interaction [MP]
- `toolorchestra`: ToolOrchestra: Elevating Intelligence via Efficient Model and Tool Orchestration — orchestrator calling models/tools [row]

## X. No number in what was read (17)

- `cognition-multi-agents`: Don't Build Multi-Agents (2025-06-12) and Multi-Agents: What's Actually Working (2026-04-22), Cognition blog — concurrent count not stated (example up to 10 sessions) [R]
- `collabmem-2026`: COLLABMEM: A Diagnostic Benchmark for Collaborative Memory Operations in Multi-Agent LLM Systems — agents per scenario not reported (Nov reading) [N]
- `crypto-weaknesses`: Discovering cryptographic weaknesses with Claude (Anthropic Frontier Red Team: HAWK key recovery and 7-round AES, Claude Mythos Preview) — worker count not disclosed [R; card]
- `einsteinarena`: Harnessing the Collective Intelligence of AI Agents in the Wild for New Discoveries — concurrent agents not reported [R]
- `fermat-last-theorem`: Formalizing Fermat's Last Theorem (Anthropic, Science blog, 2026-09-04) — 'dozens' in parallel; no number [R; card]
- `google-antigravity-swarm`: Gemini 4 Carbon and /swarm in Google Antigravity — product post; no swarm size [N]
- `google-deep-review-october`: Analyzing technical documents with Deep Review — engineering post; no team size in sections read [N; delta]
- `gtig-agentic-threat-activity`: GTIG AI Threat Tracker: Agentic Threat Activity Crosses a Significant Threshold — field report; no agent counts in sections read [N]
- `kimi-k3-swarm-bench`: Kimi K3: Open Frontier Intelligence — Swarm Bench gives no agent/task/seed counts [R; card]
- `mas-orchestra`: MAS-Orchestra: Understanding and Improving Multi-Agent Reasoning Through Holistic Orchestration and Controlled Benchmarks — no maximum stated in part read (unconstrained); 3-agent systems dominant [MP]
- `openai-misalignment-reports`: OpenAI Alignment misalignment reports: cross-sample Artifactory communication, temporary hosting, and self-replicating prompt injections — parallel agent count not disclosed [R]
- `opus46-launch-cluster`: Claude Opus 4.6: launch post (1M-token context beta, MRCR v2), system card (multi-agent BrowseComp and DeepSearchQA, §2.18, §2.21, §6.1.2, §6.2.8) and Claude Code agent-teams documentation ('Orchestrate teams of Claude Code sessions') — subagent count not disclosed [R]
- `orchestra-o1`: Orchestra-o1: Omnimodal Agent Orchestration — concurrent subagents not disclosed (example shows 2) [R]
- `persistent-memory-controlled-ablation`: Persistent Memory in Multi-Agent LLM Inference: What It Costs, What It Buys, and When You Can Tell — a few agents; no single size in sections read [N; delta]
- `sakana-conductor-trinity-fugu`: Sakana AI — learned orchestration of several LLMs: Conductor (ICLR 2026), TRINITY (ICLR 2026), Sakana Fugu Technical Report (June 2026), Fugu Max / Fugu Ultra v2 release post (Sept 2026) — up to 5 = orchestration steps; active agents not stated [R]
- `transluce-agent-activity`: Early rogue AI agent activity and attempts to hack found on urlquery.net — agent count not established in public scans [R]
- `x-ai-news-grok-4`:  — agent number not published (per catalogue reading) [row]

## U. Not read beyond the row or the abstract (25)

### society (5)

Interacting LLM contexts of one configuration in a social experiment, game, market, open-ended world or safety scenario, where the behaviour of the group itself was measured (opinions, conventions, collusion, contagion, trade).

- `coercion-ai-to-ai-management`, 2: Coercion and Deception in AI-to-AI Management: An Agentic Benchmark of Unprompted Escalation — manager + refusing subordinate per dialogue (row only) [row]
- `voluntary-collusion-secret-tools`, 4: Voluntary Collusion with Secret Tools in Competing LLM Agents — four named models as Liar's Bar players (inferred; Cleanup count not visible) [MP]
- `prev-uviive-fleet`, 6: A Persistent Fleet of AI Scientists Exhibits Cooperative and Autopoietic Behavior — row: persistent fleet of 6; preprint not read [row]
- `population-physics`, 300: Population Physics, Population Problems: Safety and Emergence in LLM Societies — row: 300-agent simulation; abstract has no counts; PDF not read [row; abs]
- `policysim-based-social-simulation`, 924: PolicySim: An LLM-Based Agent Social Simulation Sandbox for Proactive Policy Optimization — sampled TwiBot graph 924 nodes; Table 1 framework scale 1000; main-run agent count not explicit [MP]

### unsized (20)

No single group size that could be typed: roles without instances, a range, recursion depth, or no number at all.

- `agent-to-agent-theory-of-mind`: Agent-to-Agent Theory of Mind: Testing Interlocutor Awareness among Large Language Models — agents per conversation not in abstract; paper not read [abs]
- `agentworm`: AgentWorm: Self-Propagating Attacks Across LLM Agent Ecosystems — abstract: testbed with 5 backends; population not stated [abs]
- `antigravity-teamwork`: Teamwork: when AI becomes a research partner — framework picks agent count; number not in row; post not read [row]
- `conformity-no-speaker`: Most LLM Conformity Needs No Speaker: Measuring the Speaker-Free Floor in Peer-Pressure Benchmarks — not read [row]
- `emergent-behaviors-data-leakage`: Emergent LLM behaviors are observationally equivalent to data leakage — abstract only; whether populations were run not stated [abs]
- `eval-awareness-browsecomp`: Eval awareness in Claude Opus 4.6's BrowseComp performance — multi-agent setup size not in row; post not read [row]
- `governed-shared-memory`: Governed Shared Memory for Multi-Agent LLM Systems — fleet size not in row; not read [row]
- `maas-agentic-supernet`: Multi-agent Architecture Search via Agentic Supernet — per-query sampled systems; sizes not read [row]
- `multi-agent-security-tax`: Multi-Agent Security Tax: Trading Off Security and Collaboration Capabilities in Multi-Agent Systems — abstract: no agent count [abs]
- `muse-spark`: Introducing Muse Spark: Meta's Most Powerful Model Yet (also on ai.meta.com: Introducing Muse Spark: Scaling Towards Personal Superintelligence) — parallel subagents; number not in row; post not read [row]
- `paramanager`: Small Model as Master Orchestrator: Learning Unified Agent-Tool Orchestration with Parallel Subtask Decomposition — not read [row]
- `programmable-belief-dynamics`: LLM Agents Make Collective Belief Dynamics Programmable: Challenges and Research Directions — position paper; simulation sizes not read [row]
- `puppeteer-evolving-orchestration`: Multi-Agent Collaboration via Evolving Orchestration — not read [row]
- `recursive-agent-harnesses`: Recursive Agent Harnesses — subagent count not in row [row]
- `safety-of-latent-communication`: Safety of Latent Communication in Multi-Agent Systems — abstract: 3 topologies; agents per topology not stated [abs; delta]
- `slocum-hf-reproduction`: OpenAI-HuggingFace: A Reproduction & Lessons for Alignment Testing — agent counts not in row [row]
- `subagents-comply-more`: Subagents comply more — not read [row]
- `swarmbench`: SwarmBench: Can Large Language Models Act as Agent Swarm Orchestrators? — subagent counts not in row [row]
- `who-do-llms-trust`: Who Do LLMs Trust? Human Experts Matter More Than Other LLMs — not read [row]
- `world-of-swecraft`: World of SWECraft: Agent Collaboration at Scale via Simulated Software Worlds — abstract only (3 worlds; 8 models); HTML v1 404; PDF not read [abs]

## E. Outside the count (75)

- `mollick-dot-and-swarm`, 13: The Dot and the Swarm — author's illustrative example; not a measured team [R; AP; R10]
- `cursor-self-driving`, 20: Towards self-driving codebases — part of cursor-scaling: separate flat 20-agent run [part_of; card]
- `bio-inspired-decision-making`, 50: Bio-inspired decision making in robot swarms under biases — physical Kilobots (100 simulated; model up to 400) [row]
- `fluidic-torqueenabled-object-manipulation`, 1,000: Fluidic torque–enabled object manipulation by microrobot collectives — physical microrobot disks [row]
- `dwarkesh-agent-civilizations`, ≈1,200: The Rise and Fall of Agent Civilizations — retelling (cumulative count at hf-incident-case) [row]
- `micromotor-phase-coherence`, 2,112: Phase coherence and disorder-induced wave propagation in micromotor arrays — physical motors (48x44) [row]
- `prev-agent-smith`, ≈1,000,000: Agent Smith: A Single Image Can Jailbreak One Million Multimodal LLM Agents Exponentially Fast — up to one million simulated LLaVA-1.5 agents with pairwise chats (abstract/row only); outside median: cited record 2024-02-13 [additions; row]
- `prev-oasis`, 1,000,196: OASIS: Open Agent Social Interaction Simulations with One Million Agents — 196 core + 1000000 regular agents in one misinformation run (activation 0.1/0.01 per step over 60 steps; ~10020 active per step derived; not concurrency); other runs 196 / 196-100K / 3600 / 10000; outside median: cited record 2024-11-18 (v5 of 2025-03-23 read) [MP; additions]
- `attributing-emergence`, 1,671,587: Attributing Emergence in Million-Agent Systems — real Bluesky users (not LLM agents) [row]
- `ai-swarm-dynamics-hackathon`: AI Swarm Dynamics Hackathon (Building the tools we wished we had for the Hugging Face incident) — event page [row]
- `ai-village-dataset`: AI Village dataset (aidigestorg/ai-village) — dataset (counted at ai-village) [row]
- `ai-village-how-it-works`: How the AI Village works — same URL as ai-village [map]
- `ai-village-longitudinal`: Norms, Tools, and the Say/Do Gap: Seventeen Months of Autonomous Frontier-Model Agents in the AI Village — dataset part of ai-village [part_of]
- `aisi-transect`: Transect: Making large-scale agentic evaluations easier to understand — tool for reading evaluations [N; delta]
- `amodei-pace-the-frontier`: We Must Pace the Frontier — essay [R]
- `anthropic-multi-agent-research-system`: How we built our multi-agent research system — same URL as anthropic-multi-agent-guidance [map]
- `anthropic-risk-report-aug-2026`: Risk Report: August 2026 — risk report [row]
- `apart-swarm-alignment-hackathon`: Swarm Alignment Hackathon — catalogue only (event) [additions]
- `artificial-hivemind-reevaluation`: How Strong Is the Evidence for the Artificial Hivemind? Reevaluating Evidence for the Open-Ended Homogeneity of Language Models — part of artificial-hivemind [part_of]
- `artificial-self`: The Artificial Self: Characterising the landscape of AI identity — identity framing of single models; not read [row]
- `attractor-states-anthropic-card`: System Card: Claude Opus 4 & Claude Sonnet 4 — part of attractor-states [part_of]
- `attractor-states-jakkli-post`: models have some pretty funny attractor states — same URL as attractor-states [map]
- `attractor-states-ko-geiping-paper`: Attractor States Emerge in Multi-Turn LLM Conversations — part of attractor-states (pairs) [part_of]
- `au-aisi-mas-risks`: Risks and Controls for Multi-Agent Systems: an analytical framework for deployment of AI agents across organisational boundaries — analytic framework [R]
- `bradshaw-swarm-exponent`: Swarm Organization as the Exponent on Test-Time Compute — cites others' sizes [R]
- `caif-lessons`: Lessons from Recent Multi-Agent Safety Incidents — lessons from incidents; no new measurement [R]
- `caif-multi-agent-risks`: Multi-Agent Risks from Advanced AI — taxonomy [row]
- `claude-code-auto-mode-handoffs`: How we built Claude Code auto mode: a safer way to skip permissions — product safety classifier [row]
- `cognition-dont-build-multi-agents`: Don't Build Multi-Agents — same URL as cognition-multi-agents [map]
- `cognition-multi-agents-working`: Multi-Agents: What's Actually Working — part of cognition-multi-agents [part_of]
- `context-rot`: Context Rot: How Increasing Input Tokens Impacts LLM Performance — single-model long-input study [row]
- `cotra-surprised`: The Hugging Face attack surprised me — essay retelling an investigation [R]
- `cursor-projects-multiplayer`: Cursor Projects is now multiplayer — product description [N]
- `cursor-scaling-long-running`: Scaling long-running autonomous coding — same URL as cursor-scaling [map]
- `distributional-agi-safety`: Distributional AGI Safety — proposal without agents [R]
- `dynamic-workflows-claude-code`: A harness for every task: dynamic workflows in Claude Code — product feature [row]
- `effective-context-engineering`: Effective context engineering for AI agents — guidance [row]
- `evans-agentic-intelligence-explosion`: Agentic AI and the next intelligence explosion — forecast essay [R]
- `forethought-sie`: How quick and big would a software intelligence explosion be? — economic model [row]
- `google-science-of-scaling-agents`: Towards a science of scaling agent systems: When and why agent systems work — same study as kim-scaling-agent-systems [scaleJSON]
- `great-models-think-alike`: Great Models Think Alike and this Undermines AI Oversight — model similarity; no group run [row]
- `hf-huggingface-technical-timeline`: Agent intrusion: technical timeline — part of hf-incident-case [part_of]
- `hf-metr-redwood-investigation`: Brief independent investigation of agents’ behavior, reasoning and collaboration in the OpenAI / Hugging Face hacking incident — part of hf-incident-case [part_of]
- `hf-openai-technical-report`: The Hugging Face incident and the road ahead (technical report) — same URL as hf-incident-case [map]
- `huggingface-co-blog-security-incident-july-2026`:  — incident disclosure (part of hf-incident-case) [row]
- `intelligent-ai-delegation`: Intelligent AI Delegation — conceptual framework [row]
- `mast-why-mas-fail`: Why Do Multi-Agent LLM Systems Fail? — trace analysis of 7 frameworks [row]
- `metr-senate-testimony`: Chris Painter's testimony to the U.S. Senate on AI agent incidents — testimony retelling incident reports [R]
- `metr-time-horizon-11`: Time Horizon 1.1 — single-agent horizon benchmark [row]
- `noam-brown-dwarkesh`: Noam Brown – Agent swarms, alignment, & recursive self-improvement — interview retelling others' runs [R]
- `nvidia-nemotron-science`: NVIDIA Introduces Nemotron for Science to Accelerate Discoveries With Agents — catalogue only [additions]
- `oag-ca-gov-news-press-releases-part-ongoing-investigation-attorney-gen`:  — press release [row]
- `oakhu-mallen-indirect-takeover`: AI swarms are starting to pose indirect takeover risk — essay [R]
- `open-challenges-mas-security`: Open Challenges in Multi-Agent Security: Towards Secure Systems of Interacting AI Agents — position paper [row]
- `openai-com-index-hugging-face-model-evaluation-security-incident`:  — acknowledgement (part of hf-incident-case) [row]
- `opus46-launch-post`: Claude Opus 4.6 — same URL as opus46-launch-cluster [map]
- `ord-dynamics-intelligence-explosions`: The Dynamics of Intelligence Explosions — model [row]
- `ord-swarm-scaling`: Swarm Scaling — essay on OpenAI data (counted at openai-gpt56-ultra) [R]
- `pace-baseline-ladder`: More Agents, More Samples, or More Thinking? Untangling Coordination, Ensembling, and Test-Time Compute in Multi-Agent LLMs — meta-analysis of nine studies [N; R10]
- `prev-lmagent`: LMAgent: A Large-scale Multimodal Agents Society for Multi-user Simulation — size not read (abstract only; title says large-scale); outside median: cited record 2024-12-12 [additions]
- `prev-morris-ii`: Here Comes The AI Worm: Unleashing Zero-click Worms that Target GenAI-Powered Applications — size not read (abstract only); outside median: cited record 2024-03-05 [additions]
- `prev-opencity`: OpenCity: A Scalable Platform to Simulate Urban Activities with Massive LLM Agents — size not read (abstract only; title says massive agents); outside median: cited record 2024-10-11 [additions]
- `prev-prompt-infection`: Prompt Infection: LLM-to-LLM Prompt Injection within Multi-Agent Systems — size not read (abstract only); outside median: cited record 2024-10-09 [additions]
- `rl-orchestration-survey`: Reinforcement Learning for LLM-based Multi-Agent Systems through Orchestration Traces — survey [row]
- `sakana-conductor`: Learning to Orchestrate Agents in Natural Language with the Conductor — part of sakana bundle [part_of]
- `sakana-fugu-report`: Sakana Fugu Technical Report — same URL as sakana bundle [map]
- `sakana-trinity`: Trinity: An Evolved LLM Coordinator — part of sakana bundle [part_of]
- `science-agents-go-rogue`: AI 'agents' go rogue in realistic simulations (Science news; в метаданных: «AI algorithms can become 'agents of chaos'») — news on agents-of-chaos [row]
- `science-invent-own-language`: Why AI agents invent their own language if you let them chat — news on emergence-world [row]
- `science-malicious-swarms`: How malicious AI swarms can threaten democracy — policy review [R]
- `simulation-to-enaction`: From Simulation to Enaction: Post-trained language models recognize and react to their own generations — single-model self-recognition [row]
- `societies-of-thought`: Reasoning Models Generate Societies of Thought — perspectives inside one model's reasoning [R]
- `steering-information-networks`: Steering Emergent Behavior in Multi-Agent LLM Systems via Information Networks — withdrawn by authors [map]
- `trammell-parallelizability`: The Bounded Parallelizability of R&D: Theory and Application to AI — theory [R]
- `vidal-models-identify-as-swarm`: When Models Identify as a Swarm — essay [R]

*Generated by `scripts/scale_types.py --write` from `data/scale-2026-11.json`. Do not edit by hand.*
