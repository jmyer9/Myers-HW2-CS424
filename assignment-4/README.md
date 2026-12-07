**Assignment 4 Report**

**How to run it**

The interface is plain HTML and JavaScript with d3 included in the folder, so there's nothing to install for it. From the assignment-4 folder run `python -m http.server 8000` and open `http://localhost:8000/app/index.html`. It needs to be served instead of opened as a file, because it loads data.js and d3 from the folder.

The scripts need Python 3 with pandas and numpy (`pip install pandas numpy`), and the screenshot script also needs Playwright (`pip install playwright` then `playwright install chromium`). All of them run from the assignment-4 folder.

`python scripts/build_data.py` rebuilds app/data.js from the cleaned CSVs in data/. Those are copies of HW2/data/processed, which came out of the HW2 prepare.py script, so the whole chain goes back to the raw HW1 sheets.
`python scripts/findings.py` reproduces every number in Task 2 and writes figures/findings_numbers.txt.
`python scripts/screenshots.py` opens the interface with each preset, saves the screenshots in figures/, and saves the Group 1 vs Group 2 text from the interface into figures/preset_comparisons.txt, so the comparison numbers below are exactly what the interface shows.

Every finding below has a preset in the Preset menu at the top of the interface (or `index.html?preset=N` in the URL), so anyone can open the same view I used.

**Task 1: Final visual analytics interface**

![final interface](figures/final_overview.png)

The interface has four views that all read from the same state, which is the vehicle type, passes vs unique groups, and two groups of sessions.

The session grid is the overview, same layout as HW2 and HW3, with time slots as columns, location and weekday/weekend as rows, and one bar per session. This is also where you make selections. Clicking a bar puts that session in the active group, and clicking a row label or a time slot puts that whole row or column in it. There's a switch at the top for whether clicks go to Group 1 or Group 2.

The group comparison is new. It shows both groups side by side, with every session as a dot, the per-session average as a tick, and an interval for how much that average would move if you resampled the sessions. Under it there's a sentence that says which group is higher per session and whether the sessions can actually tell them apart.

The usage bars are the location chart from HW2 for Q2 and Q3, showing where pedestrians walk, where bikes and scooters ride, and why cars are there. Now the top two rows are Group 1 and Group 2, and the bottom three are each location for reference. The car panel also counts the U-turns.

The street strips are the detail view from HW2. They replay each selected session minute by minute, with the chosen vehicle type in color and everything else in grey, and repeat laps drawn hollow.

The coordination is that the two groups you build in the grid drive the comparison, the usage bars and the strips all at once. The vehicle and count switches change the grid, the comparison and the strips. Hovering a bar in the grid highlights that session's strip. The analytical interactions are selection (bars, rows, columns), filtering by vehicle type, the passes vs unique switch, comparison between two groups, details on demand on every bar, dot and square, and the presets.

The new capability beyond Assignment 3 is two-group comparison. In HW3 there was one selection, and clicking a new row replaced it. Now there are two groups that stay selected, a comparison panel built for them, and the bootstrap interval that shows whether a difference is bigger than what the sessions can support. The other views follow the two groups too, which is what makes the usage bars useful for Q2 and Q3 now, since you can put any set of sessions next to each location.

The interface changed in five places because of the Assignment 3 results.

First, repeat laps are drawn on the bar instead of hidden behind a switch. In HW3 two people answered T1 with the unique count instead of the number of laps (P06 typed 6 for S16, P07 typed 5 for S17), one on each version, the people who used the Count switch took almost twice as long on T1 as the people who just hovered (a median of 26.5 s vs 14.0 s), and P04 said they flipped it because they "just wanted to see the two numbers next to each other." So now each bar is solid for unique groups with a hollow piece on top for repeat laps, the label says "6+3" instead of 9, and the tooltip says it in words, "6 rider groups, 3 repeat laps (9 passes)". The passes/unique switch is still there, but you don't need it to read the laps anymore.

![before: HW3 interactive](figures/evolution/hw3_interactive.png)

![after: final grid](figures/after_grid.png)

Second, comparisons use two groups that both stay on screen. In HW3, all 5 people who used the interactive version for T2b clicked the 3 pm column, read the number, then clicked 9 pm, which replaced the selection, so they had to remember the first number. Every T2 question was this group vs that group, so now the interface is built around exactly that.

![after: comparison panel](figures/after_compare.png)

Third, the vehicle type defaults to one type instead of "Both." P07's wrong answer on interactive T2a came from reading the minibike line of a two-line selection box when the question was about e-scooters. Now only one vehicle type is ever shown, and the comparison panel says which one at the top.

Fourth, every row and column has its per-session average printed on the edge of the grid. All 4 static mistakes on T2 in HW3 came from comparing totals or running out of time adding up 9 sessions, and P10 asked for exactly this afterwards. The averages are there whether or not you select anything.

Fifth, empty cells say "0 sessions" instead of "no data", since P05 wasn't sure whether the hatched cells counted as sessions.

**Task 2: Findings**

All the numbers here come from scripts/findings.py (figures/findings_numbers.txt) and from the comparison panel (figures/preset_comparisons.txt). For every comparison I use per session numbers, since A has 13 sessions and B and C have 4 and 3.

**Finding 1: The minibikes are a closed-street, evening and weekend thing, and they're a different thing from the motorcycles.**

The question was my main one since Assignment 1, when and where do small motorized vehicles use the closed road. My original guess from the balcony was that the closure is basically taken over by minibikes and mopeds, and the pilot had zero, so I wanted to know if they really show up and when.

To check, I set the vehicle to minibike/moped/motorcycle and used presets 1 and 2, which compare the A weekday daytime sessions (8 am and 3 pm) against the A weekday evening sessions (6:30 and 9 pm), and then all A weekend sessions against all A weekday sessions. Then I switched to Minibike only and Motorcycle only and used preset 3, which compares A against B and C together, and I looked at the strips and hovered the squares to read my notes.

Inside the closure, weekday daytime averaged 0.5 per session (0, 1, 0, 1 over 4 sessions) and weekday evenings averaged 4.0 (1, 5, 6). The comparison panel puts the difference at 3.5 per session with a 90% interval of 1.6 to 5.4, and Group 1 came out higher in 0% of resamples. All A weekends averaged 5.7 per session against 2.0 for all A weekdays, a difference of 3.7 with a 90% interval of 1.0 to 6.3. The pattern holds with laps removed too. Weekend evenings at A are 7.0 passes but 5.3 unique groups per session, so the laps make the numbers bigger, but they don't create the pattern. 48 of the 54 passes were at A. 1 was at C, and that was a motorcycle at 8 am.

![F1 weekday daytime vs evening](figures/f1_weekday_day_vs_evening.png)

The part I didn't expect came from switching between Minibike only and Motorcycle only. They're two completely different behaviors. All 14 motorcycle passes were marked as through traffic, 8 of them have a "cut through closure" note, and none had kids. Of the 36 minibike passes, 29 were marked unclear purpose (riding around, not going anywhere), 19 had kids in the group, and all 9 repeat laps in the whole dataset are minibikes. With Minibike only, A averages 2.6 per session vs 0.3 for B and C together (preset 3, 90% interval of the difference 1.0 to 3.8). So the motorcycles use the closure as a shortcut, and the minibikes use it as a place to ride. That second thing is the one I meant when I started this project, and it only shows up inside the closure, mostly on weekends and evenings.

![F1 minibikes A vs rest](figures/f1_minibike_A_vs_rest.png)

What this suggests is that the closed road gets used as space, not just as a route, once the crews go home. The uncertainty is mostly about sampling. Each time slot at A only has 1 to 4 sessions, so the evening number really depends on S03 and S18. B and C have no evening sessions at all, so I can't say minibikes don't ride outside the closure at night, just that I never saw them during the day there. "Unclear" purpose is my own call from the balcony, and the kids/no kids split is a guess from a distance. There's also an alternative explanation, that it's the same few kids every time, and the data can't rule that out across sessions, since I only tracked laps within one session.

**Finding 2: Cars still come up to the barrier, but most of them aren't going through.**

The question was Q2, whether the car traffic on the closed road is through traffic or local. To check, I set the vehicle to Car/van and used preset 4 (B vs A), then looked at the car panel in the usage bars, where the bottom rows show each location, and hovered the cars in the B strips to read the U-turn notes.

The volume of cars is about the same at the barrier and inside the closure, 11.8 per session at B and 12.0 at A. The comparison panel says these sessions can't tell them apart at all (interval -4.4 to 3.6). C, outside the closure, has about twice as many (23.3 per session). What's different is why the cars are there. At C 79% are through traffic, inside the closure at A it's 58% (51% without the pilot, which I recorded before I had the purpose rules), and at the barrier it's 23%, with 43% unclear and 34% stopping or parking. All 8 U-turns in the dataset are at B, in all 4 of the B sessions. Resampling the sessions gives a 90% range of 17% to 33% through at B, compared to 47% to 69% at A and 75% to 82% at C, so the ranges don't overlap.

![F2 cars barrier vs A](figures/f2_cars_barrier_vs_A.png)

The one B session with a high through share is S07 (50%), and my session notes say the barricades had been pushed onto the parkway overnight, so the road was actually open that morning. That's the closest thing I have to a check that the barrier itself is what turns cars around. The other three B sessions, with the barrier up, are 13% to 27%. So the closure doesn't stop cars from coming, it stops them from getting through, and a lot of what's left at the barrier is people driving up, figuring out it's closed, and turning around or parking. The limits are that B only has 4 sessions and S07 is a single session, the "unclear" category is big at B and some of those might really be through traffic I couldn't follow past the barrier, and through vs local is something I judged from one spot, so a car that parks a block later still looks like through traffic to me.

**Finding 3: People walk in the street on the closed road, the same amount at the barrier as inside, and never outside.**

The question was Q3, whether people use the roadway itself more inside the closure. I set the vehicle to Pedestrian and used preset 5 (A and B together vs C), then looked at the pedestrian panel in the usage bars for each location, and opened single sessions to see if one weird session was driving it.

The number of pedestrians is basically the same, 23.3 per session on the closed road vs 22.0 at C, and the comparison panel can't tell them apart. But where they walk is totally different. 29% of pedestrians at A and 32% at B were in the roadway or partly in it, and 0 of 66 at C were. That holds up session by session. All 13 A sessions and all 4 B sessions have at least some people in the street, and all 3 C sessions have none. The A sessions range from 3% (the pilot) to 50% (S12, the CPS no-school day), and the barrier ends up looking like A, not like C.

![F3 pedestrians](figures/f3_peds_closed_vs_outside.png)

My interpretation is that once cars thin out and the sidewalk keeps getting torn up in front of my place, people just walk in the street. This finding is about the same number of people choosing a different space, not more people. The biggest alternative explanation is that C is a normal street with twice the cars, so walking in the street there is dangerous, which means the comparison is "closed road vs busy road" more than "closure vs no closure." I can't separate those with my data. C is also only 3 sessions, all daytime, and "both" covers someone who stepped off the curb for a few feet, so the 29% is a ceiling on how much people really walk in the road.

**What the data couldn't answer: does construction itself keep the small vehicles away?**

Back in Assignment 1 I thought this was one of my main questions (Q4). It looks like it does, since sessions with the crew working averaged 0.25 minibike/moped/motorcycle passes and sessions without averaged 3.3. Preset 6 compares the 4 crew sessions to the other weekday daytime sessions instead of to everything, and the difference shrinks to -0.4 with an interval of -1.0 to 0.2 that crosses 0. All 4 crew sessions are weekday daytime (8 am or 3 pm), which is also exactly when Finding 1 says minibikes don't come out anyway, and there are only 3 weekday daytime sessions without a crew to compare against (S02 and S04 at C, S19 at A). So the effect of construction and the effect of time of day are completely tangled together in my data. To actually answer it I would have needed sessions with the crew working on a weekend or in the evening, which never happens, or sessions on weekday afternoons with no crew at A, which I only got once (S19, when it was raining and the machines were parked). The honest answer is that the data can't tell.

![unresolved](figures/unresolved_crew.png)

The other question I couldn't answer was east vs west balance (Q5), which I dropped in Assignment 2 because the unknown directions were bigger than the difference. Nothing in this interface changes that.

**Task 3: How the project evolved**

Questions and data. I started with six questions and the assumption that the closed road gets taken over by weird vehicles. The pilot (zero mopeds or minibikes at a 3 pm school pickup) is what made me add the 6:30 and 9 pm slots and weekends, and that's the only reason Finding 1 exists at all. In Assignment 2, cleaning the data changed the questions more than anything I planned. The 47 fake default values on empty minutes, the 9 repeat laps, and the 26 unknown directions made me split small motorized vehicles into gas and e-scooters, count passes and unique groups separately, and drop the direction question. The construction question went from a main question to context because every crew session was weekday daytime, and this assignment confirmed it can't be answered with this data. The biggest limitation from the beginning was uneven sampling (13 sessions at A, 4 at B, 3 at C, and nothing after 6:30 at B or C) because I wasn't going to stand on a dark corner alone writing stuff down. That one decision is behind the per-session numbers, the session counts in the margins, and the bootstrap in this final version.

Visualization design. In Assignment 1 I had two sketches, the street strip and the heatmap.

![HW1 street strip sketch](figures/evolution/hw1_sketch_street_strip.jpg)

![HW1 heatmap sketch](figures/evolution/hw1_sketch_heatmap.jpg)

In Assignment 2 the street strip was unreadable with real data, so it became the detail view for selected sessions only, and the heatmap lost its shading and turned into the session grid, where each session is its own bar so you can't hide how few sessions a cell is based on.

![HW2 session grid alternative](figures/evolution/hw2_alt_session_grid.png)

![HW2 final page](figures/evolution/hw2_final.png)

Assignment 3 cut it back down to just the grid to test whether interaction helped at all. The final version puts the grid, the strips and the location bars back together, but now they're organized around comparing two groups instead of one selection, which is what every one of my questions turned out to be.

Evaluation. The most important thing Assignment 3 told me is that interaction helped a lot for comparing groups of sessions per session (median 32.6 s vs 64.1 s, 9/10 vs 6/10 correct) and didn't help for reading one session (a few seconds slower). That's why the final interface doubles down on comparison, with two groups, a comparison panel and averages in the margins, and puts the lap information directly on the bars instead of behind a toggle. The five changes are listed in Task 1. It also showed me that people with a vis class did fine with the static version, so the printed averages are there for everyone else.

![HW3 results](figures/evolution/hw3_results_time.png)

Findings. The minibike vs motorcycle split was the biggest surprise. I'd been lumping them together as "gas small vehicles" since Assignment 2, and it was only by switching vehicle types in the final interface that I saw one group is entirely through traffic and the other is basically never going anywhere. The barrier also kept surprising me. I picked B as a middle point between inside and outside, but for pedestrians it looks exactly like inside, and for cars it looks like neither. And the construction question went from "probably yes" in Assignment 1 to "it looks like yes but that's time of day" in Assignment 2, to "this data can't say" now.

**Task 4: Development process and contributions**

The full log of what I did and in what order is in [devlog.md](devlog.md). These are the two problems that took the most work.

Challenge 1: linking hover between the grid and the strips without redrawing everything. Every view in this interface redraws from scratch when the state changes, since renderAll() removes the SVG contents and draws them again, which keeps the views from getting out of sync. The problem is hover. If hovering a bar called renderAll(), the bar under the mouse would get deleted and redrawn on every mouse move, which fires mouseleave on the old element, and the strips view alone is hundreds of rects, so it would redraw the whole page constantly. I considered drawing the strips once and only hiding or showing them, but the strips also change with vehicle type and passes/unique, so they still need to redraw sometimes. What I did was split the hover state from the selection state. Hover only changes a CSS class through a small function, and both the grid bars and the strips carry the session ID as a data attribute so they can find each other. My first version still had a bug where the grid highlight never showed up. The class only got set when the grid was drawn, and then the hover function, which runs on every mouse move, cleared it on every bar, including the one being hovered.

```js
// first version: wiped the highlight on every bar, including the one being hovered
d3.selectAll("#grid .sess").classed("hovered", false);
// fixed: each bar has data-sid, so the hover function can match it
d3.selectAll("#grid .sess").classed("hovered", function () { return this.dataset.sid === state.hover; });
```

What I learned is that "what's selected" and "what's under the mouse" need to be handled differently. Selection is real state that everything redraws from, and hover is just styling on top of it.

Challenge 2: a comparison that's honest when the groups only have a few sessions. The point of the comparison panel is my uneven sampling, so the hard part was showing uncertainty in a way that doesn't lie when a group has 1 to 3 sessions, which is most of my grid. I went with bootstrapping over sessions (resample each group's sessions with replacement, take the per-session average, repeat 2000 times) because it doesn't assume the counts follow any distribution, and my counts are really clumpy, since minibikes come in groups of 2 to 5. I also thought about a Poisson interval, but it assumes vehicles show up one at a time and independently, and with groups of riders it would make the intervals way too narrow. There were two problems. First, the panel redraws on every state change, so with Math.random() the interval would change a little every time you flipped Count back and forth, which looks like the data changed. I use a small seeded random generator (mulberry32), seeded from the group contents, so the same selection always gives the same interval. Second, with 1 session there's nothing to resample, and the interval is zero width, which looks like perfect certainty when it's actually the opposite. With 2 sessions it's barely better. There isn't really a fix for that inside a bootstrap, so the panel prints a warning whenever a group has fewer than 3 sessions, and I call it out in the findings. The limitation is still there, since a group with 3 sessions still gets an interval that's probably too narrow. What I learned is that the uncertainty method has its own sample size problem, and it fails exactly where my data is thinnest.

A smaller one: in the first version of the comparison panel, sessions with the same value were stacked straight up, and two stacked circles at 0 and 1 looked like the number 8 in the screenshot. Now they sit side by side. And to make sure the numbers in this README match the interface exactly, instead of computing them a second time in Python and hoping they agree, the screenshot script reads the comparison text right off the page into figures/preset_comparisons.txt.

Contributions. I'm the only person in my group, same as Assignments 1 to 3, so I did everything: data collection (HW1), cleaning (HW2 prepare.py), every visualization, the study (HW3), and this interface and report.


**Extra credit: interactive bootstrap comparison**

The comparison panel is an interactive analytics feature tied directly to the problem that's been in every assignment, which is whether a difference between groups of sessions is real or just how few sessions I have. You can change the interval level (80% to 99%) and the number of resamples, and it shows the full distribution of resampled differences with 0 marked, plus the share of resamples where Group 1 came out higher.

The example where it actually changed my conclusion is construction. The raw averages make it look like crews cut small vehicles from 3.3 per session to 0.25. Once preset 6 compares crew sessions against other weekday daytime sessions, the bootstrap interval is -1.0 to 0.2, and it crosses 0, which is why that question ended up in "couldn't answer" instead of being a finding. The opposite example is preset 1, where 4 vs 3 sessions sounds like too few to say anything, but every resample has the evening higher, so I was comfortable calling Finding 1 a finding.

The limitations are real. Bootstrapping 3 or 4 sessions underestimates how much a new session could vary, and 1 or 2 sessions basically doesn't work, which is why the panel warns about it. It treats sessions as independent, but the same kids probably ride on different days, so they aren't. It only compares per-session averages, not shares like through traffic or roadway use (I did those in findings.py instead), and it can't fix confounding. Preset 6 still compares weekday daytime to weekday daytime, but only 3 sessions, at mostly a different location. It shows when the data can't support a difference, not why there is one.
