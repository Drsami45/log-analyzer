# Secure Cloud Log Analyzer with MapReduce

An enterprise-grade, web-based centralized log analytics engine built using **FastAPI**, **Python Multiprocessing**, and **Neon DB (PostgreSQL)**. This application processes large, raw system log datasets in parallel using a custom MapReduce data workflow to isolate critical system error frequencies and traffic peaks while keeping data pipelines secure.

---

## 🚀 Live Deployment & Infrastructure
* **Public Web URL:** [Insert your live Railway URL here, e.g., https://secure-log-analyzer.up.railway.app]
* **Hosting Provider:** Hosted continuously on **Railway** via automated branch tracking pipelines.
* **Database Management:** Built utilizing a highly resilient serverless cloud database instance on **Neon DB**.

---

## 🏗️ Core Application Architecture

The system replaces standard sequential file iterations with an asynchronous, distributed "divide and conquer" computation logic pattern:

1. **Online Web Interface:** Built via FastAPI to handle raw log multi-part stream uploads securely.
2. **Parallel MapReduce Processing Engine:** Uses native system CPU sub-cores to mimic a distributed workflow:
   * **Split:** Divides incoming massive log strings into smaller independent line-chunks based on available core counts.
   * **Map:** Concurrent child workers map chunks dynamically to emit intermediate `(key, value)` metadata blocks matching HTTP status codes or timestamps.
   * **Shuffle & Sort:** Systematically reorganizes the mapped arrays, collecting identical transaction event keys into grouped datasets.
   * **Reduce:** Concurrently reduces the grouped data vectors into singular integer counts tracking systemic health metrics.
3. **Persistence Layer:** Automatically maps structured analytical summaries directly to transactional serverless database layers over secure SSL/TLS sockets.

---

## 🔒 Security & Secrets Management

Security architecture is deeply integrated from the ground up:
* **Identity & Access Management (IAM):** The metrics control dashboard and system log uploads are restricted via integrated **HTTP Basic Access Control**. Access keys are validated at the container runtime level.
* **Secrets Isolation:** Database network credential parameters and administrator credentials are entirely isolated from the codebase using decoupled dynamic runtime environmental variables.
* **Version Control Hardening:** Local tracking environments implement strict `.gitignore` filters preventing private runtime variables (`.env`) from accidental public repository inclusion.

---

## 📁 Repository Structure
```text
secure-log-analyzer/
├── app/
│   ├── main.py          # FastAPI application server, API routing, & initialization loops
│   └── mapreduce.py     # Parallel execution framework (Split -> Map -> Shuffle -> Reduce)
├── .env                 # Local sensitive connection strings (Excluded from commits)
├── .gitignore           # Version control configuration exclusions
├── requirements.txt     # Python dependency configuration file
└── README.md            # Comprehensive project documentation architecture
