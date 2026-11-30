## `~ $ whoami`

```text
Sumukh Shandilya
B.Tech Computer Science & Engineering, PES University, Bengaluru (2024 - 2028)
CGPA 9.34/10 · CNR Rao Scholarship (3 sem) · MRD Scholarship (1 sem)
Research Associate, CCBD-CDSAML Lab (Jul 2026 - present)
focus: machine learning · backend software engineering · data systems
```
<br>

<p align="center">
  <a href="https://portfolio-theta-eight-us9k095ceb.vercel.app/">Portfolio</a> .
  <a href="https://www.linkedin.com/in/sumukh-shandilya-2172393a1/">LinkedIn</a> ·
  <a href="https://leetcode.com/u/Sumukh_Shandilya/">LeetCode</a> ·
  <a href="https://github.com/Sumukh-2006?tab=repositories">All repositories</a>
</p>

<br>


<p align="center">
  <img src="assets/orbit.svg" width="100%" alt="Sumukh Shandilya at the centre, technologies in orbit and repositories passing as comets">
</p>

## `~ $ ls projects --pinned`

<img src="assets/project-map.svg" width="100%" alt="Map of five pinned projects">

| # | Project | In one line | Highlight |
|:-:|---|---|---|
| 01 | [**Fraud Monitor**](https://github.com/Sumukh-2006/Distributed-Fraud-Monitoring-System) | Near real-time distributed fraud detection | **0** mismatches on baseline |
| 02 | [**InternTrack**](https://github.com/Sumukh-2006/DBMS_Mini-Project) | Campus internship placement platform | **17**-table SQL schema |
| 03 | [**Hospital System**](https://github.com/Sumukh-2006/SE-Mini-Project_Team-H-12) | Role-based hospital workflows in the terminal | **32** GoogleTest cases |
| 04 | [**GigKavach**](https://github.com/Sumukh-2006/DEVTrails) | Parametric income protection for gig workers | Hackathon build |
| 05 | [**Agent Containment**](https://github.com/Sumukh-2006/Structural-Containment-in-LLM-Multi-Agent-Systems) | Containing compromised agents in multi-agent LLM systems | TLA+ model checked |

## `~ $ git log --projects`

<img src="assets/timeline.svg" width="100%" alt="Timeline of the pinned projects by first commit">

## `~ $ cat fraud-monitor.md`

**[Near real-time distributed fraud monitoring](https://github.com/Sumukh-2006/Distributed-Fraud-Monitoring-System)** · team of 3

```text
Kafka → Spark Structured Streaming → Iceberg on HDFS → Streamlit dashboard
```

<img src="assets/fraud-resilience.svg" width="100%" alt="Fraud Monitor scenarios: baseline with 1,990 decisions, 129 alerts and 0 mismatches; executor failure pass; data under 1 minute late accepted with no decision changed; master and driver failure pass after manual restart from the same checkpoint; data later than the watermark absent as expected">

- 2,000 transactions in, scored in 10-second micro-batches by 3 sliding-window rules and 1 stateless rule, plus a composite decision
- **My part:** HDFS and the Iceberg warehouse, the two Spark workers, the verifier, the Spark SQL endpoint and the Streamlit dashboard
- `PySpark` `HDFS` `Apache Iceberg` `Spark SQL` `Streamlit`

## `~ $ cat interntrack.md`

**[InternTrack](https://github.com/Sumukh-2006/DBMS_Mini-Project): internship placement platform** · team of 2

```text
student · recruiter · admin portals → Next.js route handlers
  → PostgreSQL + pgvector (core records)  ·  MongoDB (documents and reviews)
```

- 17-table PostgreSQL schema; applications, stage changes and offers run through stored procedures
- `SELECT ... FOR UPDATE` row locks for competing offers, triggers that block clashing interviews
- Recommendations blend skill coverage (60%) with pgvector similarity (40%) over 384-d keyword-based vectors, indexed with HNSW
- bcrypt password hashing, JWT in HttpOnly cookies, role-based access
- 40 database and HTTP tests, including concurrency scenarios
- `Next.js` `Node.js` `PostgreSQL` `pgvector` `MongoDB` `Docker Compose`

## `~ $ cat hospital-system.md`

**[Hospital Management System](https://github.com/Sumukh-2006/SE-Mini-Project_Team-H-12)** · team of 4, two sprints

```text
console UI → service layer (validation, permissions)
  → SQLite (prepared statements, transactions)
```

- Admin, receptionist and doctor roles; 15-minute appointment slots checked against availability and existing bookings
- 32 GoogleTest cases plus console checks; GitHub Actions runs the build, tests, cppcheck and Valgrind
- **My part:** login with salted SHA-256, role-based access control, three-attempt lockout, logout and parameterized SQL
- Academic scope: a console application, not a clinical system
- `C++17` `SQLite` `CMake` `OpenSSL` `GoogleTest`

## `~ $ cat gigkavach.md`

**[GigKavach](https://github.com/Sumukh-2006/DEVTrails): parametric income protection** · team of 4, hackathon project

```text
weather, air-quality and social signals → pin-code disruption index (every 5 min)
  → eligibility and fraud checks → payout calculation
```

- Built for delivery workers whose income drops during local disruptions
- Disruption Composite Index with layered fallbacks when live sources fail
- Payout amounts are modelled with XGBoost; the payment-gateway transfer is not implemented
- **My part:** backend and Disruption Composite Index engine, payout calculation API and NLP integration
- `FastAPI` `React` `PostgreSQL (Supabase)` `Redis` `XGBoost`

## `~ $ cat agent-containment.md`

**[Structural containment in LLM multi-agent systems](https://github.com/Sumukh-2006/Structural-Containment-in-LLM-Multi-Agent-Systems)** · team research

```text
runtime trust graph → strongly connected components → feedback vertex set → revoke
```

<img src="assets/containment.svg" width="100%" alt="Animation: a compromised agent, the agents it can reach, the cycles among them, and the minimum feedback vertex set that is revoked so the reachable graph becomes acyclic">

<!--
  Results chart: enable once data/containment_results.json is filled with verified numbers.
    python scripts/build_results.py     (refuses to render until the data is complete)
  then uncomment:
<img src="assets/containment-results.svg" width="100%" alt="Agent containment compared with nine baseline policies">
-->

- A graph-based method for containing a compromised agent by cutting the cycles it can spread through
- Simulator comparing the method against 9 baseline policies
- TLA+ models checked on 4 symbolic topology abstractions
- `Python` `NetworkX` `Pandas` `SciPy` `TLA+`

## `~ $ stats --languages`

<img src="assets/languages.svg" width="100%" alt="Languages by code lines added in my commits">

## `~ $ stats --activity`

<img src="assets/activity.svg" width="100%" alt="Commit activity across the five project repositories">

## `~ $ cat stack.txt`

| Area | Tools |
|---|---|
| Languages | Python, JavaScript, C++, C, SQL, HTML/CSS |
| Web and backend | React, Next.js, Node.js, FastAPI, REST APIs, JWT, PostgreSQL, MongoDB, pgvector, Neo4j, Redis |
| Engineering | Data structures and algorithms, OOP, debugging, GitHub Actions, Git, Docker, Claude Code |
| Data and ML | Kafka, PySpark Structured Streaming, Iceberg, HDFS, scikit-learn, XGBoost |

<sub>Activity, languages and orbit refresh daily via GitHub Actions (<code>scripts/</code>).</sub>
