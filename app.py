"""AlgoTrail | Adaptive competitive programming practice, Python 3.11+.

Run python3 app.py --test, then python3 app.py from the repository root.
The --setup command is optional for local use. No third-party imports are required
for the development server, self-tests, offline preview or data analysis.
"""
import csv
import hashlib
import hmac
import io
import os
import re
import secrets
import sqlite3
import time
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime, timedelta, timezone
from html import escape
from http.cookies import SimpleCookie, CookieError
from pathlib import Path
from statistics import median
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server
# AlgoTrail Python backend and SQLite tracker
# name, reference difficulty, direct prerequisites and a practice objective.
TOPICS = {
    "arrays": ("Arrays", 800, [], "Trace index boundaries and handle empty ranges."),
    "math": ("Basic math", 800, [], "Practise divisibility and integer arithmetic."),
    "sorting": ("Sorting", 900, ["arrays"], "Order records and test ties and duplicates."),
    "hashing": ("Hash maps", 1000, ["arrays"], "Count frequencies and track distinct values."),
    "prefix_sums": ("Prefix sums", 1000, ["arrays"], "Translate ranges into cumulative counts."),
    "two_pointers": ("Two pointers", 1100, ["sorting"], "Explain when each pointer can move."),
    "binary_search": ("Binary search", 1100, ["sorting"], "Test boundary cases in monotone searches."),
    "sliding_window": ("Sliding window", 1300, ["two_pointers", "hashing"], "Maintain counts as a window expands and shrinks."),
    "greedy": ("Greedy algorithms", 1300, ["sorting"], "Justify local choices using small counterexamples."),
    "recursion": ("Recursion", 1000, ["arrays"], "Trace base cases, return values and the call stack."),
    "graphs": ("Graph basics", 1100, ["arrays"], "Build and inspect adjacency lists."),
    "bfs": ("Breadth-first search", 1200, ["graphs"], "Trace the queue and the discovery order."),
    "dfs": ("Depth-first search", 1300, ["graphs", "recursion"], "Track entry and exit times across components."),
    "trees": ("Trees", 1400, ["dfs"], "Trace parent links and subtree sizes."),
    "dsu": ("Disjoint sets", 1500, ["graphs"], "Follow components across repeated merges."),
    "shortest_paths": ("Shortest paths", 1600, ["bfs", "greedy"], "Compare weighted and unweighted path tasks."),
    "dp": ("Dynamic programming", 1400, ["recursion"], "Define states and dependencies before coding."),
    "knapsack": ("Knapsack", 1600, ["dp"], "Compare states for limited and unlimited choices."),
    "tree_dp": ("Tree DP", 1800, ["trees", "dp"], "Combine child states in a postorder traversal."),
    "interval_dp": ("Interval DP", 1800, ["dp", "prefix_sums"], "Practise transitions between nested intervals."),
    "segment_tree": ("Segment trees", 1700, ["recursion", "prefix_sums"], "Contrast static queries with point updates."),
    "modular": ("Modular arithmetic", 1200, ["math"], "Test modular operations with large operands."),
}
THRESHOLD = 70
NEEDED = 3
WINDOW = 20


def ancestors(goal, graph=TOPICS):
    """Return each prerequisite once, before its dependents. Reject a broken DAG."""
    seen, active, order = set(), set(), []

    def visit(key):
        if key in active or key not in graph:
            raise ValueError("Invalid concept graph at " + key)
        if key in seen:
            return
        active.add(key)
        for parent in graph[key][2]:
            visit(parent)
        active.remove(key)
        seen.add(key)
        order.append(key)

    visit(goal)
    return order


for _key in TOPICS:
    ancestors(_key)


def pct(n, d):
    return round(n * 100 / d, 1) if d else None


def summary(rows):
    solved = [r for r in rows if r["result"] == "solved"]
    abandoned = sum(r["result"] == "abandoned" for r in rows)
    n = len(rows)
    return dict(n=n, solved=len(solved), rate=pct(len(solved), n),
                independent=sum(r["independent"] for r in solved),
                minutes=median(r["minutes"] for r in solved) if solved else None,
                retries=round(sum(r["retries"] for r in rows) / n, 2) if n else None,
                abandoned=abandoned, abandonment=pct(abandoned, n),
                failed=n - len(solved) - abandoned)


def band(rating):
    return rating // 200 * 200


def quality(r, base):
    """Fractional success. A failure is evidence, never a negative probability."""
    if r["result"] != "solved":
        return 0.0
    expected = 20 + (r["difficulty"] - 800) / 40
    speed = max(.75, 1 - .10 * max(0, r["minutes"] / expected - 1))
    level = max(.65, min(1, 1 + (r["difficulty"] - base) / 1000))
    retry = max(.65, 1 - .07 * r["retries"])
    return speed * level * retry * (1 if r["independent"] else .5)


def estimate(rows, base):
    """Use the latest session for each of the 20 most recent distinct problems."""
    recent = {}
    for r in reversed(rows):
        recent.setdefault(r["problem_id"], r)
        if len(recent) == WINDOW:
            break
    if not recent:
        return None, 0
    positive, total, clean = 1.0, 2.0, 0  # Beta(1,1) prior
    for age, r in enumerate(recent.values()):
        weight = .90 ** age
        positive += weight * quality(r, base)
        total += weight
        if r["result"] == "solved" and r["independent"] and r["difficulty"] >= base:
            clean += 1
    return round(100 * positive / total), clean


def diagnose(rows, base):
    """Self-reported errors take priority over inferred patterns."""
    if not rows:
        return "No history", "Try a short diagnostic to establish a baseline."
    recent = rows[-8:]
    counts = Counter(r["mistake"] for r in recent if r["mistake"] != "none")
    tips = {
        "concept": "Explain the idea in your own words before coding.",
        "implementation": "Dry-run boundary cases and review your previous mistakes.",
        "complexity": "Estimate the running time before writing code.",
        "time": "Rehearse a short, timed practice set.",
    }
    if counts:
        tag, n = counts.most_common(1)[0]
        if n >= 2:
            return tag.capitalize(), f"{n} of the last {len(recent)} sessions flagged {tag}. " + tips[tag]
    if sum(r["result"] == "abandoned" for r in recent) >= 2:
        return "Abandonment", "At least two recent sessions were abandoned. Try a smaller difficulty step."
    if sum(r["retries"] >= 3 for r in recent) >= 2:
        return "Retries", "Several problems needed repeated attempts. Check edge cases before submitting."
    if sum(r["result"] == "solved" and not r["independent"] for r in recent) >= 2:
        return "Independence", "Several solves used outside help. Revisit the category unaided."
    if sum(r["result"] == "solved" and r["minutes"] > 1.5 * (20 + (r["difficulty"] - 800) / 40)
           for r in recent) >= 2:
        return "Pacing", "Multiple solves exceeded the time guide by 50%. Try a focused timed set."
    if sum(r["result"] != "solved" for r in recent) >= 2:
        return "Accuracy", "Multiple recent problems were unsolved. Review your past reasoning."
    if not any(r["difficulty"] >= base for r in recent):
        return "Difficulty", "Your recent practice was below the reference rating."
    return "Practice", "Build consistency with fresh, independent solves."


def profile(key, rows):
    name, base, parents, objective = TOPICS[key]
    score, clean = estimate(rows, base)
    mastered = (score or 0) >= THRESHOLD and clean >= NEEDED
    signal, reason = diagnose(rows, base)
    grouped = defaultdict(list)
    for r in rows:
        grouped[band(r["difficulty"])].append(r)
    return dict(id=key, name=name, base=base, parents=parents, objective=objective,
                score=score, clean=clean, mastered=mastered, signal=signal, reason=reason,
                bands=[dict(low=k, **summary(v)) for k, v in sorted(grouped.items())],
                **summary(rows))


def route(goal, profiles):
    """Prefer weak ready prerequisites, then untested ones, then downstream work."""
    relevant = ancestors(goal)
    pending = {k for k in relevant if not profiles[k]["mastered"]}
    steps = []
    while pending:
        ready = [k for k in relevant if k in pending and not pending.intersection(ancestors(k)[:-1])]
        key = min(ready, key=lambda k: (profiles[k]["score"] is None,
                                        profiles[k]["score"] or 0, profiles[k]["base"]))
        t = profiles[key]
        base, score = t["base"], t["score"]
        if score is None:
            phase, low, reason = "Assess", base, "There is no recorded evidence yet. Start at the reference rating."
        elif score < 50 and base > 800:
            phase, low = "Rebuild", max(800, base - 200)
            reason = f"Start below {base} while accuracy recovers. Then return to {base} for independent practice."
        else:
            phase, low = ("Apply" if key == goal else "Strengthen"), base
            reason = f"Practise at {base} or above to build independent evidence."
        children = [profiles[q]["name"] for q in relevant if key in profiles[q]["parents"]]
        link = "Supports " + " and ".join(children) + "." if children else "This is your target concept."
        steps.append(dict(id=key, phase=phase, low=low, high=low + 100, link=link, rationale=reason))
        pending.remove(key)
    if not steps:
        base = profiles[goal]["base"]
        steps.append(dict(id=goal, phase="Stretch", low=base + 200, high=base + 300,
                          link="All prerequisites and the goal have met the mastery criteria.",
                          rationale="Increase difficulty and check retention on new problems."))
    return steps


def comparison(rows, start, scope):
    """Pair by concept and rating band. Avoid counting a repeated problem as transfer."""
    before, after = defaultdict(list), defaultdict(list)
    seen, eligible = set(), 0
    for r in rows:
        if r["topic"] not in scope:
            continue
        if r["ended_at"] >= start:
            eligible += 1
        if r["problem_id"] in seen:
            continue
        seen.add(r["problem_id"])
        bucket = (r["topic"], band(r["difficulty"]))
        (before if r["ended_at"] < start else after)[bucket].append(r)
    left, right = [], []
    for bucket in sorted(before.keys() & after.keys()):
        count = min(len(before[bucket]), len(after[bucket]))
        left.extend(before[bucket][-count:])
        right.extend(after[bucket][:count])
    return dict(start=start, scope=scope, before=summary(left), after=summary(right),
                eligible=eligible, pairs=len(left))


def dashboard(rows, goal, start):
    rows = sorted(rows, key=lambda r: (r["ended_at"], r["problem_id"]))
    grouped, history = defaultdict(list), defaultdict(list)
    for r in rows:
        key = r["topic"]
        grouped[key].append(r)
        score, _ = estimate(grouped[key], TOPICS[key][1])
        history[key].append([r["ended_at"], score])
    topics = {k: profile(k, grouped[k]) for k in TOPICS}
    for key, t in topics.items():
        t["history"] = history[key][-30:]
        t["gaps"] = [p for p in ancestors(key)[:-1] if not topics[p]["mastered"]]
    return dict(goal=goal, summary=summary(rows), topics=topics, steps=route(goal, topics),
                threshold=THRESHOLD, required=NEEDED, records=rows[::-1],
                impact=comparison(rows, start, ancestors(goal)))


DB = Path(os.environ.get("TRAIL_DB", "data/training.sqlite3"))
SECURE = os.environ.get("SECURE_COOKIE", "0") == "1"
UTC = timezone.utc
SESSION_SECONDS = 7 * 86400
COLUMNS = ("problem_id", "topic", "difficulty", "result", "minutes", "retries",
           "independent", "mistake", "source", "ended_at", "contest_end")
RESULTS = ("solved", "failed", "abandoned")
MISTAKES = ("none", "concept", "implementation", "complexity", "time")


class InputError(ValueError):
    pass


def utcnow():
    return datetime.now(UTC).replace(microsecond=0)


def stamp(dt):
    return dt.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def timestamp(value):
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if dt.tzinfo is None or dt.microsecond or "T" not in value:
            raise ValueError
        return stamp(dt)
    except (ValueError, OverflowError):
        raise InputError("Use an ISO timestamp with a time zone and whole seconds, e.g. 2026-01-10T16:30:00Z.") from None


def number(value, low, high, field):
    if not re.fullmatch(r"[0-9]{1,5}", value) or not low <= int(value) <= high:
        raise InputError(f"{field} must be a whole number between {low} and {high}.")
    return int(value)


def checked(row, now):
    if set(row) != set(COLUMNS) or any(v is None for v in row.values()):
        raise InputError("Use the exact columns in the CSV template.")
    r = {k: v.strip() for k, v in row.items()}
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", r["problem_id"]):
        raise InputError("Use a short alphanumeric problem ID. Dashes, dots and underscores are allowed after the first character.")
    for field, choices in (("topic", TOPICS), ("result", RESULTS), ("mistake", MISTAKES),
                           ("source", ("practice", "contest")), ("independent", ("0", "1"))):
        if r[field] not in choices:
            raise InputError("Unknown " + field + ". Check the template.")
    r["difficulty"] = number(r["difficulty"], 800, 3500, "Difficulty")
    r["minutes"] = number(r["minutes"], 1, 1440, "Minutes")
    r["retries"] = number(r["retries"], 0, 1000, "Retries")
    r["independent"] = int(r["independent"])
    r["ended_at"] = timestamp(r["ended_at"])
    if r["ended_at"] > stamp(now):
        raise InputError("Log only finished sessions.")
    if r["source"] == "contest":
        r["contest_end"] = timestamp(r["contest_end"])
        if r["contest_end"] > stamp(now) or r["ended_at"] > r["contest_end"]:
            raise InputError("The contest must have ended, and the session must finish by contest end. Log later practice as practice.")
    elif r["contest_end"]:
        raise InputError("Leave contest end blank for practice.")
    return r


def read_csv(content, now):
    reader = csv.DictReader(io.StringIO(content.lstrip("\ufeff")), strict=True)
    try:
        if tuple(reader.fieldnames or []) != COLUMNS:
            raise InputError("Header mismatch. Copy the header from the template.")
        rows = []
        for row in reader:
            if len(rows) >= 2000:
                raise InputError("Import at most 2,000 sessions at once.")
            try:
                rows.append(checked(row, now))
            except InputError as exc:
                raise InputError(f"CSV line {reader.line_num} — {exc}") from exc
    except csv.Error as exc:
        raise InputError("Invalid CSV formatting.") from exc
    if not rows:
        raise InputError("Add one or more rows below the header.")
    return rows


def write_csv(rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=COLUMNS, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def demo(now):
    """Fictional, deterministic sessions spanning a path change."""
    start = now - timedelta(days=14)
    records = []
    plan = {
        "arrays": "SSSSSSSS", "sorting": "FSSSSSS", "hashing": "FASSFSSS",
        "two_pointers": "FFAFSFFS", "sliding_window": "FAFSF",
        "graphs": "SFS", "bfs": "FS", "prefix_sums": "SSSS", "recursion": "AFS",
    }
    later = {"arrays": "SS", "sorting": "SS", "hashing": "SSS",
             "two_pointers": "FSSS", "sliding_window": "FSS", "graphs": "S"}
    for half, batch in enumerate((plan, later)):
        count = sum(map(len, batch.values()))
        position = 0
        for j in range(max(map(len, batch.values()))):
            for k, seq in batch.items():
                if j >= len(seq):
                    continue
                n = len(records) + 1
                finish = start + timedelta(days=(14 * position / count) - (0 if half else 14))
                position += 1
                outcome = {"F": "failed", "S": "solved", "A": "abandoned"}[seq[j]]
                missed = outcome != "solved"
                tag = "implementation" if k == "two_pointers" else "concept"
                contest = n % 5 == 0
                values = [f"DEMO-{n:03}", k, TOPICS[k][1], outcome,
                          16 + n % 12 + 9 * missed + 5 * (1 - half),
                          3 if missed else n % 2, int(n % 17 != 0),
                          tag if missed else "none", "contest" if contest else "practice",
                          stamp(finish), stamp(finish + timedelta(minutes=25)) if contest else ""]
                records.append(checked(dict(zip(COLUMNS, map(str, values))), now))
    return records, stamp(start)


def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, salt BLOB NOT NULL,
            digest BLOB NOT NULL, goal TEXT NOT NULL, started TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY, uid INTEGER REFERENCES users(id) ON DELETE CASCADE,
            expires INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS attempts (
            uid INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            problem_id TEXT NOT NULL, topic TEXT NOT NULL, difficulty INTEGER NOT NULL,
            result TEXT NOT NULL, minutes INTEGER NOT NULL, retries INTEGER NOT NULL,
            independent INTEGER NOT NULL, mistake TEXT NOT NULL, source TEXT NOT NULL,
            ended_at TEXT NOT NULL, contest_end TEXT NOT NULL,
            PRIMARY KEY(uid, problem_id, ended_at));
        CREATE INDEX IF NOT EXISTS by_time ON attempts(uid, ended_at);
    """)
    return db


def records_for(db, uid):
    result = db.execute("SELECT " + ",".join(COLUMNS) +
                        " FROM attempts WHERE uid=? ORDER BY ended_at, problem_id", (uid,))
    return [dict(r) for r in result]


def insert_rows(db, uid, rows):
    """Commit a whole batch or roll back on any conflicting duplicate."""
    query = ("INSERT INTO attempts(uid," + ",".join(COLUMNS) + ") VALUES(" +
             ",".join("?" for _ in range(len(COLUMNS) + 1)) +
             ") ON CONFLICT(uid,problem_id,ended_at) DO NOTHING")
    added = 0
    with db:
        for r in rows:
            cur = db.execute(query, [uid] + [r[k] for k in COLUMNS])
            if not cur.rowcount:
                old = db.execute("SELECT * FROM attempts WHERE uid=? AND problem_id=? AND ended_at=?",
                                 (uid, r["problem_id"], r["ended_at"])).fetchone()
                if any(old[k] != r[k] for k in COLUMNS):
                    raise InputError("Conflicting session for " + r["problem_id"] +
                                     ". Correct the ID or timestamp. No rows imported.")
            added += cur.rowcount
    return added


def digest(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600000)


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def authenticate(db, form, now):
    name = form.get("name", "").lower().strip()
    password = form.get("password", "")
    if not re.fullmatch(r"[a-z0-9_]{3,32}", name) or not 10 <= len(password) <= 128:
        raise InputError("Use a 3–32 character handle with letters, digits or underscores and a 10–128 character password.")
    user = db.execute("SELECT * FROM users WHERE name=?", (name,)).fetchone()
    salt = user["salt"] if user else secrets.token_bytes(16)
    hashed = digest(password, salt)
    token = secrets.token_hex(32)
    with db:
        if form.get("action") == "register":
            try:
                uid = db.execute("INSERT INTO users(name,salt,digest,goal,started) VALUES(?,?,?,?,?)",
                                 (name, salt, hashed, "sliding_window", stamp(now))).lastrowid
            except sqlite3.IntegrityError:
                raise InputError("Handle unavailable. Choose another handle or sign in.") from None
        else:
            if not user or not hmac.compare_digest(user["digest"], hashed):
                raise InputError("Check your handle and password.")
            uid = user["id"]
        db.execute("DELETE FROM sessions WHERE expires<=?", (int(time.time()),))
        db.execute("INSERT INTO sessions VALUES (?,?,?)",
                   (token_hash(token), uid, int(time.time()) + SESSION_SECONDS))
    return token


CSS = """
*{box-sizing:border-box}
:root{--ink:#2b1922;--sub:#6e5963;--brand:#d20e62;--line:#efdfe6}
body{margin:0;background:#fff7fa;color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}
main,.nav{max-width:1170px;margin:auto;padding:0 30px}
main{padding-bottom:50px}
header{background:white;border-bottom:1px solid var(--line)}
.nav,.row,nav,.actions,.brand{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.nav,.row{justify-content:space-between}
.nav{min-height:76px;padding-block:14px}
.brand{font-size:21px;letter-spacing:-1px;color:var(--ink);font-weight:800;gap:8px}
nav{gap:20px}
a,.link{color:#b60851;text-decoration:none;font-weight:650}
nav a{font-size:14px;color:#6e5963}
a:hover,.link:hover{text-decoration:underline}
button,.btn{display:inline-block;font:inherit;font-weight:650;font-size:14px;line-height:1.5;
 border:none;background:var(--brand);color:white;padding:11px 17px;border-radius:10px;cursor:pointer}
button:hover,.btn:hover{background:#a5094b;text-decoration:none}
.link,.link:hover{background:none;padding:0}
h1,h2,h3,p{margin:0;overflow-wrap:anywhere}
h1,h2,h3,strong{letter-spacing:-.035em;line-height:1.2}
h1{font-size:clamp(30px,4vw,40px)}h2{font-size:23px}h3{font-size:18px}
p{margin-top:7px;color:var(--sub)}
small,.small{font-size:13px;color:var(--sub)}
.eyebrow{text-transform:uppercase;font-weight:750;letter-spacing:.13em;font-size:11px;color:var(--brand);margin-bottom:10px}
.head{margin:36px 0 20px}
.grid,.stats,.fields{display:grid;gap:16px}
.stats{grid-template-columns:repeat(4,1fr)}
.grid{grid-template-columns:1.2fr 1fr;margin-top:17px}
.fields{grid-template-columns:repeat(2,minmax(0,1fr));margin-top:15px}
.card{min-width:0;background:white;border:1px solid var(--line);border-radius:18px;padding:24px;box-shadow:0 2px 4px #20081303}
.stats .card{padding:18px 22px}
.stats strong{display:block;font-size:31px;margin:7px 0 3px;font-variant-numeric:tabular-nums}
.hero{position:relative;isolation:isolate;overflow:hidden;background:#d20e62;color:white;padding:28px;border:0}
.hero h2{font-size:34px;max-width:75%}.hero p{color:white;max-width:75%;font-size:15px}
.hero .eyebrow{color:white}.hero .btn{background:white;color:#a5094b;margin-top:19px}
.hero .btn:hover{background:#ffe4ef}a:focus-visible,button:focus-visible{outline:3px solid currentColor;outline-offset:3px}
.hero .btn:focus-visible{outline-color:white}
.art{position:absolute;right:-30px;top:0;height:100%;width:32%;z-index:-1}
.badge{display:inline-block;font-size:12px;padding:4px 10px;border-radius:15px;font-weight:650;background:#ffe4ef;color:#a5094b}
.solved{color:#086953;background:#d9f6eb}.failed{color:#ab4242;background:#ffedeb}
.abandoned{color:#925110;background:#fff1d6}
.chart{display:block;margin-top:15px;width:100%;height:auto}
.space{margin-top:17px}
.stack>*+*{margin-top:15px}
.step{display:grid;grid-template-columns:38px 1fr;gap:12px;position:relative;padding:20px 0;border-bottom:1px solid var(--line)}
.step:last-child{border:0;padding-bottom:0}
.num{width:34px;height:34px;text-align:center;line-height:34px;border-radius:50%;font-weight:700;color:#a5094b;background:#ffe4ef}
.scroll{overflow:auto;max-height:560px}
table{width:100%;border-collapse:collapse;text-align:left;font-size:14px;font-variant-numeric:tabular-nums}
th,td{border-bottom:1px solid #efdfe6;white-space:nowrap;padding:12px 12px 12px 0}
th{color:var(--sub);font-weight:600;position:sticky;top:0;background:white}
tr:last-child td{border:none}
input,select,textarea{display:block;width:100%;border:1px solid #d9c4ce;border-radius:9px;padding:11px;background:white;color:inherit;font:inherit;margin-top:5px}
label{display:block;font-size:14px;font-weight:600}
textarea,code{font-family:ui-monospace,monospace;font-size:13px;overflow-wrap:anywhere}
summary{cursor:pointer;font-weight:650}
.narrow{max-width:720px;margin:38px auto}
.notice{padding:14px 19px;background:#ffe4ef;color:#661037;border-radius:12px;margin-top:20px}
section,article{scroll-margin-top:15px}
footer{font-size:13px;color:var(--sub);padding-top:28px}
progress{accent-color:var(--brand);width:66px;height:9px;margin-right:7px}
@media(max-width:850px){.grid{grid-template-columns:1fr}.stats{grid-template-columns:repeat(2,1fr)}
nav{order:3;width:100%;gap:14px}.nav{padding-block:14px}.card,.hero{padding:19px}}
@media(max-width:540px){main,.nav{padding-inline:15px}.fields{grid-template-columns:1fr}
.stats{gap:9px}.stats .card{padding:14px}.stats strong{font-size:26px}
.art{display:none}.hero h2,.hero p{max-width:100%}.head{margin-top:23px}.actions{gap:9px}.nav{gap:10px}nav a{font-size:13px}}
"""

LOGO = """<svg aria-hidden="true" width="35" height="35" viewBox="0 0 36 36">
<rect width="36" height="36" rx="11" fill="#d20e62"/>
<path d="M7 25L15 12L21 22L28 10" stroke="white" stroke-width="3" fill="none" stroke-linecap="round"/>
<circle cx="28" cy="10" r="3.6" fill="#ffffff"/></svg>"""
ART = """<svg class="art" aria-hidden="true" viewBox="0 0 210 260" preserveAspectRatio="xMidYMid slice">
<g fill="none" stroke="#e5317d" stroke-width="1.3">
<circle cx="215" cy="135" r="80"/><circle cx="215" cy="135" r="98"/><circle cx="215" cy="135" r="116"/>
<circle cx="215" cy="135" r="134"/><circle cx="215" cy="135" r="152"/><circle cx="215" cy="135" r="170"/>
<path d="M75 280 Q40 220 122 182 T130 105 T174 30" stroke="#ffd0e5" stroke-width="2.8" stroke-dasharray="6 5"/>
</g><g fill="#d20e62" stroke="#ffe4ef" stroke-width="3"><circle cx="122" cy="182" r="7"/>
<circle cx="130" cy="105" r="7"/></g><circle cx="174" cy="30" r="9" fill="#ffffff"/></svg>"""


def csrf_field(token):
    return f'<input type="hidden" name="csrf" value="{token}">'


def frame(content, user=None, token="", offline=False):
    home = "#top" if offline else "/"
    if offline:
        action = '<span class="badge">Offline demo</span>'
    elif user:
        action = f"""<form method="post" action="/logout">{csrf_field(token)}
        <span class="small">{escape(user['name'])} &nbsp; </span><button class="link">Sign out</button></form>"""
    else:
        action = '<a class="btn" href="/account">Sign in or register</a>'
    prefix = "" if offline else "/"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
    <title>AlgoTrail · Competitive programming practice</title><meta name="viewport" content="width=device-width,initial-scale=1">
    <style>{CSS}</style></head><body id="top"><header><div class="nav">
    <a class="brand" href="{home}">{LOGO} AlgoTrail</a>
    <nav><a href="{home}">Overview</a><a href="{prefix}#path">Learning path</a>
    <a href="{prefix}#topics">Concepts</a><a href="{prefix}#impact">Impact</a>
    <a href="{prefix}#log">Practice log</a></nav>{action}</div></header>
    <main>{content}<footer>AlgoTrail &nbsp; / &nbsp; Practice and completed contests only. All dates use UTC.</footer>
    </main></body></html>"""


def fmt(value, suffix=""):
    return "—" if value is None else f"{value:g}{suffix}"


def table(head, body):
    header = "".join(f"<th>{v}</th>" for v in head)
    rows = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>" for row in body)
    return f'<div class="scroll"><table><thead><tr>{header}</tr></thead><tbody>{rows}</tbody></table></div>'


def options(pairs, selected=None):
    return "".join(f'<option value="{key}"{" selected" if key == selected else ""}>{name}</option>'
                   for key, name in pairs)


def topics_menu(selected):
    return options([(k, v[0]) for k, v in TOPICS.items()], selected)


def metrics(data):
    info = data["summary"]
    mastered = sum(t["mastered"] for t in data["topics"].values())
    items = [("Solve rate", fmt(info["rate"], "%"), f'{info["solved"]} of {info["n"]} sessions'),
             ("Independent solves", info["independent"], "Without outside help"),
             ("Median solve time", fmt(info["minutes"], "m"), "Successful sessions"),
             ("Mastered topics", f"{mastered} / {len(TOPICS)}", "Across the graph")]
    return '<div class="stats">' + "".join(
        f'<div class="card"><small>{a}</small><strong>{b}</strong><small>{c}</small></div>'
        for a, b, c in items) + "</div>"


def trend(t):
    points = t["history"]
    if not points:
        return "<p>No performance data yet. Log practice to see a trend.</p>"
    marks, coords = [], []
    for i, (date, score) in enumerate(points):
        x = 35 + 346 * i / max(1, len(points) - 1)
        y = 122 - score * 1.08
        coords.append(f"{x:.2f},{y:.2f}")
        marks.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#d20e62" stroke="white" stroke-width="1.6"><title>{date} · {score}%</title></circle>')
    lines = ""
    for value in (100, THRESHOLD, 35, 0):
        y = 122 - value * 1.08
        color = "#0a9277" if value == THRESHOLD else "#efdfe6"
        lines += f'<path d="M35 {y}H385" stroke="{color}" stroke-dasharray="4 4"/><text x="0" y="{y+4}">{value}</text>'
    return f"""<svg class="chart" viewBox="0 0 400 150" role="img" aria-label="{t['name']} mastery over recent sessions"
       font-size="11" fill="#6e5963">
       <polygon points="35,122 {' '.join(coords)} {x},122" fill="#ffe4ef"/>
       {lines}
       <polyline points="{' '.join(coords)}" stroke="#d20e62" stroke-width="3" stroke-linejoin="round" fill="none"/>
       {''.join(marks)}<text x="35" y="144">{points[0][0][:10]}</text>
       <text x="385" y="144" text-anchor="end">{points[-1][0][:10]}</text></svg>"""


def graph(data):
    """A layered, directed SVG for the selected goal's prerequisite subgraph."""
    levels, grouped, pos = {}, defaultdict(list), {}
    for k in ancestors(data["goal"]):
        levels[k] = 1 + max((levels[p] for p in TOPICS[k][2]), default=-1)
        grouped[levels[k]].append(k)
    width = max(410, 205 * max(map(len, grouped.values())))
    height = len(grouped) * 78
    for depth, concepts in grouped.items():
        for index, k in enumerate(concepts):
            pos[k] = (width * (index + .5) / len(concepts), 38 + depth * 78)
    edges, nodes = [], []
    for k, (x, y) in pos.items():
        t = data["topics"][k]
        for parent in t["parents"]:
            px, py = pos[parent]
            edges.append(f'<path d="M{px},{py+23} C{px},{py+39} {x},{y-39} {x},{y-28}" fill="none" stroke="#977682" stroke-width="1.7" marker-end="url(#end)"/>')
        fill = "#dbf6eb" if t["mastered"] else "#ffe4ef" if t["n"] else "#f8f3f5"
        stroke = "#d20e62" if k == data["steps"][0]["id"] else "none"
        score = fmt(t["score"], "%") if t["n"] else "No history"
        nodes.append(f"""<g transform="translate({x},{y})"><rect x="-94" y="-22" width="188" height="44"
            rx="11" fill="{fill}" stroke="{stroke}" stroke-width="2"/>
            <text y="-2" font-weight="600">{t['name']}</text><text y="14" font-size="11">{score}</text></g>""")
    return f"""<div class="scroll"><svg viewBox="0 0 {width} {height}" style="display:block;width:100%;min-width:{width*.84}px"
      font-size="13" text-anchor="middle" role="img" aria-label="Prerequisites leading to the goal">
      <defs><marker id="end" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
      <path d="M0 0L6 3L0 6Z" fill="#977682"/></marker></defs>{''.join(edges+nodes)}</svg></div>"""


def path_view(data, token, signed_in):
    target = data["goal"]
    goal = TOPICS[target][0]
    picker = ""
    if signed_in:
        picker = f"""<details class="space"><summary>Change goal</summary>
          <form class="stack space" action="/goal" method="post">{csrf_field(token)}
          <label>Target concept<select name="goal">{topics_menu(target)}</select></label>
          <p>Changing the goal starts a new comparison now. All practice remains available.</p>
          <button>Save goal</button></form></details>"""
    steps = ""
    for i, s in enumerate(data["steps"], 1):
        t = data["topics"][s["id"]]
        steps += f"""<div class="step"><span class="num">{i}</span><div>
        <div class="row"><h3>{t['name']}</h3><span class="badge">{s['phase']} · {s['low']}–{s['high']}</span></div>
        <p>{s['link']} {s['rationale']}</p><p>{t['objective']}</p>
        <p class="small">{fmt(t['score'], '%')} mastery · {t['clean']} qualifying solves</p></div></div>"""
    return f"""<section class="grid" id="path"><div class="card">
        <div class="eyebrow">Goal · {goal}</div><h2>Learning path</h2>
        <p>Reach {THRESHOLD}% and solve {NEEDED} distinct problems independently at or above the reference rating to master a topic.</p>
        {steps}</div><div class="card"><h2>Prerequisite map</h2>
        <p>Arrows point to the skills that build on each foundation.</p>
        <div class="space">{graph(data)}</div>
        <p class="small">Green means mastered. A pink outline marks the current step.</p>{picker}</div></section>"""


def topics_view(data):
    stats = []
    detail = ""
    for k, t in data["topics"].items():
        parents = ", ".join(TOPICS[p][0] for p in t["parents"]) or "Foundation"
        mark = '<span class="badge solved">Mastered</span>' if t["mastered"] else t["signal"]
        mastery = "—" if not t["n"] else f'<progress value="{t["score"]}" max="100"></progress>{t["score"]}%'
        stats.append([t["name"], mastery, mark, t["base"], t["n"], fmt(t["rate"], "%"),
                      fmt(t["minutes"], "m"), fmt(t["retries"]), fmt(t["abandonment"], "%"), parents])
        if t["n"]:
            bands = table(["Rating", "Sessions", "Solved", "Independent", "Median", "Avg retries", "Abandoned"],
                          [[f'{b["low"]}–{b["low"]+199}', b["n"], fmt(b["rate"], "%"), b["independent"],
                            fmt(b["minutes"], "m"), fmt(b["retries"]), b["abandoned"]] for b in t["bands"]])
            gaps = ", ".join(TOPICS[g][0] for g in t["gaps"]) or "None"
            detail += f"""<details class="space"><summary>{t['name']} · {t['score']}%</summary>
            <p>{t['reason']} {t['objective']}</p><p>Prerequisites to check — {gaps}.</p>
            <div style="max-width:480px">{trend(t)}</div>{bands}</details>"""
    return f"""<section id="topics" class="card space"><h2>Concepts</h2>
    <p>Session statistics use the full history. Mastery uses recent distinct problems. A dash means there is no evidence.</p>
    {table(['Concept','Mastery','Signal','Reference','Sessions','Solved','Median','Avg retries','Abandonment','Requires'], stats)}
    <details class="space"><summary>Trends and difficulty breakdowns</summary>
    {detail or '<p>Log a practice session to get started.</p>'}</details></section>"""


def impact_view(item):
    n = item["pairs"]
    if n:
        output = []
        for label, key, unit in (("Solve rate", "rate", "%"), ("Independent solves", "independent", ""),
                                 ("Median solve time", "minutes", "m"), ("Average retries", "retries", ""),
                                 ("Abandonment", "abandonment", "%")):
            a, b = item["before"][key], item["after"][key]
            suffix = " pp" if unit == "%" else unit
            change = "—" if None in (a, b) else f"{b-a:+.2f}" + suffix
            output.append([label, fmt(a, unit), fmt(b, unit), change])
        body = table(["Metric", "Before", "After", "Change"], output)
        if n < 5:
            body += "<p>Small sample. Treat these differences as preliminary.</p>"
    else:
        body = "<p>Waiting for a fresh problem in a topic and rating band practised before the goal started.</p>"
    return f"""<section class="card space" id="impact"><div class="row"><h2>Practice impact</h2>
    <span class="badge">{n} matched pairs</span></div>
    <p>Goal started {item['start']}. {item['eligible']} sessions on this path since then.</p>
    {body}<p class="small">Each side uses the same number of first encounters per concept and 200-point rating band.
    Rate changes use percentage points (pp). Many other factors can affect these results.</p></section>"""


def log_view(data, online):
    recent = data["records"]
    download = '<a href="/export.csv">Export CSV ↓</a>' if online else ""
    rows = []
    for r in recent[:150]:
        verdict = r["result"]
        rows.append([r["ended_at"][:16].replace("T", " "), escape(r["problem_id"]),
                     TOPICS[r["topic"]][0], r["difficulty"],
                     f'<span class="badge {verdict}">{verdict}</span>', r["minutes"],
                     r["retries"], "Yes" if r["independent"] else "No", r["mistake"], r["source"]])
    return f"""<section id="log" class="card space"><div class="row"><h2>Practice log</h2>{download}</div>
      <p>Showing the latest {len(rows)} of {len(recent)} sessions.</p>
      {table(['UTC','Problem','Concept','Rating','Result','Minutes','Retries','Unaided','Mistake','Source'], rows)}</section>"""


def overview(data, user=None, token="", offline=False, notice=""):
    step = data["steps"][0]
    t = data["topics"][step["id"]]
    heading = "Your training" if user else "Training overview"
    button = '<a class="btn" href="/practice">＋ Log or import practice</a>' if user else '<span class="badge">Sample learner</span>'
    note = f'<div class="notice">{escape(notice)}</div>' if notice else ""
    if not user and not offline:
        note += '<p>Explore fictional results below or <a href="/account">create a personal profile</a> to add your own history.</p>'
    graph_html = trend(t)
    legend = f"<small>Each dot marks a session. The green line marks {THRESHOLD}%.</small>" if t["n"] else ""
    content = f"""{note}<div class="row head"><h1>{heading}</h1>{button}</div>
    {metrics(data)}
    <section class="grid"><div class="card hero">{ART}<div class="eyebrow">Next practice · {step['phase']}</div>
    <h2>{t['name']}</h2><p><b>Rating {step['low']}–{step['high']}</b> · {step['link']}</p>
    <p>{t['reason'] if step['phase'] != 'Stretch' else step['rationale']}</p>
    <a href="#path" class="btn">View learning path →</a></div>
    <div class="card"><div class="row"><h2>Mastery trend</h2><span class="badge">{fmt(t['score'], '%')}</span></div>
    <p>{t['name']} · {len(t['history'])} recent sessions</p>{graph_html}
    {legend}</div></section>
    {path_view(data,token,bool(user))}{topics_view(data)}{impact_view(data['impact'])}{log_view(data,not offline)}"""
    return frame(content, user, token, offline)


def account_view(token):
    return frame(f"""<section class="card narrow stack"><div class="eyebrow">Personal training</div>
    <h1>Start your own path</h1><p>Create a profile or sign in. Sample results stay separate.</p>
    <form method="post" action="/account" class="stack">{csrf_field(token)}
    <label>Handle<input name="name" pattern="[A-Za-z0-9_]{{3,32}}" autocomplete="username" required></label>
    <label>Password · 10–128 characters<input type="password" name="password" minlength="10"
        maxlength="128" required></label>
    <div class="actions"><button name="action" value="register">Create profile</button>
    <button class="link" name="action" value="login">Sign in</button></div></form></section>""")


def practice_view(user, token, now, suggested):
    outcomes = options([(k, k.title()) for k in RESULTS])
    mistakes = options([(k, k.title()) for k in MISTAKES])
    ids = ", ".join(TOPICS)
    return frame(f"""<section class="narrow stack"><div class="card stack">
        <h1>Log a session</h1><p>Use one stable ID per problem. Record retries within the session.
        Include only finished practice and contests that have ended.</p>
        <form method="post" action="/record">{csrf_field(token)}
        <div class="fields"><label>Problem ID<input name="problem_id" placeholder="P-001" maxlength="64" required></label>
        <label>Primary concept<select name="topic">{topics_menu(suggested)}</select></label>
        <label>Difficulty<input type="number" name="difficulty" min="800" max="3500" value="{TOPICS[suggested][1]}" required></label>
        <label>Result<select name="result">{outcomes}</select></label>
        <label>Minutes spent<input type="number" name="minutes" min="1" max="1440" required></label>
        <label>Retries<input type="number" name="retries" min="0" max="1000" value="0" required></label>
        <label>Worked independently<select name="independent"><option value="1">Yes</option><option value="0">No</option></select></label>
        <label>Main issue<select name="mistake">{mistakes}</select></label>
        <label>Source<select name="source"><option value="practice">Practice</option><option value="contest">Completed contest</option></select></label>
        <label>Session end<input name="ended_at" value="{stamp(now)}" required></label>
        <label>Contest end · contests only<input name="contest_end" placeholder="2026-01-01T14:00:00Z"></label></div>
        <button class="space">Save and update path</button></form></div>
        <div id="import" class="card stack"><h2>Import history</h2>
        <p>Paste the header and up to 2,000 sessions. Times accept UTC or an explicit offset.
        For repeat imports, identical problem IDs and finish times are skipped if all values agree.</p>
        <div class="actions"><a href="/template.csv">CSV template ↓</a><a href="/example.csv">Example results ↓</a></div>
        <details><summary>Accepted topic IDs</summary><code>{ids}</code></details>
        <form method="post" action="/import" class="stack">{csrf_field(token)}
        <label>CSV text<textarea name="csv" rows="7" placeholder="{','.join(COLUMNS)}" required></textarea></label>
        <button>Import sessions</button></form></div></section>""", user, token)


COOKIE = "__Host-trail" if SECURE else "trail"


def set_cookie(value, lifetime=SESSION_SECONDS):
    policy = f"{COOKIE}={value}; Max-Age={lifetime}; Path=/; HttpOnly; SameSite=Strict"
    return ("Set-Cookie", policy + ("; Secure" if SECURE else ""))


def response(start, body="", status="200 OK", headers=(), mime="text/html; charset=utf-8"):
    raw = body.encode("utf-8")
    start(status, [("Content-Type", mime), ("Content-Length", str(len(raw))),
                   ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"),
                   ("Referrer-Policy", "no-referrer"),
                   ("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; "
                    "form-action 'self'; frame-ancestors 'none'; base-uri 'none'"), *headers])
    return [raw]


def redirect(start, location="/", *headers):
    return response(start, status="303 See Other", headers=[("Location", location), *headers])


def parse_form(env, token):
    if env.get("CONTENT_TYPE", "").split(";")[0] != "application/x-www-form-urlencoded":
        raise InputError("Send form-encoded data.")
    try:
        length = int(env.get("CONTENT_LENGTH") or 0)
    except ValueError:
        raise InputError("Invalid content length.") from None
    if not 0 < length <= 1_000_000:
        raise InputError("The form is empty or exceeds 1 MB.")
    try:
        raw = env["wsgi.input"].read(length).decode()
        values = parse_qs(raw, keep_blank_values=True, max_num_fields=20, errors="strict")
    except ValueError:
        raise InputError("Invalid form encoding.") from None
    if any(len(v) != 1 for v in values.values()):
        raise InputError("Repeated fields are not allowed.")
    form = {k: v[0] for k, v in values.items()}
    if not hmac.compare_digest(form.pop("csrf", "").encode(), token_hash(token).encode()):
        raise InputError("This form expired. Return to the dashboard and try again.")
    return form


def respond(env, start, db, now):
    path, method = env["PATH_INFO"], env["REQUEST_METHOD"]
    cookies = SimpleCookie()
    try:
        cookies.load(env.get("HTTP_COOKIE", ""))
    except CookieError:
        pass
    token = cookies[COOKIE].value if COOKIE in cookies else ""
    if not re.fullmatch(r"[a-f0-9]{64}", token):
        token = secrets.token_hex(32)
    csrf = token_hash(token)
    user = db.execute("""SELECT users.* FROM sessions JOIN users ON sessions.uid=users.id
                         WHERE sessions.token=? AND sessions.expires>?""",
                      (csrf, int(time.time()))).fetchone()
    if method == "GET":
        if path == "/account":
            if user:
                return redirect(start)
            return response(start, account_view(csrf), headers=[set_cookie(token, 1800)])
        if path == "/practice" and not user:
            return redirect(start, "/account")
        if path in ("/template.csv", "/example.csv", "/export.csv"):
            if path == "/template.csv":
                rows = []
            elif user and path == "/export.csv":
                rows = records_for(db, user["id"])
            else:
                rows = demo(now.replace(hour=0, minute=0, second=0))[0]
            return response(start, write_csv(rows), mime="text/csv; charset=utf-8",
                            headers=[("Content-Disposition", f'attachment; filename="{path[1:]}"')])
        if path in ("/", "/practice"):
            if user:
                data = dashboard(records_for(db, user["id"]), user["goal"], user["started"])
            else:
                records, baseline = demo(now.replace(hour=0, minute=0, second=0))
                data = dashboard(records, "sliding_window", baseline)
            if path == "/practice":
                return response(start, practice_view(user, csrf, now, data["steps"][0]["id"]))
            message = ""
            match = re.fullmatch(r"added=(\d{1,4})&skipped=(\d{1,4})", env.get("QUERY_STRING", ""))
            if user and match:
                message = f"Added {match[1]} sessions. Skipped {match[2]} identical rows."
            return response(start, overview(data, user, csrf, notice=message))
    elif method == "POST":
        form = parse_form(env, token)
        if path == "/account" and not user:
            new_token = authenticate(db, form, now)
            return redirect(start, "/", set_cookie(new_token))
        if not user:
            return redirect(start, "/account")
        uid = user["id"]
        if path == "/logout":
            with db:
                db.execute("DELETE FROM sessions WHERE token=?", (csrf,))
            return redirect(start, "/", set_cookie("", 0))
        if path == "/goal":
            goal = form.get("goal")
            if goal not in TOPICS:
                raise InputError("Invalid learning goal.")
            if goal != user["goal"]:
                with db:
                    db.execute("UPDATE users SET goal=?, started=? WHERE id=?", (goal, stamp(now), uid))
            return redirect(start, "/#path")
        if path in ("/record", "/import"):
            rows = [checked(form, now)] if path == "/record" else read_csv(form.get("csv", ""), now)
            added = insert_rows(db, uid, rows)
            return redirect(start, f"/?added={added}&skipped={len(rows)-added}")
    return response(start, frame("<h1>Page not found</h1>", user, csrf), "404 Not Found")


def application(environ, start_response):
    """WSGI entry point for the development server and Waitress."""
    try:
        with closing(connect()) as db:
            if environ["PATH_INFO"] == "/health":
                db.execute("SELECT 1")
                return response(start_response, "ok", mime="text/plain")
            return respond(environ, start_response, db, utcnow())
    except InputError as exc:
        error = f'<section class="card narrow"><h2>Check the form</h2><p>{escape(str(exc))}</p><p>Go back to correct the form, or <a href="/">return home</a>.</p></section>'
        return response(start_response, frame(error), "400 Bad Request")


def self_test():
    """Run with python3 app.py --test. Uses a disposable database and no network."""
    import tempfile
    import unittest
    from urllib.parse import urlencode
    from wsgiref.util import setup_testing_defaults

    global DB
    now = datetime(2026, 1, 30, 12, 0, tzinfo=UTC)
    fixture, baseline = demo(now)

    def example(index, key="arrays", **updates):
        values = [f"p{index}", key, TOPICS[key][1], "solved", 10, 0, 1, "none",
                  "practice", stamp(now - timedelta(minutes=70 - index)), ""]
        r = dict(zip(COLUMNS, values))
        r.update(updates)
        return checked({k: str(v) for k, v in r.items()}, now)

    def request(path="/", cookie="", form=None):
        env, res = {}, {}
        setup_testing_defaults(env)
        env.update(PATH_INFO=path, HTTP_COOKIE=cookie)
        if form is not None:
            payload = urlencode(form).encode()
            env.update(REQUEST_METHOD="POST", CONTENT_TYPE="application/x-www-form-urlencoded",
                       CONTENT_LENGTH=str(len(payload)))
            env["wsgi.input"] = io.BytesIO(payload)

        def start(status, headers):
            res.update(status=int(status.split()[0]), headers=dict(headers))

        res["body"] = b"".join(application(env, start)).decode()
        res["cookie"] = res["headers"].get("Set-Cookie", "").split(";")[0]
        return res

    class Tests(unittest.TestCase):
        def test_graph(self):
            for key in TOPICS:
                path = ancestors(key)
                self.assertEqual(len(set(path)), len(path))
                for child in path:
                    for parent in TOPICS[child][2]:
                        self.assertLess(path.index(parent), path.index(child))
            with self.assertRaises(ValueError):
                ancestors("a", {"a": ("A", 800, ["a"], "")})

        def test_cold_start(self):
            data = dashboard([], "tree_dp", baseline)
            self.assertIsNone(data["summary"]["rate"])
            self.assertEqual(data["steps"][0]["id"], "arrays")
            self.assertIn("No performance data", overview(data))

        def test_deduplication_and_independence(self):
            rows = [example(i, problem_id="same") for i in range(10)]
            self.assertEqual(estimate(rows, 800)[1], 1)
            self.assertFalse(profile("arrays", rows)["mastered"])
            self.assertFalse(profile("arrays", [example(i, independent=0) for i in range(10)])["mastered"])

        def test_adaptation(self):
            rows = [example(i) for i in range(3)]
            self.assertEqual(dashboard(rows, "sorting", baseline)["steps"][0]["id"], "sorting")
            self.assertEqual(dashboard(rows, "arrays", baseline)["steps"][0]["phase"], "Stretch")
            rows.append(example(4, result="failed"))
            self.assertEqual(dashboard(rows, "sorting", baseline)["steps"][0]["id"], "arrays")

        def test_evidence(self):
            full = quality(example(1), 800)
            for args in (dict(retries=3), dict(minutes=90), dict(independent=0), dict(result="abandoned")):
                self.assertLess(quality(example(1, **args), 800), full)
            self.assertLess(quality(example(1), 1100), full)
            self.assertEqual(summary([example(1, result="abandoned")])["abandonment"], 100)

        def test_contest_gate(self):
            for bad in (dict(source="contest"), dict(source="contest", contest_end="2026-02-01T12:30:00Z"),
                        dict(ended_at="2026-05-20T12:30:00Z"), dict(ended_at="2026-01-01T12:30:00"),
                        dict(source="contest", contest_end="2026-01-01T12:30:00Z"),
                        dict(mistake="answer"), dict(difficulty=799), dict(problem_id="=NOW()")):
                with self.assertRaises(InputError):
                    example(1, **bad)
            self.assertEqual(example(1, source="contest", contest_end=stamp(now))["source"], "contest")

        def test_impact(self):
            rows = [example(1, result="failed"), example(3), example(4, difficulty=1500),
                    example(5, "sorting"), example(6, problem_id="p1")]
            match = comparison(rows, example(2)["ended_at"], ["arrays"])
            self.assertEqual(match["pairs"], 1)
            self.assertEqual((match["before"]["rate"], match["after"]["rate"]), (0, 100))

        def test_demo(self):
            data = dashboard(fixture, "sliding_window", baseline)
            self.assertEqual(data["summary"]["n"], 63)
            self.assertEqual(data["summary"]["solved"], 43)
            self.assertEqual(data["impact"]["pairs"], 14)
            self.assertEqual([s["id"] for s in data["steps"]], ["two_pointers", "hashing", "sliding_window"])
            self.assertIn("Offline demo", overview(data, offline=True))

        def test_csv(self):
            self.assertEqual(read_csv(write_csv(fixture), now), fixture)
            with self.assertRaises(InputError):
                read_csv(write_csv(fixture) + "bad,row\n", now)

        def test_http_and_storage(self):
            self.assertEqual(request("/health")["body"], "ok")
            self.assertIn("Sample learner", request()["body"])
            guest = request("/account")["cookie"]
            credentials = dict(name="learner", password="test-pass-12345", action="register")
            self.assertEqual(request("/account", guest, credentials)["status"], 400)
            credentials["csrf"] = token_hash(guest.split("=")[1])
            login = request("/account", guest, credentials)
            self.assertEqual(login["status"], 303)
            cookie = login["cookie"]
            csrf = token_hash(cookie.split("=")[1])
            self.assertIn("Your training", request("/", cookie)["body"])
            self.assertIn("Log a session", request("/practice", cookie)["body"])
            for expected in (1, 0):
                result = request("/record", cookie, dict(csrf=csrf, **example(1)))
                self.assertIn("added=" + str(expected), result["headers"]["Location"])
            conflict = write_csv([example(2), example(1, minutes=60)])
            self.assertEqual(request("/import", cookie, dict(csv=conflict, csrf=csrf))["status"], 400)
            exported = request("/export.csv", cookie)["body"]
            self.assertEqual(read_csv(exported, now), [example(1)])
            self.assertEqual(request("/goal", cookie, dict(goal="trees", csrf=csrf))["status"], 303)
            self.assertIn("Goal · Trees", request("/", cookie)["body"])
            other = request("/account", guest, dict(credentials, name="other"))["cookie"]
            self.assertEqual(request("/export.csv", other)["body"], write_csv([]))
            request("/logout", cookie, dict(csrf=csrf))
            self.assertEqual(request("/practice", cookie)["status"], 303)
            again = request("/account", guest, dict(credentials, action="login"))["cookie"]
            self.assertEqual(request("/export.csv", again)["body"], exported)

    old = DB
    try:
        with tempfile.TemporaryDirectory() as folder:
            DB = Path(folder) / "test.db"
            result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    finally:
        DB = old
    return 0 if result.wasSuccessful() else 1


DOCKERFILE = """FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TRAIL_DB=/data/training.sqlite3 PORT=8000
WORKDIR /app
RUN useradd -u 10001 -m trainer && mkdir /data && chown trainer:trainer /data
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY app.py .
USER trainer
RUN python app.py --test
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ['PORT']+'/health',timeout=3)"
CMD ["python", "app.py", "--serve"]
"""


README = """# AlgoTrail

Use Python 3.11 or newer. From this folder, run these commands.

    python3 app.py --test
    python3 app.py

Open http://127.0.0.1:8000 for an interactive dashboard. Press Ctrl+C to stop.
Open preview.html directly for the offline demo. The demo contains fictional data.
Create a profile for your own results. Use Log or import practice to paste CSV
with the exact header from template.csv. Use example.csv to try the format in a
throwaway account. Select Change goal on the map to set a new comparison date.

Inputs
------

Use a stable problem_id and one primary topic ID per session. Use a rating from
800 to 3500. A result is solved, failed or abandoned. Minutes represent total
session duration, and retries exclude the initial attempt. independent is 1 for
unaided work and 0 otherwise. Use none, concept, implementation, complexity or
time for mistake. Set source to practice or contest. Both ended_at and contest_end
use ISO dates with a timezone, for example 2026-01-03T18:45:00+05:30. Leave
contest_end empty for practice. Contest timestamps are supplied by the learner.
No code, hints or live contest feeds are used.

Topic IDs
---------

""" + ", ".join(TOPICS) + """

Scoring
-------

Each topic uses the latest session per problem among the 20 most recent distinct
problems. Older observations receive 0.9 times the next newer weight. The score
uses (1 + weighted credit) / (2 + total weight). Failures and abandonment earn
zero credit. Help, excess time, retries and below-reference ratings reduce it.
A 70 percent score and three independent solves at or above the reference
rating mark mastery. The ratings and thresholds are estimates.
Before and after figures compare first encounters matched by topic and rating
band across the current goal and its prerequisites. This is descriptive evidence.

Docker
------

    docker build -t algotrail .
    docker run --rm -p 127.0.0.1:8000:8000 -v algotrail-data:/data algotrail

Use a single instance and a persistent volume writable by UID 10001. For a
public deployment terminate HTTPS at a reverse proxy, set SECURE_COOKIE=1,
rate-limit account endpoints, and back up the SQLite data. The probe is /health.
Set PORT to change the listening port and TRAIL_DB to change the database path.
"""


def setup_files():
    import zipfile
    examples, start = demo(utcnow().replace(hour=0, minute=0, second=0))
    files = {
        "README.md": README,
        "Dockerfile": DOCKERFILE,
        "requirements.txt": "waitress==3.0.2\n",
        ".dockerignore": "*\n!app.py\n!requirements.txt\n!Dockerfile\n",
        ".gitignore": ("data/\n.venv/\n__pycache__/\n*.py[cod]\n.env\n.env.*\n"
                       "*.sqlite*\n*.db\n*.db-*\nAlgoTrail.zip\n"),
        "example.csv": write_csv(examples),
        "template.csv": write_csv([]),
        "preview.html": overview(dashboard(examples, "sliding_window", start), offline=True),
    }
    for name, content in files.items():
        try:
            with open(name, "x", encoding="utf-8", newline="") as out:
                out.write(content)
            print("Created", name)
        except FileExistsError:
            print("Kept existing", name)
    # Bundle only the source and generated examples, never local data or credentials.
    try:
        with zipfile.ZipFile("AlgoTrail.zip", "x", zipfile.ZIP_DEFLATED) as package:
            package.write(Path(__file__).resolve(), "AlgoTrail/app.py")
            for name, content in files.items():
                package.writestr("AlgoTrail/" + name, content)
        print("Created AlgoTrail.zip")
    except FileExistsError:
        print("Kept existing AlgoTrail.zip")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="AlgoTrail adaptive practice trainer")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--test", action="store_true", help="Run offline tests")
    modes.add_argument("--setup", action="store_true", help="Create Docker files, preview and sample CSVs")
    modes.add_argument("--serve", action="store_true", help="Serve with Waitress on all interfaces")
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", "8000")))
    args = parser.parse_args()
    if args.test:
        return self_test()
    if args.setup:
        setup_files()
        return 0
    if args.serve:
        from waitress import serve
        serve(application, host="0.0.0.0", port=args.port, threads=4, max_request_body_size=1_000_000)
    else:
        with make_server("127.0.0.1", args.port, application) as httpd:
            print(f"Open http://127.0.0.1:{args.port}  (Ctrl+C to stop)")
            httpd.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
