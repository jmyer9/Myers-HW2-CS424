**Task 1: Revisit your data and questions**

The first thing I did was go back through events.csv and sessions.csv line by line, and honestly there was more wrong with it than I thought when I turned in Assignment 1.

The biggest dumb one was the empty minutes. When nothing passed I logged a "none" row like I said I would, but my sheet had default values filled in, so all 47 of those rows got saved as direction unknown, path roadway, and purpose unclear. That means if you just calculate the share of people in the roadway or the share of cars that are "unclear" straight off the raw file, there are 47 fake rows in there pushing the numbers around. Those had to be blanked out.

The second thing was riders doing laps. In Assignment 1 I mentioned that I started recognizing the same people and bikes over and over, and it turns out that shows up directly in the data. There are 5 rows (9 vehicles) where my note says something like "same group as 18:39, riding laps". It is a real pass down the street, but it is not a new person. Since my main question is about minibikes, and 9 of the 36 minibike passes were the same kids coming back around, that actually matters.

Third, direction is missing way more than I said. I wrote in Assignment 1 that the pilot had about 8 rows with no direction, but across all the data it is 26 real rows, and 9 of those are from the pilot. At location A the gap between east and west is only 10, but there are 23 with unknown direction, so whatever imbalance I thought I saw is smaller than my own mistakes.

The pilot also has some leftover junk because I recorded it before the codebook existed. The "1 scooter" I couldn't classify is saved as other but the note says "e-scoote", which makes it look like I knew what it was when I didn't. A few pilot notes also still say girl, guy, mom, dad even though I dropped gender and age in Assignment 1. On top of that, 9 sessions started 1 to 3 minutes late and the pilot started at 14:45, so grouping by start time splits 15:00, 15:02 and 15:03 into different groups when they are all really the 3pm slot.

The problem I can't really fix is coverage. 13 of my 20 sessions are from my balcony at A, B and C have nothing at 9pm, and C has nothing at 6:30. Like I said last time that is mostly because I wasn't trying to stand on a dark corner by myself writing stuff down. I didn't go back and collect more sessions for this assignment, so instead I decided the visualization has to always show how many sessions something is based on, and never let an empty cell look like a zero.

After looking at everything, my questions changed a bit. Q1 is still the main one, when and where do small motorized vehicles use the closed road, but I split it into two groups: gas stuff (minibikes, mopeds, motorcycles) and e-scooters, because they are not the same thing at all (more on that in Task 3). I also count it two ways, total passes and unique groups, because of the laps. Q2, whether the cars on the closed road are actually going through or are just local, stays the same. Q3, whether people use the roadway more inside the closure, stays but I changed how I think about it, because the barrier at B ended up looking just like A, not like C. Q4 about construction I basically gave up on answering, because every single session where the crew was working was a weekday during the day, so there is no way to tell construction apart from time of day. It is still shown in the visualization but just as context so nobody takes it as a finding. Q5 about east and west I dropped, because the unknown directions are bigger than the difference.

**Task 2: Prepare the data**

All of the cleaning is in scripts/01_prepare.py. It reads the original CSVs from HW1 and writes the cleaned files into data/processed, plus a data.js file that the final visualization loads.

What it does, in order: it blanks out the fake default values on the 47 empty minute rows and flags them as empty minutes. It finds the "same group as" notes and flags those rows as repeats, and makes a unique count column where repeats count as zero, so every chart can switch between passes and unique groups. It snaps each session's actual start time to its planned slot (8am, 3pm, 6:30pm, 9pm) and keeps how late I started in a separate column. It turns each event's clock time into a minute from 0 to 14 inside its session, and checks that every event actually falls inside its 15 minute window, which they all did.

It also groups my 12 modes down to 6 groups (car/van, gas small vehicles, e-scooter, bikes and e-bikes and kick scooters, pedestrian, and construction/other). 12 colors is way too many to tell apart and that was one of the main problems with my first sketch. On top of that it adds a few flags I wanted for my questions: whether something was in the roadway, whether it counts as small motorized, U-turns at the barrier, cars cutting through the closure, and whether it was a weird day (S12 was a no school day for CPS). For the pilot, it makes the scooter note honest ("scooter, type unclear") and swaps the gender and age words for person or adult so the cleaned data matches what I said I would do.

Last, it builds session_summary.csv, which is one row per session with the counts for each group, the unique small vehicle count, the share of pedestrians in the roadway, the share of cars going through, and east, west and unknown totals. Back in Assignment 1 I realized almost every question needs to be compared per session because my sampling is so uneven, so having that table ready made everything else easier.

In the end the cleaned data has 20 sessions, 659 event rows (47 of them empty minutes), and 881 people and vehicles, 9 of which are repeat laps.

**Task 3: Explore the data**

All of these come from scripts/02_explore.py. I only kept the plots that actually changed what I was doing.

Before looking at any traffic at all, I made a plot of how many sessions are in each location, day and time slot combination. Half of the grid is empty and the rest only has 1 to 3 sessions each. Seeing it laid out like this is what made me decide that nothing in the final version could show an average without also showing how many sessions it came from.

![coverage](figures/eda1_coverage.png)

Next I just stacked every session by mode group. Pedestrians and cars are most of every session, which isn't a surprise, and most sessions land somewhere around 40 to 60 total except the early weekend mornings and the 9pm ones. The stuff I actually care about (orange and yellow) is just a thin slice at the end of each bar, which told me a total traffic view is the wrong thing to lead with for Q1.

![volume](figures/eda2_volume_by_session.png)

This next one was the biggest surprise for me. When I split small motorized into e-scooters and the gas stuff, they had almost nothing in common. E-scooters peaked at C on a weekday at 8am, which is people commuting on the shared scooters, and then again at A on a weekend evening. Minibikes, mopeds and motorcycles never showed up at C, never at 8am, and never on a weekday at 3pm. All 36 minibike passes were at A except for 2 at the barrier. So when they were lumped together, C at 8am looked like a hot spot for small vehicles, which is not at all what I meant by that. The thing I was actually curious about from my balcony, the loud minibikes with no plates and the kids doing wheelies down the block, is completely a closed street, evening and weekend thing.

![split](figures/eda3_small_motor_split.png)

Then I checked how much the laps were inflating things. The sessions with the most minibikes (S15, S16, S17) are partly the same riders coming back around, and S16 goes from 9 passes down to 6 actual groups. It doesn't change the overall pattern, weekend at A is still the highest at 8.3 passes vs 7 unique groups per session, but it changes the size of the numbers, which is why the final version lets you switch between them.

![laps](figures/eda4_laps.png)

I also tried to actually answer the construction question with the numbers from Assignment 1 (about 50 total when the crew was working vs 43 when they weren't, and less than 1 small vehicle vs 5). Once I put it next to time slot, all 4 crew sessions are weekday at 8am or 3pm. So construction "keeping minibikes away" is really just minibikes not coming out on a weekday afternoon. This is the plot that made me demote Q4.

![crew](figures/eda5_crew_confound.png)

For Q2 and Q3 I compared path and purpose across the three locations. Q3 held up, but not the way I first said it. About 30% of pedestrians at the barrier were in the roadway, about the same as inside the closure at A, while at C it was 0%, everyone was on the sidewalk. My guess is that's because the sidewalk in front of my place keeps getting torn up, and once one side is blocked people just walk in the street since there aren't really any cars. Q2 held up too, and the barrier is the interesting one: only 23% of cars at B were going through, with a bunch of U-turns from people who drove up and then realized the road was closed, compared to 58% inside the closure and 79% outside.

![path purpose](figures/eda6_path_purpose.png)

The direction plot is the reason Q5 got dropped. East minus west just bounces around zero from session to session with no pattern by time slot, and the number of unknowns is often as big as the difference.

![direction](figures/eda7_direction.png)

**Task 4: Implement visualization alternatives**

These all come from scripts/03_alternatives.py. I tried four different directions.

The first was my street strip sketch from Assignment 1, done for real with all 20 sessions. Each event is a mark placed by the minute it passed, eastbound above the line and westbound below, with 12 different shapes for the 12 modes and the size of the mark showing the count. I tried it because it is the most literal version of what I see from my balcony, and it was the only idea that could show the laps and the bursts of traffic. With the real data it was pretty much unreadable though. You cannot find a single minibike without staring at the legend, a group of 3 pedestrians looks like a totally different thing because it is bigger, and comparing between sessions is impossible. I decided to keep the idea but only as a detail view, with fewer groups shown by color, one square for each person or vehicle instead of size, and only for the sessions you pick.

![strips](figures/alt1_street_strips.png)

The second was my heatmap sketch, with the time slots as columns, location and weekday or weekend as rows, and each cell shaded by the average number of small motorized vehicles per session, with the number of sessions in the corner, crossed out cells for no data, and a little crew tag. This is the cleanest answer to "where does this stuff concentrate," which is how I described Q1 in Assignment 1. The crossed out cells worked well and the weekend row at A really pops out. The problem is that a cell based on 1 session looks exactly as trustworthy as one based on 3, and the average hides that the weekend 3pm cell at A is really a 5 and an 11, which are two pretty different afternoons. It also can't show the e-scooter and gas split without making a second heatmap. I kept the grid layout but got rid of the shading.

![heatmap](figures/alt2_heatmap.png)

The third one was new and kind of a mix of the first two. It uses the same grid, but instead of shading the cell, every session gets its own little stacked bar (e-scooters on the bottom, gas vehicles on top) with its session ID under it, and the IDs of sessions where the crew was working are in orange. The number of bars in a cell is how many sessions it has, so you can't miss the sample size, and an outlier session can't get averaged away. The weekend row at A and the fact that C has basically no minibikes show up right away. What it can't tell you is when in the 15 minutes things happened, or whether it was a bunch of different people or the same 3 kids. I kept this one as the overview.

![session grid](figures/alt3_session_grid.png)

The fourth was also new and was for Q2 and Q3, which the sketches never really covered. It is 100% stacked bars, one row per location, showing where pedestrians walk, where bikes and scooters ride, and why cars are there (through, unclear, or stopping/parking), with the number of people or vehicles written next to each row. Both questions are just comparing parts of a whole between locations, so normalized bars made sense, and putting the count next to each one makes it obvious that C only had 10 bikes and scooters total. It answers Q2 and Q3 at a glance, but by itself it has nothing to do with the time and day story, so I decided to combine it with the overview instead of leaving it separate.

![location bars](figures/alt4_location_bars.png)

**Task 5: Interaction and multiple views**

The final page is viz/index.html, and it has three views that are each a different zoom level on the same question. The session grid on the left is the overview of which sessions had small vehicles. You can click a bar to select it, shift click to add more, or click a row label to grab the whole row, and hovering gives you the date, weather, whether the crew was working, how many machines were out, and my notes. The street strips on the right show only the sessions you selected, minute by minute, and hovering a square tells you exactly what it was, which way it went, if it was in the road, and any note I wrote. The bars at the bottom compare whatever you selected against each location as a whole.

On top there are three controls. One switches the grid between just small motorized vehicles and all traffic. One switches between passes and unique groups, which drops the lap rows everywhere on the page. The legend also works as a highlight, so you can click a mode to dim it or alt click to only show one, and it dims instead of deleting so the totals don't change without you noticing.

I only added things that fixed a real problem. Selecting sessions is there because showing all 20 street strips at once was a mess. The passes vs unique switch is there because the laps change the numbers but not the pattern, and I want someone to be able to check that for themselves instead of trusting me. The comparison bars are on the same page because the whole point of them is "how does what I picked compare to normal," and without a selection they're just the plain location chart from Task 4. I didn't add zooming or a time filter since 15 minutes already fits fine and the time slots are already the way time is split up.

**Task 6: Iterate and refine**

The first iteration was going from one number to a split. My first version of the session grid showed small motorized as a single bar just like the heatmap did, and S04 (C, weekday, 8am) looked like one of the busier sessions. When I checked the actual rows it was 5 e-scooters during rush hour, nothing like the minibike stuff at A. So I changed the data (the new mode groups) and the encoding (a two part stacked bar). Right after that, the laps problem from Task 3 showed up in exactly the tallest bars, so I added the unique count and drew both versions next to each other to see if it changed my conclusion. It didn't, same ranking, just shorter bars.

![iter0](figures/iter0_combined.png)

![iter1](figures/iter1_split_unique.png)

The second iteration was going from static charts to the overview linked to the street strips. The grid tells me S06, S15 and S16 were the big ones, but not whether that was 10 different riders or the same couple of kids doing wheelies for 15 minutes, and that is honestly the thing I notice most when I'm out on the balcony. The street strip prototype was the only thing that could show that, but it was unreadable. So the strips now only show the sessions you select (by default P1, S06 and S15, which are the same three I drew in my Assignment 1 sketch), the 12 shapes became 6 colors that match the grid so a color always means the same thing everywhere, and instead of sizing a mark by count, each person or vehicle gets its own little square stacked in that minute. Repeat laps are drawn as hollow squares, so in S15 around 21:06 you can actually see the riders coming back instead of it looking like new people.

![before](figures/alt1_street_strips.png)

![after](figures/final_default.png)

The third iteration was adding the comparison bars and being more upfront about context. When I clicked around on the page myself, I kept selecting sessions and then trying to compare them in my head to what's normal for that spot. So I moved the location bars under the other two views and made the top row whatever is selected, with each location as a fixed row underneath and the count printed on every bar. I also changed how missing data and construction look. Empty cells were reading like zeros, so now they are hatched and say "no data", and crew sessions are shown with an orange session ID instead of getting their own color, so construction is there as context but doesn't fight with the mode colors. For example, selecting the whole B weekend row shows how few of the cars at the barrier were actually going through compared to A and C, and hovering the cars shows the U-turns.

![barrier](figures/final_barrier_row.png)

**Task 7: Current design**

![final](figures/final_default.png)

![all traffic](figures/final_alltraffic.png)

![weekend gas unique](figures/final_weekend_gas_unique.png)

This is the version I want to keep going with. It mostly supports Q1, when and where small vehicles show up and whether it is a lot of riders or a few doing laps, plus Q2 and Q3 for any selection or location, with construction only shown as context.

The main decisions were making each session its own bar in the overview so the number of sessions is always visible and missing cells say no data instead of looking like zero, keeping one color per mode group across all three views, using one square per person or vehicle in the strips instead of sizing marks, letting the person viewing it choose between passes and unique groups instead of me deciding quietly, and treating construction as a note on the data instead of a variable, since my data can't back it up.

Compared to Assignment 1, my street strip sketch went from being the whole visualization to being the detail view, and the heatmap kept its grid and its X for no data but lost the shading. Small motorized is now two groups, laps are handled, and Q2 and Q3 have a view that neither sketch had.

What I think works is that the weekend pattern at A and the "minibikes only show up inside the closure" thing are visible right away without clicking anything, the strips make the laps and the bursts super obvious, and nothing hides how uneven my sampling was.

What I'm not sure about yet is whether the grid makes sense to someone who didn't collect the data, since the bars are small and there's no real axis. I'm also not sure people will notice the hollow lap squares or the orange crew IDs without someone telling them. In the strips, things crossing the street or with unknown direction sit on the center line and could get mixed up with the gray dots for empty minutes. The bottom panel uses blue for both "roadway" and "through", which I did on purpose as "the main category," but it might make people think they're the same thing. And honestly I'm not 100% sure this needs to be interactive at all, or if a static version of the grid would answer Q1 just as well.

For Assignment 3, I want to test whether someone seeing it for the first time can figure out when and where minibikes show up from the grid alone, and whether they understand that B and C are missing data and not zero. I want to see if they can tell how many different riders were in a session, which tests the hollow squares and the unique switch. I want to check if anyone walks away thinking construction reduces small vehicle traffic, since that would mean I didn't make the confound clear enough. And I'd like to compare the session grid against my original heatmap on that first task to see which one is actually faster and more accurate.
