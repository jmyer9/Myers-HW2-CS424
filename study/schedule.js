// Study schedule. Fixed before the main study started, do not change after P01.
//
// Two things are counterbalanced:
//   order   - which version the participant uses first (S = static, I = interactive)
//   staticV - which question variant goes with the static version (the other one goes with interactive)
// That gives 4 groups. 10 participants: G1 x3, G2 x2, G3 x2, G4 x3, so 5 start static, 5 start interactive,
// and each variant is used with the static version by exactly 5 people.

window.GROUPS = {
  G1: {order: ["static", "interactive"], staticV: "a"},
  G2: {order: ["static", "interactive"], staticV: "b"},
  G3: {order: ["interactive", "static"], staticV: "a"},
  G4: {order: ["interactive", "static"], staticV: "b"},
};

window.PARTICIPANTS = {
  PILOT1: "G1", PILOT2: "G4",
  P01: "G1", P02: "G4", P03: "G2", P04: "G3", P05: "G1",
  P06: "G4", P07: "G2", P08: "G3", P09: "G1", P10: "G4",
  // extra people if anyone drops out or I get more than 10
  P11: "G2", P12: "G3",
};

window.TIME_LIMIT_S = 120;

// Practice question: same in both blocks, not scored, just there so the participant sees the version before timing.
window.PRACTICE = {
  id: "practice", text: "Practice (not timed for the study): how many e-scooter riders were there in session S04?",
  type: "number", expected: 5,
};

// T1 = read the lap correction for one session (passes vs unique groups).
// T2 = compare two groups of sessions per session, where the raw total and the per-session average disagree.
window.QUESTIONS = {
  T1a: {task: "T1", variant: "a", type: "number", expected: 3,
        text: "In session S16, how many of the minibike / moped / motorcycle passes were repeat laps " +
              "(the same riders coming back around), not new riders?"},
  T1b: {task: "T1", variant: "b", type: "number", expected: 2,
        text: "In session S17, how many of the minibike / moped / motorcycle passes were repeat laps " +
              "(the same riders coming back around), not new riders?"},
  T2a: {task: "T2", variant: "a", type: "choice", expected: "C",
        choices: [["A", "Location A (inside the closure)"], ["C", "Location C (outside the closure)"], ["same", "About the same"]],
        text: "On weekdays only, which location had more e-scooter riders per session: location A or location C?"},
  T2b: {task: "T2", variant: "b", type: "choice", expected: "9pm",
        choices: [["3pm", "The 3 pm slot"], ["9pm", "The 9 pm slot"], ["same", "About the same"]],
        text: "Across all locations and both weekdays and weekends, which time slot had more minibike / moped / " +
              "motorcycle passes per session: 3 pm or 9 pm?"},
};
