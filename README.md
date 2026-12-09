# Factory Simulation AI
### Building a smarter way to plan production and manage material supply

> A Generative AI for Industry 4.0 project — exploring how software, data and intelligent decision-making can help a factory respond to changing operational conditions.

## 1. Why I Started This Project

Imagine planning an entire factory's production schedule on Monday, only to discover on Tuesday that a machine has broken down, a supplier is delayed, a new urgent order has arrived, or a material requirement has changed.

Your original plan may no longer work.

This is the main problem behind my Capstone 3 project.

I was given a factory simulation environment for a fictional electronics manufacturer, **Kenari Electronics Sdn Bhd**. The factory produces different electronic products through six production stations, with different capacities, processing times, material requirements and supplier lead times.

The challenge was not simply to calculate how many products to manufacture.

I needed to understand how production planning and material procurement depend on each other, how unexpected events affect factory operations, and how a planner can make better decisions when information changes.

A good plan must consider:

- Which customer orders should be prioritised?
- Which production stations have enough capacity?
- Are materials available when production needs them?
- Which supplier can deliver on time?
- Should a purchase be expedited?
- What happens when a machine breaks down or a supplier announces a delay?
- Which decisions should be reviewed by a human before execution?

I wanted to build a system that could bring these different pieces of information together and make factory planning easier to understand.

## 2. What I Wanted to Build

My goal was to develop an **AI-assisted factory decision-support system** that connects the factory simulator, planning logic, operational messages and a user-friendly dashboard.

Instead of asking a planner to inspect raw JSON responses and calculate everything manually, the system organises operational information into useful recommendations.

The system focuses on two important planning areas:

**Production planning**

- Organising production runs based on open customer orders.
- Considering product routing and station capacity.
- Accounting for available work-in-progress (WIP) and materials.
- Respecting production constraints and order priorities.

**Material planning and procurement**

- Calculating material requirements from the Bill of Materials (BOM).
- Considering stock and incoming purchase orders.
- Comparing supplier lead times and purchasing costs.
- Recommending purchase quantities and whether expediting is needed.
- Identifying procurement risks that require human attention.

The objective is not to replace factory planners. It is to give them better information so they can make more informed decisions.

## 3. How I Approached the Problem

I divided the project into smaller components instead of trying to build everything in one large program.

### Step 1 — Understand the factory environment

First, I explored the simulator and its API.

I needed to understand the factory's structure, including:

- Six production stations (S1–S6).
- Product routing and processing times.
- Bill of Materials (BOM).
- Material stock and incoming purchase orders.
- Supplier information and lead times.
- Customer orders, due dates and work-in-progress.
- Operational messages and factory events.

The simulator provides two important sources of information:

- `/master` — factory configuration, products, routing, BOM, materials and suppliers.
- `/briefing` — current factory conditions, orders, inventory, station status and incoming messages.

Understanding these data structures was the foundation of my planning engine.

### Step 2 — Connect to the factory simulator

I created a Python API client in `planner/client.py` to communicate with the Flask simulator.

This separates API communication from the planning logic.

The client retrieves factory information and supports dry-run requests, allowing me to test proposed production and purchase plans without committing them to the simulator.

### Step 3 — Build the production planning logic

I developed the production planning component in `planner/production.py`.

The planner considers:

- Order priorities and due dates.
- Product routing through the production stations.
- Station capacity and setup time.
- Available materials.
- Work-in-progress from previous stations.
- Production quantity buffers and estimated scrap.

The purpose is to generate production runs that respect the factory's operational constraints.

### Step 4 — Build the material and procurement logic

Next, I developed `planner/materials.py`.

This component calculates material requirements using the BOM and considers current stock and incoming purchase orders.

It evaluates supplier options using lead times, costs, minimum order quantities and order multiples.

It also identifies situations where materials cannot arrive in time or no suitable supplier is available.

Purchase recommendations are consolidated to make the proposed purchasing plan easier to review.

### Step 5 — Understand operational messages

One of the interesting challenges was that not every important factory update arrives in a structured format.

Some information is hidden inside ordinary messages, such as:

- Machine breakdown notifications.
- Supplier delivery delays.
- BOM changes.
- Quality holds.
- Yield drops.
- New or changed customer orders.

I developed `planner/message_parser.py` to classify incoming messages into structured event information.

The system also identifies messages that are uncertain or require human review.

This is important because a planning system should not blindly trust every incoming message or make operational decisions without checking the information.

### Step 6 — Bring the decision-making components together

I created `planner/engine.py` to coordinate the different components.

The decision engine:

1. Retrieves the latest factory briefing and master data.
2. Reads and classifies incoming messages.
3. Identifies situations requiring human review.
4. Generates a production plan.
5. Generates material and purchase recommendations.
6. Identifies procurement alerts.
7. Consolidates purchase recommendations.
8. Sends proposed plans for simulator dry-run validation.
9. Produces a structured decision-support report.

This gives the application one central place to organise its planning results.

### Step 7 — Build the dashboard

The simulator does not provide a graphical interface for factory planners, so I built one using Streamlit.

I wanted the information to be easier to explore without requiring users to understand the simulator's raw API responses.

The dashboard contains six main pages:

| Page | Purpose |
|---|---|
| Dashboard | Overview of factory conditions, orders, stock and operations. |
| Production | View production plans, station capacity and dry-run results. |
| Materials | Review material requirements, supplier recommendations and purchase dry-runs. |
| Machine Monitoring | View station status and capacity utilisation. |
| Events & Alerts | Review incoming messages, classifications and human-review flags. |
| AI Reports | View structured decision-support reports and results. |

I also implemented a shared staff access token for the Streamlit interface.

## 4. System Architecture

The project separates the simulator, API communication, planning logic and user interface.

```text
             Factory Simulator
                  Flask
                   |
          REST API Endpoints
                   |
             planner/client.py
                   |
          FactoryDecisionEngine
              planner/engine.py
                   |
       +-----------+-----------+
       |           |           |
   Production   Materials   Message
    Planner     Planner     Parser
       |           |           |
       +-----------+-----------+
                   |
          Dry-run Validation
                   |
          Decision-Support
               Results
                   |
          Streamlit Frontend
                   |
       +-----------+-----------+
       |           |           |
    Dashboard  Operations   AI Reports
```

The main design decision was to keep planning calculations in Python rather than placing all decision-making inside the user interface.

This makes the components easier to test, understand and maintain.

## 5. Project Structure

```text
factory-sim/
│
├── app/
│   ├── master.py
│   ├── server.py
│   └── sim.py
│
├── frontend/
│   ├── auth.py
│   ├── streamlit_app.py
│   └── pages/
│       ├── 2_Production.py
│       ├── 3_Materials.py
│       ├── 4_Machine_Monitoring.py
│       ├── 5_Events_Alerts.py
│       └── 6_AI_Reports.py
│
├── planner/
│   ├── __init__.py
│   ├── client.py
│   ├── engine.py
│   ├── materials.py
│   ├── message_parser.py
│   └── production.py
│
├── history/
│   ├── maintenance_history.csv
│   ├── orders_history.csv
│   └── supplier_history.csv
│
├── scenarios/
│   ├── practice1.json
│   └── practice2.json
│
├── tests/
│   ├── test_connection.py
│   ├── test_consistency.py
│   ├── test_engine_procurement_alert.py
│   ├── test_materials.py
│   ├── test_message_parser.py
│   ├── test_planner.py
│   ├── test_purchase_dry_run.py
│   └── test_shortage_detection.py
│
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── baseline_client.py
```

### What are the important folders?

- `app/` — The provided factory simulator and its API.
- `planner/` — My production, procurement, message parsing and decision-engine implementation.
- `frontend/` — The Streamlit dashboard and its individual pages.
- `history/` — Historical factory, supplier and maintenance data.
- `scenarios/` — Practice scenarios used to test the simulator.
- `tests/` — Test scripts for API connectivity, planning, procurement, message parsing and other scenarios.

## 6. Technology Used

| Technology | How I used it |
|---|---|
| Python | Main programming language and planning logic. |
| Flask | Factory simulator API. |
| Streamlit | Interactive dashboard and user interface. |
| Pandas | Working with structured data where needed. |
| Requests | Communicating with the simulator API. |
| Python-dotenv | Loading environment variables and secrets. |
| Docker | Containerisation support. |
| Git & GitHub | Version control and project management. |

## 7. Testing and Results

I did not want to rely only on whether the application could open successfully.

I also tested the planning components and different operational situations.

Some of the checks I performed included:

- Testing connectivity with the factory simulator.
- Checking production plan generation against station capacity.
- Testing material requirements and purchase recommendations.
- Checking purchase plan consolidation.
- Testing message classification for different event types.
- Testing situations where no supplier is available.
- Testing procurement alerts and human-review flags.
- Running dry-run validation against the simulator.

### Results from my development tests

| Test area | Observed result |
|---|---|
| Production planning | 34 proposed production runs in the tested briefing. |
| Material recommendations | 72 recommendations generated in the tested run. |
| Purchase consolidation | 41 consolidated purchase lines. |
| Expedite recommendations | 7 expedited purchase lines. |
| Simulator production dry-run | No warnings in the tested scenario. |
| Message classification | 9 event-classification scenarios passed. |
| Automated pytest suite | 6 tests passed. |

These are results from my development test runs, not guaranteed performance for every possible factory scenario.

## 8. What I Learned

This project helped me understand that building an AI-assisted system is not just about connecting a language model to an application.

The more important part is understanding the problem, the data, the constraints and the decisions that the system needs to support.

Some of my biggest learning points were:

**1. Planning problems are connected.**

Production and procurement cannot be treated as completely separate activities. A production schedule depends on whether materials are available, while procurement depends on what production is expected to consume.

**2. Real operational information is not always structured.**

A machine breakdown or supplier delay may arrive as a normal message rather than a database record. Extracting useful information from these messages is an important part of decision-making.

**3. Business rules still matter.**

AI-assisted systems need reliable calculations and validation. Production capacity, BOM quantities, lead times and order constraints should not be left to unsupported assumptions.

**4. Human review is important.**

Not every situation should be handled automatically. When information is unclear or a procurement problem is detected, the system should make the issue visible so a human can review it.

**5. A useful system needs a good interface.**

Even if the backend produces useful calculations, planners still need to understand the results. This is why I built a dashboard rather than leaving the output as JSON.

## 9. Safety and Current Limitations

I designed the current implementation to support decision-making without automatically executing real-world factory actions.

- Production plans are tested using simulator dry-run requests.
- Purchase plans are tested using simulator dry-run requests.
- No actual production plans or purchases are submitted by the decision engine.
- Human-review flags identify messages and procurement situations that need attention.
- The shared staff token protects access through the Streamlit login interface.

There are also areas that can be developed further:

- Automatic replanning when new events arrive.
- More advanced demand forecasting using historical data.
- Live event notifications and before-and-after plan comparisons.
- More detailed multi-day material availability analysis.
- Live sensor integration and predictive maintenance.
- Stronger production-grade authentication and API security.
- More comprehensive evaluation of planning cost, on-time delivery and response time.

I consider these important future improvements rather than claiming they are already completed.

## 10. How to Run the Project

### Prerequisites

- Python 3.11 or a compatible Python environment.
- Conda (optional, if you prefer environment management).
- Git.
- Access to the project repository.

### Step 1 — Clone the repository

```bash
git clone https://github.com/Amieras/factory-simulation-ai.git
cd factory-simulation-ai
```

### Step 2 — Create the environment

```bash
conda create -n genai python=3.11 -y
conda activate genai
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Configure environment variables

Create your local `.env` file based on `.env.example`.

Set your own staff access token:

```env
STAFF_ACCESS_TOKEN=your_own_secret_token
```

Do not upload your actual `.env` file to GitHub.

### Step 5 — Start the factory simulator

Open your first terminal:

```bash
python app/server.py
```

The simulator should be available at:

```text
http://127.0.0.1:8090
```

Keep this terminal running.

### Step 6 — Start the Streamlit dashboard

Open another terminal:

```bash
conda activate genai
cd factory-simulation-ai
streamlit run frontend/streamlit_app.py
```

Open the local URL displayed by Streamlit in your browser.

### Step 7 — Explore the application

Sign in using the staff access token you configured, then explore the dashboard, production planning, materials, machine monitoring, events and reports pages.

## 11. Final Thoughts

This project started with a factory simulation and a planning problem that looked simple at first: decide what to produce and what materials to buy.

As I worked through it, I realised that the difficult part was understanding how everything connects.

A change in one area can affect another. A delayed supplier can affect material availability. A material shortage can affect production. A production delay can affect customer orders.

My approach was to break the problem into smaller components, build the planning logic, connect everything through an API and make the results easier to understand through a dashboard.

I am still exploring how AI can improve industrial decision-making, but this project gave me practical experience in Python development, API integration, planning algorithms, structured data, testing, application design and the importance of human oversight.

**My main takeaway:** A useful AI system should not only produce an answer. It should help people understand the problem, see the available options and make better decisions.

---

**Project:** Capstone 3 — Generative AI for Industry 4.0  
**Organisation:** Kenari Electronics Sdn Bhd (fictional factory simulation)  
**Repository:** https://github.com/Amieras/factory-simulation-ai