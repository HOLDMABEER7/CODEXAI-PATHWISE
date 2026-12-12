# Pathwise · Competitive programming coach

**An adaptive practice coach for competitive programmers.** Pathwise uses practice logs and completed contests to find weak prerequisites, suggest a difficulty band and revise a learning path as new evidence arrives.

[Open the interactive demo](https://holdmabeer7.github.io/CODEXAI/)

## What you can practise

Pathwise covers **24 topics, 24 concept checks and 48 drill formats**. Every topic includes a short guide, a worked example, a complexity note, a common pitfall, a question with feedback and two original drills. Each drill generates three inputs for the learner to solve independently.

| Area | Topics |
| --- | --- |
| Foundations | Recursion, greedy algorithms, modular arithmetic, bit manipulation |
| Sequences | Arrays, strings, sorting, prefix sums |
| Search | Binary search, two pointers, sliding window, backtracking |
| Data structures | Hash maps, stacks, range queries, disjoint sets |
| Graphs | Trees, graph traversal, breadth-first search, shortest paths |
| Dynamic programming | Memoization, dynamic programming, tree DP, increasing subsequences |

## Try it in 60 seconds

1. Open **Why this topic?** in the demo profile. The learner solved three of six recursion tasks, and their target is dynamic programming.
2. Inspect **Concept map**. The highlighted path passes through Arrays, Recursion and Memoization on the way to Dynamic programming.
3. Open **Learning path** and select **Simulate independent solves**. Seven simulated solves move recursion from 50% to 76% and advance the focus to memoization. Use **Undo simulation** to restore the starting state.
4. Return to **Overview**. In **Focus session**, open **Trace the call stack**, try the quiz, then attempt **Weighted halves**. Reading a guide and passing its quiz leave coding mastery unchanged.
5. In **Library**, search for Backtracking. Use the bookmark to save it or open **2 drills** to choose between a core and a stretch task.
6. In **Progress**, compare solve rates, successful solve times, retries, abandonment and average difficulty on either side of the plan baseline. Filter by topic and source to compare similar attempts.

The 138 demo attempts are synthetic. The comparison illustrates the evaluation method and does not establish a causal improvement.

## Study and review

- **Focus session** tracks a guide, a concept check and a core drill on the current topic. The drill step reflects today's practice. The session follows your current focus as your path evolves.
- **Spaced review** schedules a topic after 1, 2, 4, 7, 10 or 14 days based on the latest streak of independent solves. An assisted attempt or miss brings it back after one day. The current focus stays in its own session.
- **Progress** shows filters for topic and source. Select any day in the 12-week activity grid to inspect the attempts. The mistake panel groups reported issues and suggests a way to practise.
- **Mastery trend** shows 7, 30 or 90 days. Hover, tap or use the left and right keys to inspect previous estimates.
- **Download app** saves an offline HTML copy. Export your CSV separately to take your attempts with you. Bookmarks, quizzes and settings stay on this device.

## Running locally

Open `index.html` in a modern browser. All styles, the dependency graph, practice generators and scoring code live in the file. No build, login, backend, telemetry or API key is required. To run the model and UI checks, use Node.js 20 or newer.

```sh
node test.mjs
```

The test suite exercises graph ordering, scoring, promotion and regression, all 48 drill formats, lesson coverage, spaced reviews, reference answers for selected variants, CSV round trips, validation and UI event flows with a small simulated DOM. It does not replace browser testing.

## Your own training history

Switch **Demo profile** to **My profile** for an empty workspace. **Import history** adds CSV rows to My profile, skips duplicates by timestamp, topic and problem ID, and suggests an initial goal from repeated misses. Download the template in the app or try [sample.csv](sample.csv). Files are parsed locally and rejected as a whole if any row is invalid.

| Field | Format |
| --- | --- |
| time | ISO date and time, including the time zone when possible |
| problem | Short problem ID or name, up to 80 characters |
| topic | One of the 24 labels on the concept map |
| rating | Integer from 800 to 3500 |
| minutes, retries | Whole minutes from 1 to 1440 and retries from 0 to 100 |
| result | solved, failed or abandoned |
| assisted | true or false |
| issue | none, concept, implementation, time, edge or other |
| source | practice or contest |
| contestEnd | Required ISO timestamp for contests, after or equal to the attempt time and no later than now |

Existing profiles from the 16-topic release remain compatible. A profile supports up to 10,000 attempts. Progress is local to this browser and origin. Export your profile to CSV before clearing browser data. If browser storage is unavailable, changes last for the session.

## How the model works

- **Evidence.** Each topic has a weighted Beta-style estimate with one virtual success and one virtual miss. The score is 100 × (1 + weighted credit) / (2 + total weight). Evidence has a 45-day half-life. Higher difficulty can increase credit. Time over the reference budget, retries, help and lower difficulty reduce it. Unsolved attempts get limited credit, abandonment gets zero.
- **Signals.** Conceptual understanding uses outcomes and reported mistakes. Implementation discounts repeat submissions. Independence measures unassisted solves. These are diagnostic proxies. Scores and drill difficulty bands are estimates. The model uses a dependency graph and weighted rules, with no external AI service or code execution.
- **Planning.** A depth-first traversal puts prerequisites before their dependants. The first unmet concept becomes the focus. Each stage needs 75% mastery and three distinct independent solves within 60 days at or above the reference rating minus 100. Declining performance can reopen a stage.
- **Difficulty.** A solve rate below 55%, two or more retries per attempt or slow solves lower the target by 100. Near-mastery raises it by 100 and mastery by 200. The practice range spans the target through target + 100, with a floor of 800.
- **Evaluation.** Overall mastery averages assessed topics. Daily snapshots use only information available through each date. Because the topic mix and difficulty can change, compare like-for-like groups and check the sample counts.

## Fair play

The app has no active contest feed, statement input, code submission or solution generator. It checks only final numeric outputs on its own generated exercises. Contest completion is self-reported and checked against the local clock. There is no independent contest verification or proctoring. The local checker is intended for learning, not secure judging.

## Project files

- `index.html` contains the runnable app and source. The functions `trainingModel`, `curriculum`, `shell` and `pathwiseApp` separate scoring and exercise generation, lesson content, markup and interactions.
- `test.mjs` contains the regression checks.
- `sample.csv` contains a small example history for import.

## Credits

Pathwise includes a Latin subset of Inter under the SIL Open Font License and selected Lucide icons under the ISC and MIT licenses. The license notices travel with the HTML file.
