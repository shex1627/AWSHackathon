# Pomodorino — UI Specification

Web-first (Next.js), mobile later (React Native or Swift).

---

## Screen Map

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Dashboard  │────►│   Graph      │────►│  Concept     │
│   (Home)     │     │   Explorer   │     │  Detail      │
└──────┬───────┘     └──────────────┘     └──────┬───────┘
       │                                         │
       │             ┌──────────────┐             │
       ├────────────►│   Lesson     │◄────────────┘
       │             │   View       │
       │             └──────┬───────┘
       │                    │
       │             ┌──────▼───────┐
       │             │   Quiz       │
       │             │   View       │
       │             └──────┬───────┘
       │                    │
       │             ┌──────▼───────┐
       │             │   Results    │
       │             │   + Graph    │
       │             │   Update     │
       │             └──────────────┘
       │
       │             ┌──────────────┐
       ├────────────►│  Add         │
       │             │  Interest    │
       │             └──────┬───────┘
       │                    │
       │             ┌──────▼───────┐
       │             │  Intent      │
       │             │  Clarify     │
       │             └──────────────┘
       │
       │             ┌──────────────┐
       └────────────►│  Audio       │
                     │  Library     │
                     └──────────────┘
```

---

## 1. Dashboard (Home)

The landing page. Shows your learning state at a glance.

```
┌─────────────────────────────────────────────────────────────────┐
│  ◉ Pomodorino                                    [+ New Topic]  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Good morning. You have 3 concepts decaying and 12 at the      │
│  frontier. Recommended: Maillard Reaction (7 min)  [Start →]   │
│                                                                 │
├─────────────────────────────────┬───────────────────────────────┤
│                                 │                               │
│   MINI GRAPH PREVIEW            │   THIS WEEK                  │
│                                 │                               │
│      🟢🟢                       │   Concepts learned    +8     │
│     🟢  🟢    🔵                │   Quizzes passed      6/7    │
│      🟢🟢  ──🔵🔵              │   Bridges found       1      │
│              🔵                 │   Time spent          47 min │
│                    🟣           │   Streak              4 days │
│                   🟣🟣          │                               │
│                                 │   DOMAINS                    │
│   [Explore Full Graph →]        │   ● Cooking      34 nodes    │
│                                 │   ● Chemistry    12 nodes    │
│                                 │   ● Music         8 nodes    │
│                                 │                               │
├─────────────────────────────────┴───────────────────────────────┤
│                                                                 │
│  UP NEXT                                                        │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  🔥 Maillard Reaction                         7 min     │   │
│  │  Connects Heat Control → Food Chemistry (new bridge!)   │   │
│  │  [Read] [Listen 🎧]                                     │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  📖 Knife Grip Techniques                     5 min     │   │
│  │  Builds on: Knife Skills (mastered)                     │   │
│  │  [Read] [Listen 🎧]                                     │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  🔄 Heat Control (decaying)                   3 min     │   │
│  │  Review — mastery dropped from 0.8 to 0.6               │   │
│  │  [Quick Review]                                         │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  🏠 Home    🌐 Graph    🎧 Commute    📊 Progress              │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Graph Explorer

The core screen. Full interactive force-directed graph.

```
┌─────────────────────────────────────────────────────────────────┐
│  ← Back          Knowledge Graph          [Filter ▾] [Search]  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  View: [Universe] [Domains] [Frontier] [Bridges] [Decay]       │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                                                         │   │
│  │          ●━━━━●                                         │   │
│  │         ╱ COOKING╲         ◐──── ○                      │   │
│  │        ●    ●     ●      ╱  CHEM  ╲                    │   │
│  │       ╱│╲  ╱│╲   ╱│    ◐     ◐     ○                   │   │
│  │      ● ● ●  ● ● ● │    ╲   ╱│╲   ╱                    │   │
│  │        │ │    │   │ │     ◐━━ ◐ ━━○                     │   │
│  │        ● ●    ●   │ │        │                          │   │
│  │                    │ │    ════╪════  ← bridge (gold)    │   │
│  │                    │ │        │                          │   │
│  │                    ●━━━━━━━━━◐                          │   │
│  │               Maillard    Organic                       │   │
│  │               Reaction    Chemistry                     │   │
│  │                                                         │   │
│  │                                                         │   │
│  │                    ◎         ◎                           │   │
│  │                   ◎ MUSIC ◎   ← isolated island         │   │
│  │                    ◎   ◎                                │   │
│  │                                                         │   │
│  │  ● = mastered  ◐ = developing  ○ = frontier  ◎ = other │   │
│  │  ━ = prerequisite  ── = related  ═ = bridge (gold)      │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  Pinch to zoom  •  Tap node for detail  •  Drag to explore     │
│                                                                 │
│  54 concepts  •  3 domains  •  1 bridge  •  12 frontier nodes  │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  🏠 Home    🌐 Graph    🎧 Commute    📊 Progress              │
└─────────────────────────────────────────────────────────────────┘
```

### Graph Interaction States

**Tap a mastered node:**
```
┌─────────────────────────────────────┐
│  Heat Control               ● 0.85  │
│  Domain: Cooking                    │
│  Learned: Feb 14                    │
│  Quizzed: 3 times (avg 88%)        │
│                                     │
│  Connects to:                       │
│  → Maillard Reaction (frontier)     │
│  → Sautéing (mastered)              │
│  → Braising (developing)            │
│                                     │
│  [Review]  [See Lesson]  [Dismiss]  │
└─────────────────────────────────────┘
```

**Tap a frontier node:**
```
┌─────────────────────────────────────┐
│  Caramelization              ○ new  │
│  Domain: Cooking → Food Science     │
│                                     │
│  Why learn this:                    │
│  You know Heat Control and Maillard │
│  Reaction. Caramelization is the    │
│  third heat-flavor mechanism —      │
│  it completes the picture.          │
│                                     │
│  Prerequisites: ✅ all met          │
│  Estimated: 6 min                   │
│                                     │
│  [Start Lesson] [Listen 🎧] [Skip] │
└─────────────────────────────────────┘
```

**Tap a bridge edge (gold):**
```
┌─────────────────────────────────────┐
│  🌉 Bridge: Cooking ↔ Chemistry    │
│                                     │
│  Through: Maillard Reaction         │
│                                     │
│  This concept connects two areas    │
│  of your knowledge. You discovered  │
│  this bridge on Feb 18.             │
│                                     │
│  Nearby bridges to explore:         │
│  → Emulsification (Cooking ↔ Chem)  │
│  → Fermentation (Cooking ↔ Biology) │
│                                     │
│  [Explore Nearby]        [Dismiss]  │
└─────────────────────────────────────┘
```

---

## 3. Lesson View

Reading or listening to a lesson.

### Read Mode

```
┌─────────────────────────────────────────────────────────────────┐
│  ← Back        Maillard Reaction              🎧 Switch Audio  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  COOKING → FOOD SCIENCE          7 min read  •  Bridge concept  │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  ● Heat Control  ━━━▶  ◐ Maillard Reaction  ════▶  ○   │   │
│  │   (you know this)       (learning now)        Organic   │   │
│  │                                               Chemistry │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ─────────────────────────────────────────────────────────     │
│                                                                 │
│  # The Maillard Reaction: Where Heat Meets Flavor              │
│                                                                 │
│  Remember when you learned about heat control — knowing         │
│  when to use high vs low heat? Today we're going one           │
│  level deeper into what actually happens at the molecular      │
│  level when you apply heat to food.                            │
│                                                                 │
│  The Maillard reaction is a chemical process between           │
│  amino acids and reducing sugars. It's responsible for         │
│  the browning and complex flavors in:                          │
│  - Seared steak                                                │
│  - Toasted bread                                               │
│  - Roasted coffee                                              │
│  - Caramelized onions                                          │
│                                                                 │
│  ## How It Works                                                │
│                                                                 │
│  The reaction begins at around 280°F (140°C) — this is        │
│  why the temperature matters. Below this threshold,            │
│  you get steaming and boiling (water-based cooking).           │
│  Above it, you unlock an entirely new set of flavors...       │
│                                                                 │
│  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░░░  60% read                   │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│                    [Continue Reading ↓]                          │
│                                                                 │
│  When done:  [Take Quiz →]                                      │
└─────────────────────────────────────────────────────────────────┘
```

### Audio Mode (Commute)

```
┌─────────────────────────────────────────────────────────────────┐
│  ← Back        Maillard Reaction              📖 Switch Read   │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│                                                                 │
│                                                                 │
│                         ●━━━━━▶◐                               │
│                    Heat       Maillard                          │
│                   Control    Reaction                           │
│                                                                 │
│                                                                 │
│                                                                 │
│              The Maillard Reaction:                             │
│              Where Heat Meets Flavor                            │
│                                                                 │
│              COOKING → FOOD SCIENCE                             │
│              7 min audio lesson                                 │
│                                                                 │
│                                                                 │
│                                                                 │
│           2:34 ▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░ 7:00                    │
│                                                                 │
│                                                                 │
│              ⏪15s     ▶ PLAY      15s⏩                        │
│                                                                 │
│                    1.0x  [1.5x]  2.0x                          │
│                                                                 │
│                                                                 │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  When done:  [Take Quiz →]      [Save for Later]               │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. Quiz View

```
┌─────────────────────────────────────────────────────────────────┐
│  ← Back              Quiz                        Q 2 of 4      │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Maillard Reaction  •  COOKING → FOOD SCIENCE                  │
│                                                                 │
│  ─────────────────────────────────────────────────────────     │
│                                                                 │
│  At what temperature does the Maillard reaction                │
│  typically begin?                                               │
│                                                                 │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  A.  212°F (100°C)                                      │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  B.  280°F (140°C)                            ← selected│   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  C.  350°F (175°C)                                      │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  D.  400°F (205°C)                                      │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│                                                                 │
│  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░░░░░░  Q2/4                       │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│                         [Confirm Answer]                        │
└─────────────────────────────────────────────────────────────────┘
```

### After Answering (Correct)

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  ✓  Correct!                                                    │
│                                                                 │
│  The Maillard reaction begins around 280°F (140°C).           │
│  This is why boiling (212°F) doesn't brown food —              │
│  the water keeps the temperature too low for the               │
│  reaction to occur.                                            │
│                                                                 │
│  This connects to what you learned about Heat Control:         │
│  high-heat techniques like searing and roasting work           │
│  precisely because they exceed this threshold.                 │
│                                                                 │
│                                [Next Question →]                │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 5. Quiz Results + Graph Update

This is the satisfying moment — you see your graph grow.

```
┌─────────────────────────────────────────────────────────────────┐
│              Quiz Complete — Maillard Reaction                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│                     3/4 Correct                                 │
│                     Mastery: 0.0 → 0.65                        │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                                                         │   │
│  │  BEFORE                    AFTER                        │   │
│  │                                                         │   │
│  │  ● Heat       ━━▶ ○       ● Heat       ━━▶ ◐          │   │
│  │   Control    Maillard      Control    Maillard         │   │
│  │             (frontier)               (developing!)      │   │
│  │                                          ║              │   │
│  │                                       BRIDGE            │   │
│  │                                          ║              │   │
│  │                            ○ Organic  ◄══╝              │   │
│  │                              Chemistry                  │   │
│  │                             (new frontier!)             │   │
│  │                                                         │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  What changed:                                                  │
│  + Maillard Reaction: frontier → developing (0.65)             │
│  + NEW BRIDGE: Cooking ↔ Chemistry                              │
│  + 3 new frontier nodes unlocked:                               │
│    ○ Organic Chemistry                                          │
│    ○ Caramelization                                             │
│    ○ Smoke Points                                               │
│                                                                 │
│  ─────────────────────────────────────────────────────────     │
│                                                                 │
│  "Nice! You just built a bridge between Cooking and            │
│   Chemistry. The Maillard reaction is where the two            │
│   domains meet. Want to explore the chemistry side next?"      │
│                                                                 │
│  [Explore Chemistry →]  [Back to Dashboard]  [See Full Graph]  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 6. Add Interest

```
┌─────────────────────────────────────────────────────────────────┐
│  ← Back              New Interest                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  What do you want to learn?                                    │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  I want to learn about automatic blinds               │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  Priority                                                       │
│  How important is this to you?                                 │
│                                                                 │
│  Low  ○───○───○───○───●───○───○───○───○───○  High              │
│       1   2   3   4   5   6   7   8   9  10                    │
│                                                                 │
│  Available time per session                                    │
│  [ 5 min ]  [● 10 min]  [ 15 min ]  [ 20 min ]               │
│                                                                 │
│                                                                 │
│                                                                 │
│                         [Discover Topics →]                     │
│                                                                 │
│  ─────────────────────────────────────────────────────────     │
│                                                                 │
│  Your domains:                                                  │
│  ● Cooking (34 nodes)                                          │
│  ● Chemistry (12 nodes)                                        │
│  ● Music (8 nodes)                                             │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Intent Clarification (appears after "Discover Topics")

When the Discovery Agent detects the topic could go multiple directions, it asks before building the learning path:

```
┌─────────────────────────────────────────────────────────────────┐
│  ← Back          Automatic Blinds                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Before I build your learning path, a quick question:          │
│                                                                 │
│  Why are you interested in automatic blinds?                   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  🔧 I already have blinds and want to automate them     │   │
│  │     → Smart motors, hub integration, HomeKit/Alexa      │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  🛒 I'm shopping for new blinds                         │   │
│  │     → Types, materials, motorization options, costs     │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  🧠 Just curious how they work                          │   │
│  │     → Mechanisms, technology, general overview          │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  ✏️  Something else...                                   │   │
│  │     [Free text input]                                   │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│                                                                 │
│  [Skip — just explore broadly →]                               │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Discovery Loading State

```
┌─────────────────────────────────────────────────────────────────┐
│  ← Back              Discovering...                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Exploring: Organic Chemistry                                  │
│                                                                 │
│                                                                 │
│  ✓  Analyzing topic structure                                  │
│  ✓  Finding subtopics and prerequisites                        │
│  ◌  Searching for video resources...                           │
│  ○  Building concept graph                                     │
│  ○  Connecting to your existing knowledge                      │
│                                                                 │
│                                                                 │
│  Found so far:                                                  │
│  18 concepts  •  7 videos  •  3 connections to Chemistry       │
│                                                                 │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Discovery Complete

```
┌─────────────────────────────────────────────────────────────────┐
│  ← Back         Organic Chemistry                    [Add All] │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Found 18 concepts across 4 modules                            │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  PREVIEW: how this connects to your graph               │   │
│  │                                                         │   │
│  │     ● Cooking ━━━━ ◐ Maillard ════ ○ NEW NODES         │   │
│  │                                    ╱  ○  ○  ○           │   │
│  │     ◐ Chemistry ──────────────── ○   ○  ○              │   │
│  │                                   ○  ○                  │   │
│  │                                                         │   │
│  │  3 bridges to existing knowledge detected!              │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  Modules:                                                       │
│                                                                 │
│  ┌──────────────────────────────────────────────────────┐      │
│  │  ☑ Atomic Bonds & Structure           4 concepts     │      │
│  │    Connects to: Chemistry (molecular bonds)          │      │
│  └──────────────────────────────────────────────────────┘      │
│  ┌──────────────────────────────────────────────────────┐      │
│  │  ☑ Functional Groups                  5 concepts     │      │
│  │    New area — no existing connections yet            │      │
│  └──────────────────────────────────────────────────────┘      │
│  ┌──────────────────────────────────────────────────────┐      │
│  │  ☑ Reactions & Mechanisms             6 concepts     │      │
│  │    Connects to: Maillard Reaction (cooking bridge!)  │      │
│  └──────────────────────────────────────────────────────┘      │
│  ┌──────────────────────────────────────────────────────┐      │
│  │  ☑ Organic in Everyday Life           3 concepts     │      │
│  │    Connects to: Food Science                         │      │
│  └──────────────────────────────────────────────────────┘      │
│                                                                 │
│           [Add Selected to My Graph →]                          │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 7. Progress View

```
┌─────────────────────────────────────────────────────────────────┐
│  ← Back              Progress                                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  [This Week]  [This Month]  [All Time]                         │
│                                                                 │
│  OVERVIEW                                                       │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐  │
│  │   54       │ │   3        │ │   1        │ │   87%      │  │
│  │  concepts  │ │  domains   │ │  bridge    │ │  avg quiz  │  │
│  └────────────┘ └────────────┘ └────────────┘ └────────────┘  │
│                                                                 │
│  KNOWLEDGE GROWTH                                               │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  nodes                                                  │   │
│  │  60│                                          ●         │   │
│  │  50│                                    ●               │   │
│  │  40│                              ●                     │   │
│  │  30│                    ●   ●                           │   │
│  │  20│          ●   ●                                     │   │
│  │  10│    ●                                               │   │
│  │   0├────┴────┴────┴────┴────┴────┴────┴────┴           │   │
│  │    Mon  Tue  Wed  Thu  Fri  Sat  Sun  Mon               │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  DOMAIN BREAKDOWN                                               │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Cooking     ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░  34 / ~50     │   │
│  │  Chemistry   ▓▓▓▓▓▓▓▓░░░░░░░░░░░░░░░░░  12 / ~40     │   │
│  │  Music       ▓▓▓▓░░░░░░░░░░░░░░░░░░░░░   8 / ~30     │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  MASTERY DISTRIBUTION                                           │
│  ● Mastered (0.9+)         8 concepts                          │
│  ◐ Strong (0.6-0.9)       14 concepts                          │
│  ◑ Developing (0.3-0.6)   12 concepts                          │
│  ○ Encountered (<0.3)     20 concepts                          │
│                                                                 │
│  BRIDGES FOUND                                                  │
│  🌉 Cooking ↔ Chemistry  via Maillard Reaction  (Feb 18)      │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  🏠 Home    🌐 Graph    🎧 Commute    📊 Progress              │
└─────────────────────────────────────────────────────────────────┘
```

---

## 8. Commute Mode

Minimal UI for audio-first learning.

```
┌─────────────────────────────────────────────────────────────────┐
│  ← Exit Commute Mode                              25 min avail │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│                                                                 │
│                                                                 │
│                                                                 │
│                                                                 │
│                        🎧                                       │
│                                                                 │
│                  Maillard Reaction                              │
│                  Cooking → Food Science                         │
│                                                                 │
│                  "Connects heat control                         │
│                   to food chemistry"                            │
│                                                                 │
│                                                                 │
│           3:21 ▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░ 7:00                    │
│                                                                 │
│              ⏪15s     ▶ PLAY      15s⏩                        │
│                                                                 │
│                                                                 │
│                                                                 │
│  UP NEXT                                                        │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Caramelization (6 min)  then  Smoke Points (5 min)    │   │
│  │  Total remaining: 18 min — fits your commute!          │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  Quiz after each lesson  [ON]     Auto-play next  [ON]         │
└─────────────────────────────────────────────────────────────────┘
```

### Commute Quiz (Simplified for Mobile)

```
┌─────────────────────────────────────────────────────────────────┐
│                     Quick Quiz  •  Q1 of 4                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│                                                                 │
│  At what temperature does the                                  │
│  Maillard reaction begin?                                      │
│                                                                 │
│                                                                 │
│  ┌──────────────────────┐  ┌──────────────────────┐           │
│  │                      │  │                      │           │
│  │    A. 212°F          │  │    B. 280°F          │           │
│  │                      │  │                      │           │
│  └──────────────────────┘  └──────────────────────┘           │
│                                                                 │
│  ┌──────────────────────┐  ┌──────────────────────┐           │
│  │                      │  │                      │           │
│  │    C. 350°F          │  │    D. 400°F          │           │
│  │                      │  │                      │           │
│  └──────────────────────┘  └──────────────────────┘           │
│                                                                 │
│                                                                 │
│                                                                 │
│                     [Skip Quiz →]                               │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 9. Audio Library

Accessible from the Commute tab. All generated audio lessons, stored and replayable.

```
┌─────────────────────────────────────────────────────────────────┐
│  ← Back              Audio Library                    [Search]  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  [All] [Cooking] [Chemistry] [Music] [Recently Played]         │
│                                                                 │
│  RECENTLY PLAYED                                                │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  ▶  Maillard Reaction                         7:00     │   │
│  │     Cooking → Food Science  •  Played 2 days ago       │   │
│  └─────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  ▶  Heat Control Fundamentals                 8:30     │   │
│  │     Cooking  •  Played 5 days ago                      │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ALL LESSONS                                                    │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  ▶  Knife Skills: Grip & Motion               6:15     │   │
│  │     Cooking  •  Generated Feb 15                       │   │
│  └─────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  ▶  Molecular Bonds Overview                  9:00     │   │
│  │     Chemistry  •  Generated Feb 17                     │   │
│  └─────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  ▶  Types of Garden Hoses                     5:45     │   │
│  │     Home & Garden  •  Generated Feb 19                 │   │
│  └─────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  ▶  Ribeye: Cuts & Cooking Methods            7:30     │   │
│  │     Cooking  •  Generated Feb 20                       │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  12 lessons  •  1hr 24min total                                │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  🏠 Home    🌐 Graph    🎧 Commute    📊 Progress              │
└─────────────────────────────────────────────────────────────────┘
```

### Audio Player (expanded — appears at bottom when playing)

```
┌─────────────────────────────────────────────────────────────────┐
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  NOW PLAYING                                            │   │
│  │                                                         │   │
│  │  Maillard Reaction                                      │   │
│  │  Cooking → Food Science  •  7:00                        │   │
│  │                                                         │   │
│  │  3:21 ▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░ 7:00                     │   │
│  │                                                         │   │
│  │       ⏪15s     ▶ PLAY      15s⏩                       │   │
│  │                                                         │   │
│  │           1.0x  [1.5x]  2.0x                           │   │
│  │                                                         │   │
│  │  UP NEXT: Caramelization (6:15)                        │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Navigation

### Bottom Tab Bar (all screens)

```
🏠 Home    🌐 Graph    🎧 Commute    📊 Progress
```

| Tab | What it does |
|-----|-------------|
| Home | Dashboard with recommendations, stats, quick actions |
| Graph | Full interactive knowledge graph explorer |
| Commute | Audio-first mode with playlist queue + audio library |
| Progress | Stats, growth charts, domain breakdown |

### Global Actions

| Action | Where | What |
|--------|-------|------|
| [+ New Topic] | Dashboard header | Opens Add Interest flow |
| [Search] | Graph header | Search concepts by name |
| [Filter] | Graph header | Filter by domain, mastery level, type |

---

## Design Notes

### Color System

| Domain | Color | Hex |
|--------|-------|-----|
| Default / unassigned | Gray | `#9CA3AF` |
| Cooking | Green | `#22C55E` |
| Chemistry | Blue | `#3B82F6` |
| Music | Purple | `#A855F7` |
| Food Science (bridge) | Gold | `#EAB308` |
| (auto-assigned per domain) | From palette | Distinct, accessible |

### Node Visual States

| State | Fill | Border | Effect |
|-------|------|--------|--------|
| Mastered | 100% opacity, domain color | Solid 2px | Subtle glow |
| Strong | 80% opacity | Solid 2px | None |
| Developing | 50% opacity | Solid 1px | None |
| Encountered | 20% opacity | Dashed 1px | None |
| Frontier | No fill | Glowing dashed | Pulse animation |
| Decaying | Fading opacity | Orange dashed | Slow pulse |

### Typography (Web)

| Element | Font | Size | Weight |
|---------|------|------|--------|
| Page title | Inter | 24px | 700 |
| Section header | Inter | 18px | 600 |
| Card title | Inter | 16px | 600 |
| Body text | Inter | 14px | 400 |
| Lesson content | Georgia | 18px | 400 |
| Code blocks | JetBrains Mono | 14px | 400 |
| Graph labels | Inter | 11px | 500 |

### Responsive Breakpoints

| Breakpoint | Layout |
|-----------|--------|
| > 1024px | Desktop — graph takes full width, sidebar for details |
| 768-1024px | Tablet — stacked, graph above detail panels |
| < 768px | Mobile — bottom sheets for detail, simplified graph |

---

## Tech Stack (Web)

| Layer | Technology |
|-------|-----------|
| Framework | Next.js 14 (App Router) |
| Graph viz | `react-force-graph-2d` (or `3d` for wow-factor) |
| Styling | Tailwind CSS |
| State | Zustand (lightweight) |
| Audio | HTML5 Audio API |
| Charts | Recharts (progress view) |
| API calls | SWR or React Query |
| Animation | Framer Motion (graph transitions) |
