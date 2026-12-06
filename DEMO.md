# Demo video script: Taskwright by team Tasky, starring Tasky

**Length:** about 5½ minutes. **Screens you need:** the website (Vercel link), a terminal in the project folder, and the GitHub repo.

**How this video works:** Tasky, our fluffy purple mascot in the hard hat, is the factory worker, and he takes the judges through the whole factory. You are his voice and guide. On the website he follows you to every page, gives a tip, and his eyes follow your mouse. Use that: hover near him and click him when the script says so.

**Tone:** simple English, short sentences, and one real technical fact at a time. Each part opens with a **hook line**, a short sentence that grabs attention. Say it with energy.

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
4. Do a quick test run of the two Harbor commands from Part 7, so the Docker images are already built and nothing is slow when you record.
5. Record with QuickTime (File → New Screen Recording) or OBS. Speak close to the mic.
6. **Title card (3 seconds):** a big Tasky (open `site/assets/tasky.svg` in the browser and zoom in) with the text "Taskwright · team Tasky".

---

## Part 1: The hook (0:00 – 0:35)

**Show:** website, Overview page. Tasky is perched on the pipeline card, and the steps light up one by one.

**Hook:**
> What if the AI taking the exam has already seen the answers?

**Say:**
> That's happening right now. AI coding tools are graded on public sets of coding tasks, and those tasks leak into the AI's training data. So a high score might just mean a good memory.
>
> We are team Tasky, and this is Taskwright, a factory that makes brand-new coding tasks and proves each one is fair. And this is Tasky, our mascot. Our team is named after him. He runs the factory, and today he's taking you on the tour.

**Scroll** to the "Hi, I'm Tasky!" band and hover near him so his eyes follow the mouse.

---

## Part 2: What the judges asked for (0:35 – 1:05)

**Show:** click **Requirements**. Tasky hops and says: "Every line links to its proof on GitHub."

**Hook:**
> First stop on Tasky's tour: your own brief.

**Say:**
> Every requirement from the brief is listed here, and each one links to the proof in our repo.
>
> We picked pallets/click, a Python library for building command-line tools, at release 8.5.1. All 2,434 of its tests pass at that commit, and the full 40-character commit ID is stored in every task. Every task is a new feature, never a bug fix. Every task has the five parts Harbor 0.25 needs: the task description, the answer key, the tests, the Dockerfile and the metadata file.

**Click** one "evidence" link to show the real file on GitHub, then come back.

---

## Part 3: The factory floor (1:05 – 2:05)

**Show:** click **How it's made**. Show the diagram.

**Hook:**
> Tasky's golden rule: the AI suggests, plain code decides.

**Say:**
> This is the factory, built with LangGraph. LangGraph runs our steps as a state machine: each step either succeeds and passes its work on, or it records why it stopped and moves to the next idea. This diagram is drawn from the real code, so what you see is what runs.
>
> **Learn:** Tasky reads Click and records the 2,434 tests that already pass. Every task must keep all of them passing.
> **Invent:** the AI suggests features in six different areas of Click, like new input types, help screens, or prompts. Then plain code checks each idea. It searches Click's code with git, at our commit and on the latest version online. If the new names already exist anywhere, the idea is rejected and the reason is saved.
> **Specify:** the AI writes the task description, the only file the AI being tested ever sees.
> **Build:** the AI writes the code and the hidden tests. Docker runs them in a sealed container. If anything fails, the exact error message goes back to the AI, up to four rounds.
> **Package** and **Prove**: the task is saved in Harbor's folder layout and must pass seven checks. One failure and it's thrown out.

**Scroll** to the step cards, point at the purple **AI** and blue **Deterministic** labels, and **click Tasky** for his tip.

> One more detail: every AI answer must match a fixed JSON shape, enforced by the model server itself. So the AI can't return broken output that crashes the factory.

---

## Part 4: Watch Tasky work (2:05 – 3:05)

**Show:** click **Playground**. Tasky stands beside every step and explains it in a speech bubble.

**Hook:**
> Let's watch Tasky build one, step by step, using real outputs from our runs.

**Click Run learn.**
> He checks Docker, Harbor and the AI model, and loads the 2,434 tests every task must protect.

**Click Next step**, pick **A · New parameter type**, then click **Invent**.
> Real ideas from the AI. Green means kept, red means rejected, and every rejection has a plain reason, like "already on upstream main". This is how tasks stay new, and different from each other, not just renamed.

**Click Next step.**
> A task description the factory wrote: background, the exact public API, numbered rules, examples and edge cases. Clear enough to build from without guessing.

**Click Next step.** Show the **Hidden tests** tab, then **Reference patch**.
> The hidden tests and the answer key. A test only counts if it fails on the original Click and passes with the new feature. Those are the fail-to-pass tests.

**Click Next step** (Package), then **Next step** again and **Run all 7 checks**. Let them turn green one by one.
> And Tasky's seven fairness checks, with the real results.

---

## Part 5: How we know it's fair (3:05 – 3:50)

**Show:** website, **Testing** page. Tasky hops and says the tests caught all 24 bugs.

**Hook:**
> A fair exam needs two things. Doing nothing must fail, and the right answer must pass.

**Say (point at the reward diagram):**
> The reward rule is exactly the brief's. If even one of the 2,434 old tests breaks, the score is zero. Otherwise, the score is the share of hidden tests that pass.

**Point at the seven check cards.**
> On top of the two required checks, Tasky adds five more. He runs everything three times, with the tests shuffled and reversed, and the scores never change. A model tries to solve the task from the description alone. And Harbor's own reviewer checklist is applied.

**Point at the mutation donut.**
> And this is our favourite. Tasky plants 24 small bugs in the correct answer, like a wrong comparison or a missing rule. The tests catch every one: 24 out of 24. That proves the tests check real behaviour, not just that the code runs.

---

## Part 6: Tasky's brain and workshop (3:50 – 4:20)

**Show:** website, **AI & Infra** page. Scroll from the model card to the charts, then to the architecture diagram.

**Hook:**
> All of this runs on a laptop, for zero dollars.

**Say:**
> Tasky's brain is Qwen 2.5 Coder, a free, open AI model running locally through Ollama. No paid APIs and no keys. Every AI call is logged with its tokens and time: 136 calls so far. These charts show which steps use the AI the most.
>
> And this is the workshop: our tool and the model on the machine, Docker running every test in its own container, and Harbor running the official grading. Everything is saved as plain files a judge can open.

---

## Part 7: Live in the terminal (4:20 – 5:10)

**Show:** the terminal.

**Hook:**
> Enough slides. Let's run it.

**Type:**
```bash
uv run taskwright doctor
uv run taskwright factory 1 --lite
```
**Say while it runs:**
> One command starts the whole factory on this laptop. You can see the steps print as they happen: invent, specify, build.

**Let it run** about 20–30 seconds, until ideas are accepted or rejected, then cut.

**Now type the brief's two commands, exactly as written there:**
```bash
harbor run -p tasks/click-duration-type -a nop    -k 1 -o jobs/nop    --no-delete -y
harbor run -p tasks/click-duration-type -a oracle -k 1 -o jobs/oracle --no-delete -y
```
(Cut the waiting. Show the reward line of each.)

**Say:**
> Here is a finished task package, checked with your exact commands. An agent that changes nothing scores 0.0. The answer key scores 1.0. Grading runs in a separate container with no internet, and it only receives the agent's code, so editing the tests can't help anyone cheat.

---

## Part 8: Tasky waves goodbye (5:10 – 5:30)

**Show:** the GitHub repo page, where Tasky is at the top of the README. Then go back to the website, move the mouse around Tasky, and click him so he hops.

**Say:**
> Everything is on GitHub: the code, the task packages, every run log, and a technical document that names every tool and model we used. A judge can set it up with a few commands from the README, or with our Dockerfile.
>
> Fresh tasks, proven fair, made by a factory, on a laptop, for free. We are team Tasky. Thanks for watching, and Tasky says bye!

---

## Checklist: what the judges will see

| Judges look for | Where it is in the video |
|---|---|
| An automated pipeline, not hand-made tasks | Parts 3, 4, 7 |
| A real repo at a real, stable commit | Part 2 |
| Features that are new, with a check against upstream | Parts 3, 4 |
| The Harbor 0.25 task layout, with all five parts | Parts 2, 4 |
| fail-to-pass and pass-to-pass tests explained | Parts 3, 4, 5 |
| nop = 0.0 and oracle = 1.0 with the brief's exact commands | Part 7 |
| Reward rule exactly as the brief defines it | Part 5 |
| Mutation testing | Part 5 |
| Variation: tasks differ in behaviour, not names | Parts 3, 4 |
| Models and tools named (LangGraph, Docker, Harbor, Ollama, Qwen, JSON schemas) | Parts 3, 6, 7 |
| Repeatable: one command, a Dockerfile, logs | Parts 6, 7, 8 |
| A memorable product with its own identity | Tasky, throughout |

## Hook lines (if you only remember one thing per part)

1. What if the AI taking the exam has already seen the answers?
2. First stop on Tasky's tour: your own brief.
3. Tasky's golden rule: the AI suggests, plain code decides.
4. Let's watch Tasky build one, step by step.
5. Doing nothing must fail, and the right answer must pass.
6. All of this runs on a laptop, for zero dollars.
7. Enough slides. Let's run it.
8. Fresh tasks, proven fair, made by a factory, on a laptop, for free.

## Tasky moments to hit

- **Part 1:** hover near him on the hero card so his eyes move.
- **Part 2:** let his tip show before you start talking.
- **Part 3:** click him once for his second tip.
- **Part 4:** pause half a second on each speech bubble.
- **Part 5:** let him announce the 24 out of 24.
- **Part 8:** eyes follow the mouse, one click, he hops. End on that.
