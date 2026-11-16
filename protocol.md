**Evaluation protocol**

This is everything needed to run the study again the same way I did. It was fixed before P01 and not changed after.

**Setup**

Same laptop for every participant (mine, 14 inch screen at 1440 wide), Chrome full screen, mouse instead of trackpad, sitting at my desk. From the HW3 folder run `python -m http.server 8000` and open `http://localhost:8000/study/study.html?pid=P01` (change the ID for each person). Pilots use `?pid=PILOT1` and `?pid=PILOT2`. The study page shows the questions, loads the right version of the chart in a frame, times every question, scores it, and at the end gives a CSV to download.

**Participants**

At least 10 people who are not in my group (I'm solo, so anyone but me). Before starting I write down, in data/participants.csv, their ID, whether they've taken a visualization class, and roughly how often they read charts (rarely / sometimes / often). No names go in any file.

**Conditions**

Static: viz/static.html. The session grid three times side by side: minibike/moped/motorcycle passes, the same vehicles as unique groups (repeat laps removed), and e-scooter riders. Nothing is clickable.

Interactive: viz/interactive.html. One copy of the same grid with buttons to switch vehicle type (minibike/moped/motorcycle, e-scooter, both) and count (passes, unique groups), click to select bars, click a row label or a time slot label to select that whole row or column, a selection box that shows the total and per-session average of whatever is selected, and a hover tooltip.

Both use the same data file (viz/data.js), the same drawing code (viz/grid.js), the same colors, and the same fixed bar scale (0 to 12).

**Script I read to every participant**

"This is a study about two versions of a chart, not about you, so there are no wrong people, just wrong answers. The chart shows traffic I counted by hand on Division St while it was closed for construction. Each bar is one 15 minute session, and the number on top is how many vehicles of that type I saw. For each version you'll get one practice question and then two real ones. Read the question, click Start, and the chart shows up and the timer starts. Be as accurate as you can, and as fast as you can while still being accurate. You have 2 minutes per question. You can think out loud if you want but you don't have to. I can explain the controls during the practice question but not during the real ones."

Then for each part, the study page shows a one-paragraph description of that version, then the practice question. During the practice question I point out what each control does (interactive) or what each of the three panels is (static). After that I don't help.

**Questions and expected answers**

Practice (both versions, not scored): How many e-scooter riders were there in session S04? Answer 5.

T1, read the repeat-lap correction for one session.
T1a: In session S16, how many of the minibike / moped / motorcycle passes were repeat laps (the same riders coming back around), not new riders? Answer 3 (9 passes, 6 unique groups).
T1b: Same question for session S17. Answer 2 (7 passes, 5 unique groups).

T2, compare two groups of sessions per session, where the raw totals point the wrong way.
T2a: On weekdays only, which location had more e-scooter riders per session: location A or location C? Answer C. A weekday has 6 riders over 7 sessions (0.86 per session), C weekday has 5 over 2 (2.5 per session). A has the bigger total.
T2b: Across all locations and both weekdays and weekends, which time slot had more minibike / moped / motorcycle passes per session: 3 pm or 9 pm? Answer 9 pm. 3 pm has 17 passes over 9 sessions (1.9 per session), 9 pm has 11 over 2 (5.5 per session). 3 pm has the bigger total.

T2 choices are the two options plus "about the same".

**Order and counterbalancing**

Within a version the order is always practice, T1, T2. Between versions, four groups (also in study/schedule.js):

G1: static first, static gets variant a, interactive gets b. Participants P01, P05, P09.
G2: static first, static gets variant b, interactive gets a. Participants P03, P07.
G3: interactive first, static gets variant a, interactive gets b. Participants P04, P08.
G4: interactive first, static gets variant b, interactive gets a. Participants P02, P06, P10.

So 5 people start with each version, and each variant is answered with the static version by 5 people and with the interactive version by the other 5. P11 (G2) and P12 (G3) are spares if someone has to be dropped.

**Measurements**

Accuracy: 1 if the answer matches exactly, 0 otherwise. T1 is a whole number, T2 is multiple choice, so there's no partial credit.

Completion time: seconds from clicking Start (when the chart appears) to clicking Submit. Reading the question before Start is not timed.

Time limit: 120 seconds. If it runs out, the question is recorded as timed out, incorrect, and its time is 120 s.

Confidence: 1 (guessing) to 5 (completely sure), asked after every question.

Interactions (interactive only): number of clicks on controls, bars, row or column labels, plus the number of different bars hovered, logged automatically.

Observations: I sit to the side and write notes in data/observations.md (where they looked, what they said, if they missed a control, if they did math out loud or on their fingers).

A participant is dropped only if the session gets interrupted or the page breaks. Wrong answers and timeouts are kept.

**Data file**

data/results.csv, one row per participant and real question (4 rows each, practice not saved). Pilots are not in it.

participant_id: anonymous ID, P01 to P10.
group: G1 to G4, see above.
block: 1 if this version was used first, 2 if second.
condition: static or interactive.
task: T1 or T2.
variant: a or b.
question_id: T1a, T1b, T2a, T2b.
answer: what they entered (number for T1, A / C / 3pm / 9pm / same for T2), empty if timed out.
expected: correct answer.
correct: 1 or 0.
time_s: seconds, 2 decimals.
timed_out: 1 if they hit the 120 s limit.
confidence: 1 to 5.
n_clicks: clicks in the interactive version (0 for static).
n_hovers: number of bars hovered in the interactive version (0 for static).
interaction_log: every interaction in order, separated by |.
started_at: ISO timestamp of clicking Start.
