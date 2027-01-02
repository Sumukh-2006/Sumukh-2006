<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/hero-phone-dark.svg">
  <source media="(max-width: 640px)" srcset="assets/hero-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" width="100%" alt="Sumukh Shandilya, computer science student and backend engineer. CGPA 9.35, 550+ LeetCode problems, Research Associate. A MacBook starts a backend, loses one of its servers, and the backend keeps running.">
</picture>

<p align="center">
<br>
<a href="https://sumukhshandilya.vercel.app/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/buttons/portfolio-dark.svg"><img src="assets/buttons/portfolio-light.svg" height="50" alt="Portfolio"></picture></a>
<a href="https://www.linkedin.com/in/sumukh-shandilya-2172393a1/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/buttons/linkedin-dark.svg"><img src="assets/buttons/linkedin-light.svg" height="50" alt="LinkedIn"></picture></a>
<a href="https://leetcode.com/u/Sumukh_Shandilya/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/buttons/leetcode-dark.svg"><img src="assets/buttons/leetcode-light.svg" height="50" alt="LeetCode"></picture></a>
<a href="https://codeforces.com/profile/shandilya.ai.2006"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/buttons/codeforces-dark.svg"><img src="assets/buttons/codeforces-light.svg" height="50" alt="Codeforces"></picture></a>
<br><br>
</p>

## `~ $ whoami`

- **Studying** Computer Science and Engineering at PES University, Bengaluru (B.Tech, 2024 to 2028), on the CNR Rao and MRD scholarships.
- **Building** backends and data systems that keep working when things break.
- **Researching** how to contain hacked AI agents, at the CCBD-CDSAML Lab.

## `~ $ ls projects`

Click a picture to open the project. Each one has a short video.

<a href="https://github.com/Sumukh-2006/Distributed-Fraud-Monitoring-System"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/tiles/fraud-dark.svg"><img src="assets/tiles/fraud-light.svg" width="404" alt="Fraud Monitor: catches suspicious payments as they happen"></picture></a>&nbsp;
<a href="https://github.com/Sumukh-2006/InternTrack"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/tiles/interntrack-dark.svg"><img src="assets/tiles/interntrack-light.svg" width="404" alt="InternTrack: campus placements, from application to offer"></picture></a>
<a href="https://github.com/Sumukh-2006/MicroCrate"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/tiles/microcrate-dark.svg"><img src="assets/tiles/microcrate-light.svg" width="404" alt="MicroCrate: a tiny Docker, built from raw system calls"></picture></a>&nbsp;
<a href="https://github.com/Sumukh-2006/GigKavach"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/tiles/gigkavach-dark.svg"><img src="assets/tiles/gigkavach-light.svg" width="404" alt="GigKavach: income cover for gig workers in bad weather"></picture></a>
<a href="https://github.com/Sumukh-2006/Structural-Containment-in-LLM-Multi-Agent-Systems"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/tiles/containment-dark.svg"><img src="assets/tiles/containment-light.svg" width="404" alt="Agent Containment: stops one hacked AI agent infecting the rest"></picture></a>&nbsp;
<a href="https://github.com/Sumukh-2006/PathSnap"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/tiles/pathsnap-dark.svg"><img src="assets/tiles/pathsnap-light.svg" width="404" alt="PathSnap: turns messy GPS into the road really driven"></picture></a>
<a href="https://github.com/Sumukh-2006/CommitCraft"><picture><source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/tiles/commitcraft-dark.svg"><source media="(max-width: 640px)" srcset="assets/tiles/commitcraft-light.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/tiles/commitcraft-wide-dark.svg"><img src="assets/tiles/commitcraft-wide-light.svg" width="816" alt="CommitCraft: a working Git that can clone, merge and push"></picture></a>

**Want the engineering details?** Open a file.

<details>
<summary><code>cat fraud-monitor.md</code>&nbsp; live payments scored within seconds, even when parts of the cluster fail</summary>
<br>

Kafka feeds Spark, which scores each payment with fixed rules, a trained model and an account graph, then stores the result in Iceberg tables on HDFS. **[Try the demo](https://dist-fraudwatch.vercel.app/)**

- Flags 86% of fraud, against 26% with rules alone, at 6.3 false alerts per 1,000 honest payments (synthetic data)
- 0 of 5,000 results changed in each of 7 failure tests, and again after one of 3 Azure machines was switched off
- Keeps up with 500 payments a second on one 4-core machine, and ran for 24 hours on Azure and 37 hours on a laptop with no restarts
- **My part:** version 2, after building the storage, Spark executors, verifier and dashboard for version 1 in a team of 3

</details>

<details>
<summary><code>cat interntrack.md</code>&nbsp; campus placements, with search that understands meaning</summary>
<br>

Student, recruiter and placement cell portals in Next.js. PostgreSQL with pgvector holds the core records, and MongoDB holds documents and reviews. Team of 2. **[Try the demo](https://interntrack-sumukh.vercel.app)** · **[Watch the video](https://github.com/Sumukh-2006/InternTrack#watch-it-in-under-a-minute)**

- Students describe the work they want, and an AI model inside the app finds the closest roles
- The right role came first in 20 of 22 reworded searches, against 1 with exact words (a small check on sample postings)
- Row locks settle competing offers, and triggers block clashing interviews
- Recommendations blend skill coverage (60%) with pgvector similarity (40%)
- 120 automated tests, including students racing for the same seat

</details>

<details>
<summary><code>cat microcrate.md</code>&nbsp; a container runtime in C, with its own Linux kernel module</summary>
<br>

Each container gets private processes, files and network, a system call filter and a memory limit. **[Try it in your browser](https://microcrate.vercel.app/)** · **[Watch the video](https://github.com/Sumukh-2006/MicroCrate#watch-how-it-works)**

- Whole-container memory limits, `exec` into running containers, a 39-call filter and shared copy-on-write file systems
- Fixed a bug that silently switched off memory limits on busy containers within a second
- 72 automated checks, run inside a real Ubuntu kernel on every push
- The website runs a real Linux machine in the page, where you can try to break out of a container

</details>

<details>
<summary><code>cat gigkavach.md</code>&nbsp; a disruption score for every pin code, every 5 minutes</summary>
<br>

Weather, air quality, news and government alerts become a score that decides when a delivery rider should be paid, with no claim form. **[Try the demo](https://gigkavach-live.vercel.app)** · **[Watch the video](https://github.com/Sumukh-2006/GigKavach#watch-it-in-96-seconds)**

- Start a pretend storm and watch the claims, fraud checks, payouts and messages happen in about ten seconds
- Redis, the main database or a worker can stop in the middle of a storm, and nobody is paid twice
- Riders use a Telegram bot in five languages; doubtful claims go to a person, with the reason
- XGBoost works out the amount. The bank is pretend, and the models are trained on made-up data
- **My part:** version 2, after building the backend, score engine and payout API for the hackathon version in a team of 4

</details>

<details>
<summary><code>cat commitcraft.md</code>&nbsp; a Git-compatible version control system in C, tested against Git itself</summary>
<br>

It reads and writes Git's own file format, so both programs can work on the same repository. **[Try it in your browser](https://commitcraft-git.vercel.app/)** · **[Watch the video](https://github.com/Sumukh-2006/CommitCraft#watch-it)**

- Three-way merges, delta-compressed packs, and clone, fetch and push over HTTP
- 37,440 random steps run in both programs gave the same commit ids, index and status
- Stopped at each of 109 write steps, and the repository was never left broken
- The website runs the same C code in the browser, with a terminal, a live commit tree and a crash you can cause yourself

</details>

<details>
<summary><code>cat agent-containment.md</code>&nbsp; cutting the loops a hacked agent spreads through</summary>
<br>

Finds the smallest set of agents to cut off so a compromise cannot keep circulating. Team research at the CCBD-CDSAML Lab.

- Compared with 9 other policies over 2,000 simulated runs
- Protocol model checked in TLA+ on 4 example network shapes

<img src="assets/containment.svg" width="100%" alt="Animation: a compromised agent, the agents it can reach, the cycles among them, and the smallest set that is cut off to break those cycles">

</details>

<details>
<summary><code>cat pathsnap.md</code>&nbsp; five map-matching methods, one fair test</summary>
<br>

Works out which roads a vehicle really used from a noisy GPS trail. Hackathon project, team of 3.

- The best two methods matched 99.3% of road distance correctly on 10 test drives

</details>

## `~ $ cat stack.txt`

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/toolbox-phone-dark.svg">
  <source media="(max-width: 640px)" srcset="assets/toolbox-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/toolbox-dark.svg">
  <img src="assets/toolbox-light.svg" width="100%" alt="Backend: FastAPI, Node.js, Next.js, REST APIs, JWT, Redis. Data: PostgreSQL, MongoDB, pgvector, Kafka, Spark, GraphFrames, Iceberg, HDFS. Languages: Python, C++, C, JavaScript, SQL. Tools: Git, GitHub Actions, Docker, Azure, GoogleTest, scikit-learn, XGBoost.">
</picture>

## `~ $ open portfolio`

<a href="https://sumukhshandilya.vercel.app/#contact-me"><picture><source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/signoff-phone-dark.svg"><source media="(max-width: 640px)" srcset="assets/signoff-phone-light.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/signoff-dark.svg"><img src="assets/signoff-light.svg" width="100%" alt="Got a hard problem? Send it over. Signed, Sumukh. Opens my contact details."></picture></a>
