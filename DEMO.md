# Demo video script: Taskwright by team Inowright (starring Tasky)

**Length:** about 5 minutes. **Screens you need:** the website (Vercel link), a terminal in the project folder, and the GitHub repo.

**Tasky** is our mascot. He's the fluffy purple helper in the hard hat. In this video he's the factory worker: you are telling the judges what Tasky does. He follows you across every page of the site, gives a tip on each one, and his eyes follow your mouse. Use that: move the mouse near him now and then, and click him when the script says so.

Each part says what to show on screen and what to say. Say it in your own words if that feels more natural. Keep it slow, simple and friendly.

---

## Before you record (10 minutes of setup)

1. Close every other app and browser tab, so the laptop stays fast.
2. Start the services:
   ```bash
   colima start --cpu 2 --memory 3 --vm-type vz
   ollama serve        # skip this if Ollama is already running
   ```
3. Open these, each in its own tab or window:
   - the website, on the **Overview** page;
   - the GitHub repo page;
   - a terminal in the project folder, with a large font (Cmd + a few times).
4. Do a quick test run of the two Harbor commands from Part 6, so the Docker images are already built and nothing is slow when you record.
5. Record with QuickTime (File → New Screen Recording) or OBS. Speak close to the mic.
6. **Optional title card (3 seconds):** a big Tasky (open `site/assets/tasky.svg` in the browser and zoom in) with the text "Taskwright · team Inowright".

---

## Part 1: Meet Tasky, and the problem (0:00 – 0:35)

**Show:** website, Overview page. Tasky is sitting on top of the pipeline card, and the steps light up one by one.

**Say:**
> Hi, we are team Inowright, and this is Taskwright, our entry for Track 1, the Coding Task Factory. And this little guy is Tasky. He runs our factory.
>
> Here is the problem Tasky solves. To test AI coding tools, people use sets of coding tasks. But once those tasks are public, they end up in the AI's training data. The AI has seen the answers before, so the score stops meaning much. Writing new tasks by hand is slow and expensive.
>
> So Tasky makes new ones. He reads a real project, comes up with features that don't exist yet, and turns each one into a complete, ready-to-grade coding task. Then he checks, seven different ways, that every task is fair.

**Scroll** down to the "Hi, I'm Tasky!" band and pause for a second on it.

---

## Part 2: What the brief asked for, and where it is (0:35 – 1:05)

**Show:** click **Requirements** in the top menu. Tasky hops and says: "Every line links to its proof on GitHub. Click evidence."

**Say:**
> Tasky has a tip here, and it's the right one. Here is the brief, line by line, and every line links to the proof in our repo.
>
> We use pallets/click, one of the three allowed projects, at release 8.5.1. Every task starts from that exact commit, and the full commit ID is saved in each task. Tasks are new features, never bug fixes. Each task has the five parts the brief asks for. And each one passes the two required checks: doing nothing scores 0, and the correct answer scores 1.

**Click** one "evidence" link to show it opens the real file on GitHub, then come back.

---

## Part 3: How Tasky makes a task (1:05 – 2:05)

**Show:** click **How it's made**. Show the diagram.

**Say:**
> This is Tasky's factory floor. We built it with LangGraph, a tool for running a series of steps with clear rules for what happens next. The diagram is drawn straight from our code, so what you see is exactly what runs.
>
> There are six main steps.
> **Learn:** Tasky reads the Click project and checks that all 2,434 of its existing tests pass.
> **Invent:** an AI model suggests new features. Then plain code, Tasky's rule book, checks each idea: is it specific, is it really new, and is it missing from the latest version of Click? Ideas that fail are rejected, and the reason is saved.
> **Specify:** the AI writes the task description. That is the only file the AI being tested will ever see.
> **Build:** the AI writes the code and the hidden tests. Tasky runs them inside Docker, a sealed box, so nothing can leak out or in. If something breaks, the exact error goes back to the AI to fix, up to four times.
> **Package:** the task is saved in the exact folder layout Harbor needs.
> **Prove:** seven checks decide if the task is fair. If any check fails, Tasky throws the task out.

**Scroll** to the step cards and point at the **AI** and **Deterministic** labels. **Click Tasky** to get his second tip.

> Tasky says it best: the AI only suggests things, and plain code makes every yes or no decision. That's why the results can be repeated and trusted.

---

## Part 4: Watch Tasky work, step by step (2:05 – 3:05)

**Show:** click **Playground**. Tasky appears next to each step with a speech bubble explaining it.

**Say:**
> This is the Playground. Tasky walks you through the factory using real outputs from our runs, and on every step he explains what he's doing.

**Click Run learn** and wait for the green lines.
> First he checks Docker, Harbor and the AI model, and loads the 2,434 tests every task must keep passing.

**Click Next step**, pick **A · New parameter type**, then click **Invent**.
> These are real ideas the AI suggested. Green ones Tasky kept. Red ones he rejected, each with a plain reason, like "already exists in Click". This is how tasks stay new and different from each other.

**Click Next step.**
> Here's a task description the factory wrote, with clear rules, examples and edge cases.

**Click Next step** twice, through Build and Package.
> These are the hidden tests and the correct answer, saved in the folder layout the brief asks for.

**Click Next step**, then **Run all 7 checks**. Let them turn green one by one.
> And now the best part: Tasky's seven fairness checks, with the real results.

---

## Part 5: Tasky in the terminal (3:05 – 3:40)

**Show:** the terminal. Type:
```bash
uv run taskwright doctor
uv run taskwright factory 1 --lite
```

**Say while it runs:**
> This is the same factory running live on this laptop, with one command. You can see each step print as it happens: invent, then specify, then build. Everything runs locally. Tasky's brain is a free, open AI model running on this machine through Ollama. There are no paid services and no API keys.

**Let it run** for about 20–30 seconds on screen, until you see the ideas being accepted or rejected, then cut the recording. You don't need to wait for the whole run.

---

## Part 6: Prove a task is fair, live (3:40 – 4:20)

**Show:** the terminal. Run the two commands from the brief, exactly as written there:
```bash
harbor run -p tasks/click-duration-type -a nop    -k 1 -o jobs/nop    --no-delete -y
harbor run -p tasks/click-duration-type -a oracle -k 1 -o jobs/oracle --no-delete -y
```
(Cut the waiting in editing. Show the final reward line of each.)

**Say:**
> Here is a finished task package, checked with the exact two commands from the brief. First, an agent that changes nothing: it scores 0.0, because the new feature is missing. Then the correct answer: it scores 1.0, because every new test passes and all 2,434 old tests still pass.
>
> The grading runs in a separate container with no internet, and it only receives the agent's code. Editing the tests can't help an agent cheat. Tasky doesn't allow cheating.

**Show:** website, **Testing** page. Tasky hops and says the tests caught all 24 bugs. Point at the mutation chart.
> We also go further than the brief. Tasky plants 24 small bugs in the correct answer, and our tests catch all 24. He also runs each check three times, with the tests in a different order, to make sure the result never changes.

---

## Part 7: Tasky's brain and his workshop (4:20 – 4:45)

**Show:** website, **AI & Infra** page. Scroll from the model card to the architecture diagram.

**Say:**
> Tasky's brain is Qwen 2.5 Coder, a free, open AI model that runs on a normal laptop. Every AI call is logged with its token counts: 136 calls so far, at zero cost.
>
> Here is his whole workshop: our tool and the AI model on the left, Docker in the middle where every test runs, and Harbor managing the task runs. Every result is saved as plain files you can open and check.

---

## Part 8: Wave goodbye (4:45 – 5:00)

**Show:** the GitHub repo page, then back to the website Overview. Move the mouse around Tasky so his eyes follow it, then click him so he hops.

**Say:**
> Everything is in our GitHub repo: the code, the task packages, every run log, and a technical document that lists every tool and model we used. A judge can set it up with a few commands from the README, or with the Dockerfile we provide.
>
> We are team Inowright, and this is Tasky. Thanks for watching. Tasky says bye!

---

## Checklist: what the judges should see

| Judges look for | Where it is in the video |
|---|---|
| An automated pipeline, not hand-made tasks | Parts 3, 4, 5 |
| A real repo at a real commit, with features that are new | Parts 2, 4 (the reasons for rejected ideas) |
| The Harbor task layout and the five parts of a task | Parts 2, 4 |
| nop = 0.0 and oracle = 1.0 with the brief's exact commands | Part 6 |
| Mutation testing and strong validation | Part 6 |
| Different kinds of tasks, not renamed copies | Part 4 (six feature areas) |
| Models and tools named (LangGraph, Docker, Harbor, Ollama, Qwen) | Parts 3, 5, 7 |
| Can be run again by judges | Parts 5, 8 |
| A memorable product with its own identity | Tasky, throughout |

## Tasky moments to hit (so he feels alive)

- **Part 1:** he's on the hero card. Hover near him so his eyes move.
- **Part 2:** let his Requirements tip show before you start talking.
- **Part 3:** click him once for his second tip ("the AI only suggests…").
- **Part 4:** he explains every Playground step. Pause half a second on each bubble.
- **Part 6:** on the Testing page, let him announce the 24 out of 24.
- **Part 8:** eyes follow the mouse, one click, he hops. End on that.
