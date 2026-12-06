# Demo video script: Taskwright by team Inowright

**Length:** about 5 minutes. **Screens you need:** the website (Vercel link), a terminal in the project folder, and the GitHub repo.

Each part says what to show on screen and what to say. Say it in your own words if that feels more natural. Keep it slow and simple.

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

---

## Part 1: Who we are and the problem (0:00 – 0:30)

**Show:** website, Overview page, top of the page.

**Say:**
> Hi, we are team Inowright, and this is Taskwright, our entry for Track 1, the Coding Task Factory.
>
> Here is the problem. To test AI coding tools, people use sets of coding tasks. But once those tasks are public, they end up in the AI's training data. The AI has seen the answers before, so the score stops meaning much. Writing new tasks by hand is slow and expensive.
>
> So we built a factory. It reads a real project, comes up with new features that don't exist yet, and turns each one into a complete, ready-to-grade coding task. Then it checks, automatically, that every task is fair.

---

## Part 2: What the brief asked for, and where it is (0:30 – 1:00)

**Show:** click **Requirements** in the top menu. Scroll slowly.

**Say:**
> Before the details, here is the brief, line by line. Every requirement has a status and a link to the proof in our repo.
>
> We use pallets/click, one of the three allowed projects, at release 8.5.1. Every task starts from that exact commit, and the full commit ID is saved in each task. Tasks are new features, never bug fixes. Each task has the five parts the brief asks for. And each one passes the two required checks: doing nothing scores 0, and the correct answer scores 1.

**Click** one "evidence" link to show it opens the real file on GitHub, then come back.

---

## Part 3: How a task is made (1:00 – 2:00)

**Show:** click **How it's made**. Show the diagram.

**Say:**
> This is the factory. We built it with LangGraph, a tool for running a series of steps with clear rules for what happens next. The diagram is drawn straight from our code, so what you see is exactly what runs.
>
> There are six main steps.
> **Learn:** it reads the Click project and checks that all 2,434 of its existing tests pass.
> **Invent:** an AI model suggests new features. Then plain code, not the AI, checks each idea: is it specific, is it really new, and is it missing from the latest version of Click? Ideas that fail are rejected, and the reason is saved.
> **Specify:** the AI writes the task description. That is the only file the AI being tested will ever see.
> **Build:** the AI writes the code and the hidden tests. We run them inside Docker. If something breaks, the exact error goes back to the AI to fix, up to four times.
> **Package:** the task is saved in the exact folder layout Harbor needs.
> **Prove:** seven checks decide if the task is fair. If any check fails, the task is dropped.

**Scroll** down to the step cards and point at the **AI** and **Deterministic** labels.

> Notice the labels. The AI only suggests things. Plain code makes every yes or no decision, so the results can be repeated and trusted.

---

## Part 4: Watch it run, step by step (2:00 – 3:00)

**Show:** click **Playground**.

**Say:**
> Here you can walk through the factory using real outputs from our runs.

**Click Run learn** and wait for the green lines.
> It checks Docker, Harbor and the AI model, and loads the 2,434 tests every task must keep passing.

**Click Next step**, pick **A · New parameter type**, then click **Invent**.
> These are real ideas the AI suggested. Green ones were kept. Red ones were rejected, each with a plain reason, for example "already exists in Click". This is how we keep tasks new and different from each other.

**Click Next step.**
> This is a task description the factory wrote, with clear rules, examples and edge cases.

**Click Next step** twice, through Build and Package.
> These are the hidden tests and the correct answer, saved in the folder layout the brief asks for.

**Click Next step**, then **Run all 7 checks**. Let them turn green one by one.
> And here are the seven fairness checks running, with the real results.

---

## Part 5: The factory in the terminal (3:00 – 3:40)

**Show:** the terminal. Type:
```bash
uv run taskwright doctor
uv run taskwright factory 1 --lite
```

**Say while it runs:**
> This is the same factory running live on this laptop, with one command. You can see each step print as it happens: invent, then specify, then build. Everything runs locally. The AI model is free and open, and it runs on this machine through Ollama. There are no paid services and no API keys.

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
> These are the exact two commands from the brief. First, an agent that changes nothing: it scores 0.0, because the new feature is missing. Then the correct answer: it scores 1.0, because every new test passes and all 2,434 old tests still pass.
>
> The grading runs in a separate container with no internet, and it only receives the agent's code. Editing the tests can't help an agent cheat.

**Show:** website, **Testing** page. Point at the mutation chart.
> We also go further than the brief. We plant 24 small bugs in the correct answer, and our tests catch all 24. We also run each check three times, with the tests in a different order, to make sure the result never changes.

---

## Part 7: The AI and the setup (4:20 – 4:45)

**Show:** website, **AI & Infra** page. Scroll from the model card to the architecture diagram.

**Say:**
> The AI model is Qwen 2.5 Coder, a free, open model that runs on a normal laptop. Every AI call is logged with its token counts: 136 calls so far, at zero cost.
>
> Here is the whole setup: our tool and the AI model on the left, Docker in the middle where every test runs, and Harbor managing the task runs. Every result is saved as plain files you can open and check.

---

## Part 8: Close (4:45 – 5:00)

**Show:** the GitHub repo page, then back to the website Overview.

**Say:**
> Everything is in our GitHub repo: the code, the task packages, every run log, and a technical document that lists every tool and model we used. A judge can set it up with a few commands from the README, or with the Dockerfile we provide.
>
> We are team Inowright. Thank you for watching.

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
| Models and tools named | Parts 5, 7 |
| Can be run again by judges | Parts 5, 8 |
