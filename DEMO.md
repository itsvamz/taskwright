# Demo video script (about 4 minutes)

1. **Problem (20 s).** Public coding benchmarks leak into training data. Taskwright makes fresh
   feature tasks from a real repo and proves each one is fair.
2. **Showcase page (40 s).** Open the Vercel site. Walk through how it works, the LangGraph
   factory graph (drawn from the code), and the golden task's 7 gate results.
3. **Ideas with reasons (30 s).** Show the kept and rejected ideas and their reasons. Then open
   `runs/<run>/ideate/candidates.json`.
4. **Validation matrix live (60 s).** In a terminal:
   `harbor run -p tasks/click-duration-type -a nop -k 1 -o jobs/nop --no-delete -y` gives 0.0, and
   the same with `-a oracle` gives 1.0.
5. **Factory run (60 s).** `uv run taskwright factory 1` with the logs streaming: invent →
   specify → build (repair loop) → gates. Cut the waiting.
6. **Evidence and honesty (30 s).** Show mutation testing (24/24) and the failure cases and
   manual fixes in TECHNICAL.md.
7. **Close (20 s).** Free open-weight model, no API keys, $0. All tools are declared in
   TECHNICAL.md.
