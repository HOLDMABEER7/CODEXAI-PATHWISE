# Pathwise and AlgoTrail
<!-- Pathwise and AlgoTrail documentation -->
Find out what to practise next in competitive programming. Both apps use your results to find gaps, recommend a difficulty level and show which skills to work on first.

| Choose | Best for | Get started |
| --- | --- | --- |
| **Pathwise** | Guided lessons, quizzes and coding drills in your browser | [Open Pathwise](https://holdmabeer7.github.io/CODEXAI/) · [First session](#start-your-own-plan) |
| **AlgoTrail** | Tracking results and comparing progress with separate learner accounts | [View the sample dashboard](https://holdmabeer7.github.io/CODEXAI/preview.html) · [Run the Python app](#algotrail) |

The apps keep separate histories and use different scoring rules and CSV formats. Use [sample.csv](sample.csv) with Pathwise and [template.csv](template.csv) or [example.csv](example.csv) with AlgoTrail.

## Pathwise

[Open Pathwise in your browser](https://holdmabeer7.github.io/CODEXAI/) to try **24 topics, 24 quizzes and 48 drills**. No account or installation needed.

### Try the demo in a minute

Your first visit opens a **Demo profile** with 138 simulated attempts. The learner’s goal is **Dynamic programming**. Why is today’s focus **Recursion**?

1. On **Overview**, select **Why this topic?** You’ll see that the learner solved 3 of 6 recursion problems.
2. Close the panel and open **Concept map**. Follow the pink path from Arrays through Recursion and Memoization to Dynamic programming.
3. Choose **Learning path → Simulate independent solves**. In a fresh demo, seven more solves raise Recursion mastery from **50% to 76%** and move the focus to **Memoization**.
4. Select **Undo simulation** to return to the starting point.

### Start your own plan

1. Select **Demo profile → My profile** in the top right. Your practice stays separate from the demo. If you already have a CSV, [import it first](#import-your-pathwise-history).
2. Open **Learning path → Change goal**, choose a topic and select **Build path**. If you’re just starting out, try **Arrays**.
3. Go to **Overview → Focus session** for a short lesson, a one-question quiz and a practice exercise. Choose **Start practice** to skip straight to the exercise.

#### What do I enter in a drill?

Each drill gives you three separate inputs. Solve them on paper or in your own editor. Enter **one number per row** and select **Check outputs**. There’s no code to upload.

> Try **Library → Arrays → 2 drills → Peaks in a row**. Count the values larger than both neighbours. In `1 4 2 5 3`, the peaks are `4` and `5`, so the answer is `2`. Your drill will generate its own inputs.

Tick **I used help** if you needed a hint. Stuck? Select **End attempt**, choose what went wrong and select **Record result**.

### Find your way around Pathwise

| I want to… | Where to go |
| --- | --- |
| Revisit an earlier topic | **Overview → Spaced review** |
| Check which skills a topic builds on | **Concept map → All 24**, then select a topic |
| Find a lesson or a harder exercise | Search **Library** and choose **Guide**, **Quiz** or **2 drills** |
| Log practice from another site | **Log attempt**, enter the details and select **Save attempt** |
| See attempts from the past 12 weeks | **Progress → Practice activity**, then select a day |
| See recurring mistakes | **Progress → Mistake patterns** |
| Compare results before and after a date | **Progress → Set baseline**, then filter by topic and source |

<details>
<summary><strong>Which topics can I practise?</strong></summary>

Each guide includes a worked example and a common pitfall. Try the **Core** drill first, then **Stretch** for a harder variation. Bookmark a lesson to find it under **Saved topics**.

| Category | Topics |
| --- | --- |
| Sequences | Arrays, Strings, Sorting, Prefix sums |
| Foundations | Recursion, Greedy algorithms, Modular arithmetic, Bit manipulation |
| Search | Binary search, Two pointers, Sliding window, Backtracking |
| Data structures | Hash maps, Stacks, Range queries, Disjoint sets |
| Graphs | Trees, Graph traversal, Breadth-first search, Shortest paths |
| Dynamic programming | Memoization, Dynamic programming, Tree DP, Increasing subsequences |

</details>

### How do I move on in Pathwise?

Pathwise picks the first topic on your path that still needs work. To move on, meet both requirements shown in **Learning path → Advancement criteria**.

- Reach **75% mastery** for that topic.
- Solve **3 different problems without help** in the past **60 days**, each at or above the minimum rating shown for the topic.

**Still on the same topic at 75%?** Check **Independent solves**. Repeating one problem counts once. Lessons and quizzes count towards your focus session, while only problem attempts affect mastery.

<details>
<summary><strong>How scoring, difficulty and reviews work</strong></summary>

Pathwise estimates mastery and difficulty using rules that run in your browser. It uses no external AI service.

- **Mastery** gives more weight to recent results. An attempt loses half its weight every 45 days. Easier problems, retries, extra time and help can reduce credit. Unsolved attempts earn limited credit and abandoned attempts earn zero.
- **Topic scores** start with one virtual success and one virtual miss. The formula is `100 × (1 + weighted credit) / (2 + total weight)`, rounded to the nearest whole number. Overall mastery averages assessed topics. A topic can reopen as results change or older solves pass the 60-day limit.
- **Difficulty** starts at the topic’s reference rating and spans 100 points. A solve rate below 55%, an average of at least two retries or an average solve time above 150% of the reference time lowers the target by 100. Otherwise, the target rises by 100 at 65% mastery or by 200 once mastered. The minimum rating for qualifying solves is 100 below the reference rating, with a floor of 800.
- **Spaced review** brings back earlier topics after 2, 4, 7, 10 or 14 days as consecutive independent solves add up. A miss or assisted attempt resets the interval to one day. Your current topic stays in **Focus session**.

Select **Why this topic?** to see three clues. **Concepts** reflects outcomes and reported mistakes. **Implementation** accounts for retries. **Independence** measures how often you solve problems without help.

**Mastery trend** shows 7, 30 or 90 days. Hover, tap or use the arrow keys to inspect a day. In **Progress**, check the number and difficulty of problems before comparing periods.

</details>

### Import your Pathwise history

To add several attempts at once, save your spreadsheet as a CSV file (comma-separated values).

1. Open **Import history → Download template** or inspect [sample.csv](sample.csv).
2. Keep the header exactly as written and **replace the example rows** with your own attempts.
3. Choose the CSV file or paste its contents, then select **Import into My profile**.

Imports always go to **My profile**, even from the demo. If your profile is empty, Pathwise suggests a goal and uses the import date as your starting point for comparisons.

<details>
<summary><strong>CSV example, accepted values and common import errors</strong></summary>

```csv
time,problem,topic,rating,minutes,retries,result,assisted,issue,source,contestEnd
2026-01-12T10:00:00Z,Peaks 1,Arrays,800,12,0,solved,false,none,practice,
2026-01-14T14:20:00Z,Round 8 B,Recursion,1100,25,1,failed,false,concept,contest,2026-01-14T15:00:00Z
```

| Column | What to enter |
| --- | --- |
| `time` | Attempt date and time from 2000 onwards, in the past. Use ISO format as above. `Z` means UTC. |
| `problem` | A plain problem name or ID, up to 80 characters. Avoid starting with `=`, `+`, `-` or `@`. |
| `topic` | A topic name from **Concept map → All 24** |
| `rating` | Whole number from 800 to 3500 |
| `minutes` | Whole number from 1 to 1440 |
| `retries` | Whole number from 0 to 100 |
| `result` | `solved`, `failed` or `abandoned` |
| `assisted` | `true` if you used help, otherwise `false` |
| `issue` | `none`, `concept`, `implementation`, `time`, `edge` or `other` |
| `source` | `practice` or `contest` |
| `contestEnd` | Leave blank for practice and keep the trailing comma. For contests, use an ISO time at or after the attempt and no later than now. |

If a row is invalid, the whole import stops. Fix the reported line and try again. Pathwise skips duplicates with the same time, topic and problem ID. Each profile supports up to 10,000 attempts. The file size limit is 3 MB.

</details>

### Back up Pathwise or use it offline

- Pathwise saves progress in this browser. Before switching devices or clearing browser data, select **My profile → Export current CSV**. If you see **Session only**, export before closing the tab. Bookmarks, quizzes and settings stay in the original browser.
- To practise offline, select **Download app** at the bottom of Pathwise or download [index.html](index.html). Open the HTML file in a browser and use **Import history** to restore your attempts.

<details>
<summary><strong>Pathwise source and tests</strong></summary>

The app needs no build step, backend or API key. In [index.html](index.html), `trainingModel` handles recommendations and drill generation, `curriculum` holds the lessons, `shell` builds the page and `pathwiseApp` handles interactions.

With Node.js 20 or newer, run the following command from the repository folder.

```sh
node test.mjs
```

The [test suite](test.mjs) checks topic ordering, scoring, reviews, all 48 drill formats, CSV handling and simulated user interactions. Check layout and interactions in a browser as well.

</details>

## AlgoTrail

[Preview the sample dashboard](https://holdmabeer7.github.io/CODEXAI/preview.html) to explore a fictional learner’s 63 sessions across a plan for **Sliding window**. The preview is read-only. Run [app.py](app.py) to create profiles, record sessions and save progress in SQLite.

### Run the Python app

[Download the repository as a ZIP](https://github.com/HOLDMABEER7/CODEXAI/archive/refs/heads/main.zip) and extract it, or clone it with Git. Open a terminal in the folder containing `app.py`. You only need **Python 3.11 or newer** for the local server and tests.

```sh
python3 app.py --test
python3 app.py
```

On Windows, use `py` in place of `python3`. Once the server starts, open the [local dashboard](http://127.0.0.1:8000/) at `http://127.0.0.1:8000`. Press **Ctrl+C** to stop it. If port 8000 is busy, run `python3 app.py --port 8080` and open the [dashboard on port 8080](http://127.0.0.1:8080/).

### Try a learning path

Try this example with a fresh test profile.

1. Select **Sign in or register**, enter a handle and password, then select **Create profile**.
2. Under **Prerequisite map**, open **Change goal**, choose **Sorting** and select **Save goal**.
3. Use **Log or import practice** to log three different Arrays problems. For each, choose **Solved**, rating **800**, **10 minutes**, zero retries and **Yes** for *Worked independently*.
4. Look at **Next practice**. The focus moves from Arrays to Sorting. Log a fourth distinct Arrays problem as **Failed** to see Arrays return.

To add your own history, go to **Log or import practice → Import history**. Paste the header and rows from your completed [template.csv](template.csv) and select **Import sessions**. AlgoTrail displays dates in UTC.

<details>
<summary><strong>AlgoTrail CSV format and backups</strong></summary>

Use [example.csv](example.csv) for a test profile. Paste up to 2,000 sessions per import. Keep the exact header and use a separate row per session.

| Columns | Accepted values |
| --- | --- |
| `problem_id` | A stable ID of 1–64 characters. Start with a letter or digit. Dashes, dots and underscores are also allowed after the first character. |
| `topic` | An ID from **Accepted topic IDs** in the import form, such as `arrays` or `two_pointers` |
| `difficulty`, `minutes`, `retries` | Whole numbers from 800–3500, 1–1440 and 0–1000 respectively. Exclude the initial attempt from retries. |
| `result`, `independent` | `solved`, `failed` or `abandoned`. Use `1` for unaided work and `0` for assisted work. |
| `mistake` | `none`, `concept`, `implementation`, `complexity` or `time` |
| `source` | `practice` or `contest` |
| `ended_at`, `contest_end` | Use whole seconds and a time zone, such as `2026-01-10T16:30:00+05:30`. Leave the contest end blank for practice. For contests it must fall between the session end and now. |

Identical rows are skipped. Conflicting entries for the same profile, problem ID and end time cancel the entire import.

Use **Practice log → Export CSV** to download your sessions. Account and practice data live in `data/training.sqlite3` by default. Back up the database separately and keep it out of Git. Set `TRAIL_DB` to change the database path.

</details>

<details>
<summary><strong>How AlgoTrail chooses a topic and measures progress</strong></summary>

AlgoTrail covers **22 topics**. For each topic it uses the latest session for each of the 20 most recent distinct problems. Each older problem receives 90% of the next newer problem’s weight. Help, retries, extra time and low difficulty reduce credit. Failed and abandoned sessions earn zero.

Mastery requires **70%** and **three distinct independent solves** at or above the topic’s reference rating. The planner recommends a prerequisite you’re ready to work on before moving to the goal.

Changing your goal starts a new comparison and keeps your practice history. **Practice impact** compares first attempts on different problems, matched by topic and 200-point rating range. In the sample, the learner solved 43 of 63 problems overall. Across 14 matched pairs, they solved 10 before the plan and 12 after. This comparison alone cannot tell you what caused the difference.

</details>

<details>
<summary><strong>Package AlgoTrail or run it with Docker</strong></summary>

The repository includes the setup files. To create a shareable `AlgoTrail.zip` and fill in missing files, run `python3 app.py --setup`. It preserves existing files and packages the Python source, a standalone README, Docker files, example CSVs and a read-only preview. The archive excludes the database.

From the repository root, run the following commands with Docker installed.

```sh
docker build -t algotrail .
docker run --rm -p 127.0.0.1:8000:8000 -v algotrail-data:/data algotrail
```

The [Dockerfile](Dockerfile) installs Waitress from [requirements.txt](requirements.txt), runs the Python tests and starts the server with `--serve`. The named volume keeps your data between runs.

For hosting, use one instance with a persistent disk mounted at `/data` and writable by UID 10001. Match `PORT` to the hosting service and use `/health` for readiness checks. Put the service behind HTTPS, set `SECURE_COOKIE=1` for HTTPS, rate-limit account requests and back up the database.

</details>

## Fair play and credits

Use both apps for practice and **finished contests only**. They rely on the times you provide. Neither app accepts live contest statements, runs submitted code or generates solutions.

Pathwise includes a Latin subset of Inter under the SIL Open Font License and selected Lucide icons under the ISC and MIT licences. The HTML file includes the licence notices.
