# Event Seating Planner

**AAIN-7001 – Foundations of Artificial Intelligence | Fall 2026**  
**Team:** Mario Mousa and Denisha Singh

## About the Project

Our Event Seating Planner uses a **Constraint Satisfaction Problem (CSP)** to assign guests to tables. The challenge is to find a seating arrangement that follows all mandatory rules while trying to satisfy as many guest preferences as possible.

We compare three approaches:

1. **Greedy First-Fit (baseline):** Places each guest at the first valid table. It does not go back to change earlier decisions.
2. **Plain Backtracking:** Tries different table assignments and goes back when a choice leads to a dead end.
3. **Backtracking with MRV + Forward Checking:** Uses Minimum Remaining Values (MRV), the Degree Heuristic to break ties, and Forward Checking to reduce the search space.

Our main question is: **How do these algorithms compare in finding valid seating plans, using time efficiently, and satisfying guest preferences?**

## How We Formulate the CSP

- **Variables:** The guests.
- **Domains:** The available tables for each guest.
- **Assignment:** Each guest must be assigned to exactly one table.

### Hard Constraints

Every valid seating plan must follow these rules:

- **Capacity:** A table can seat at most 8 guests.
- **Together:** Two specified guests must share a table.
- **Apart:** Two specified guests must sit at different tables.
- **Fixed:** A specified guest must sit at a particular table.

A solution is valid only when **all guests have a table and all hard constraints are satisfied**.

### Soft Preferences

Some pairs of guests would *prefer* to sit together. These are not mandatory, so they cannot override a hard constraint.

Each satisfied preference gives **1 point**. A higher score means a better seating plan, as long as the plan is valid.

## Algorithms and Search Modes

The user can run one algorithm or compare all three on the **same generated scenario**.

We implemented the two search modes recommended by our professor:

| **Mode**                      | **Goal**                                                                                                                                         |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Find First Valid Solution** | Stop as soon as a complete seating plan satisfies all hard constraints.                                                                          |
| **Optimize Preferences**      | Keep looking for a better valid seating plan, save the best one found, and stop when the maximum score is reached, the search is exhausted (for Backtracking), or the time limit is reached. |

How optimization works in each algorithm:

- **Greedy Optimize:** Still places guests one at a time without backtracking. It tries different guest/table orders with random restarts, prefers the table of an already-seated preferred guest when possible, and keeps the best valid result.
- **Backtracking Optimize:** Continues exploring complete valid assignments and saves the one with the highest preference score.
- **MRV + Forward Checking Optimize:** Continues searching with MRV, Degree Heuristic, and Forward Checking. It also tries tables that satisfy preferences with already-seated guests first.

**Time limit:** Optimization runs use a **10-second limit per algorithm**. Backtracking and MRV + Forward Checking also use this limit in First Valid mode. The basic Greedy First-Fit baseline usually finishes quickly and does not have an internal timer.

We report these results:

- **Solved:** Found a valid solution and finished without reaching the time limit.
- **Solved (limit):** Found a valid solution, but reached the time limit while looking for a better one.
- **Timeout:** Reached the time limit without finding a valid solution.
- **Failed:** Greedy could not complete its current seating plan.
- **No solution:** An exhaustive search finished without a valid solution.

A timeout or a Greedy failure **does not prove** that a scenario is impossible.

## Project Files

| File | Purpose |
| --- | --- |
| `README.md` | Project explanation, installation instructions, and reproduction steps. |
| `requirements.txt` | External packages and the exact versions used for the web application. |
| `main.py` | Interactive terminal interface for running and comparing the algorithms. |
| `app.py` | Interactive Streamlit web application with seating diagrams and live algorithm results. |
| `pages/1_Evaluation_Results.py` | Evaluation dashboard that reads the saved experiment results. |
| `scenarios.py` | Generates reproducible seating scenarios. |
| `constraints.py` | Checks hard constraints and counts satisfied preferences. |
| `greedy.py` | Implements Greedy First-Fit and Greedy Optimize. |
| `backtracking.py` | Implements Plain Backtracking in both search modes. |
| `mrv_fc.py` | Implements Backtracking with MRV, Degree Heuristic and Forward Checking. |
| `evaluation.py` | Runs all 162 feasible-scenario experiments and generates the results CSV. |
| `evaluation_results.csv` | Experiment results used in the report and evaluation dashboard. |
| `test_infeasible.py` | Runs the three intentionally infeasible scenarios in both search modes. |

## Installation and How to Run

### Requirements

The project was developed and tested using **Python 3.12.10**.

The terminal version, algorithms, scenario generator, and evaluation scripts only use Python's standard library. No extra Python packages are required to run them.

The graphical application and evaluation dashboard use these packages:

| Package | Version | Purpose |
| --- | --- | --- |
| Streamlit | 1.67.0 | Web interface |
| pandas | 3.1.1 | Reading and processing the results CSV |
| Altair | 6.3.0 | Evaluation charts |

These versions are listed in `requirements.txt`.

### Getting started

1. Extract the submitted ZIP into a folder of your choice.
2. Open a terminal in the extracted project folder (the folder containing `main.py`, `app.py`, and `README.md`).
3. Check your Python installation:

```bash
python --version
```

The project can be run in **two ways**, described below. Both interfaces use the same CSP formulation, scenario generator and search algorithms.

If you prefer to use the web application, install its dependencies first:

```bash
python -m pip install -r requirements.txt
```

This also installs the necessary package dependencies automatically. Creating a virtual environment is optional but recommended if you want to keep the project dependencies separate from other Python projects.

### Option 1 — Run the terminal version

```bash
python main.py
```

Follow the on-screen prompts to choose the event size, constraint level, algorithm (or Compare All), search mode and random seed. The default seed is **42**.

The terminal version includes a small 6-guest demo as well as the three event sizes used in the evaluation.

| Event | Guests | Tables | Capacity per table |
| --- | ---: | ---: | ---: |
| Demo (terminal only) | 6 | 2 | 8 |
| Small | 12 | 2 | 8 |
| Medium | 24 | 3 | 8 |
| Large | 36 | 5 | 8 |

After execution, the terminal displays the algorithm results, execution time, assignment attempts, preference satisfaction, and seating arrangements when a valid solution is found. Compare All runs the algorithms on the same generated scenario.

### Option 2 — Run the graphical application (Streamlit)

Install the packages from the project folder if you have not already done so:

```bash
python -m pip install -r requirements.txt
```

Then start the application:

```bash
python -m streamlit run app.py
```

Streamlit opens the application in your web browser (or displays a local URL in the terminal). Keep the terminal running while using the application. Press Ctrl+C in the terminal to stop it.

The sidebar gives access to two pages:

**Event Seating Planner**

1. Select an event size: 12, 24, or 36 guests.
2. Select a constraint level: Low, Medium, or High.
3. Choose an algorithm, or choose Compare All.
4. Enter a random seed (default: 42).
5. Choose Find First Valid Solution or Optimize Preferences.
6. Click Run Seating Planner.

The page runs the actual algorithms and displays the results, a comparison table when Compare All is selected, and circular seating diagrams for valid solutions. View Scenario Details shows the generated constraints and soft preferences. Guest numbers in the diagrams correspond to the guest identifiers in the scenario.

**Evaluation Results**

This page contains the evaluation charts and a table for exploring the saved experimental results. It reads the included `evaluation_results.csv` file. It does **not** run the 162 experiments again or use example data to generate the reported results.

### Example to try

Use the following settings in either interface to reproduce the feasible scenario prepared for our final presentation:

| Setting | Value |
| --- | --- |
| Event size | 24 guests |
| Constraint level | Medium |
| Algorithm | Compare All |
| Search mode | Find First Valid Solution |
| Random seed | 42 |

In the saved evaluation, Greedy First-Fit failed to find a valid solution, Plain Backtracking succeeded after 2,769 assignment attempts, and MRV + Forward Checking succeeded after 24 attempts. Both successful algorithms satisfied 3 out of 4 preferences. Execution times may differ across computers.

## How We Generate Scenarios

We use `generate_scenario()` in `scenarios.py` to create guests, tables, hard constraints and soft preferences automatically.

The generator first creates a reference seating arrangement and then builds **compatible hard constraints**. This guarantees that each automatically generated scenario has at least one valid solution. The reference seating arrangement is not given to the algorithms.

The Low, Medium and High levels control the number of hard constraints. The random seed controls the generated scenario so that the same event size, constraint level and seed can be reproduced. Each satisfied soft preference is worth one point.

No external dataset or download is required. All test scenarios are generated by the included code, and the results CSV from our evaluation is included in the submission.

## Reproduce the Evaluation

### 1. Generate the results CSV

From the project folder, run:

```bash
python evaluation.py
```

The `evaluation.py` script automatically generates the test scenarios using `scenarios.py`, runs the three algorithms in both search modes, measures their performance, and saves one row per run in **`evaluation_results.csv`**.

The experimental setup is:

| Factor | Values |
| --- | --- |
| Event sizes | 12, 24, 36 guests |
| Constraint levels | Low, Medium, High |
| Random seeds | 42, 43, 44 |
| Algorithms | Greedy, Plain Backtracking, MRV + Forward Checking |
| Search modes | Find First Valid Solution, Optimize Preferences |
| Search time limit | 10 seconds per applicable run |

The total of 162 runs comes from:

- 3 event sizes × 3 constraint levels × 3 seeds = **27 feasible scenarios**.
- 27 scenarios × 3 algorithms = **81 runs per search mode**.
- 81 runs × 2 search modes = **162 runs in total**.

All algorithms receive the same scenario for each combination of event size, constraint level and seed, making the comparison consistent. The 6-guest terminal demo is not part of this evaluation.

**Important:** Running `evaluation.py` overwrites `evaluation_results.csv`. The CSV included with the submission contains the results used for our evaluation and report. Keep a copy if you want to preserve those exact results before rerunning the script. Some runs use the full 10-second limit, so the complete evaluation may take several minutes.

### 2. Understand the CSV columns

| CSV column | Meaning |
| --- | --- |
| `guests` | Number of guests in the event. |
| `level` | Constraint level: low, medium or high. |
| `seed` | Random seed used to generate the scenario. |
| `algorithm` | Algorithm being evaluated. |
| `mode` | Search mode: `first_valid` or `optimize`. |
| `valid` | Whether a complete solution satisfying all hard constraints was found. |
| `preferences` | Number of soft preferences satisfied by the returned solution; unsuccessful runs are excluded from preference averages. |
| `total_preferences` | Total soft preferences in the scenario. |
| `attempts` | Number of guest-to-table assignment attempts during the run. |
| `time` | Total execution time of the run, in seconds. |
| `timed_out` | Whether the search reached its time limit. |

### 3. View the evaluation results

To visualize either the included results or newly generated results, start Streamlit:

```bash
python -m streamlit run app.py
```

Select **Evaluation Results** in the sidebar. The dashboard reads the current `evaluation_results.csv` and calculates the charts from its contents. The CSV must remain in the main project folder.

The random seeds reproduce the generated scenarios. However, execution time and outcomes for searches that reach the time limit may differ on other hardware. The included CSV provides the exact recorded results used in the report.

### 4. Run the intentionally infeasible tests

```bash
python test_infeasible.py
```

This script tests three deliberately impossible scenarios with all three algorithms and both search modes, for **18 additional runs**. These tests are separate from the 162 feasible-scenario runs and are not included in `evaluation_results.csv`. Greedy Optimize can use the full 10-second limit in each infeasible case.

Together, our evaluation covers **30 scenarios and 180 runs**.

## Evaluation and Results

We use the following metrics:

- **Success rate:** number of runs returning a valid solution divided by the total runs in the group.
- **Preference satisfaction:** percentage of soft preferences satisfied in a valid returned solution. Averages are calculated only over successful runs.
- **Execution time:** elapsed time in seconds. In First Valid mode this is time until a solution or termination; in Optimize mode it includes the search for better solutions.
- **Assignment attempts:** number of guest-to-table assignments tried. Forward Checking also performs domain checks, which are reflected in runtime rather than counted as assignment attempts.
- **Timeout status:** distinguishes searches limited by time from searches that finish without a solution.

The following tables summarize the included `evaluation_results.csv`.

### Success Rate

A successful run finds a complete assignment that satisfies **all hard constraints**.

| **Algorithm**          | **First Valid**  | **Optimize Preferences** |
| ---------------------- | ---------------- | ------------------------ |
| Greedy                 | 6/27 (22.2%)     | 26/27 (96.3%)            |
| Plain Backtracking     | 20/27 (74.1%)    | 20/27 (74.1%)            |
| MRV + Forward Checking | **27/27 (100%)** | **27/27 (100%)**         |

In **First Valid** mode, the success rates by event size were:

| **Algorithm**          | **12 guests** | **24 guests** | **36 guests** |
| ---------------------- | ------------- | ------------- | ------------- |
| Greedy                 | 5/9           | 1/9           | 0/9           |
| Plain Backtracking     | 9/9           | 8/9           | 3/9           |
| MRV + Forward Checking | **9/9**       | **9/9**       | **9/9**       |

### Preference Satisfaction in Optimize Mode

Among runs that found a valid solution, the average percentage of soft preferences satisfied was:

| **Algorithm**          | **Average preferences satisfied** | **Perfect scores** |
| ---------------------- | --------------------------------- | ------------------ |
| Greedy Optimize        | 89.7%                             | 18                 |
| Plain Backtracking     | 83.3%                             | 13                 |
| MRV + Forward Checking | 78.4%                             | 15                 |

**Important:** These averages include **only successful runs**, so they are not direct overall rankings. The algorithms solved different numbers of scenarios, and a good preference score does not replace the need for a valid solution.

### What We Learned

- **MRV + Forward Checking was the most reliable** at finding a valid seating plan in our tested scenarios.
- **Greedy First-Fit was fast but often failed** because it could not reconsider previous choices.
- **Plain Backtracking struggled on larger scenarios** and sometimes reached the 10-second limit before finding a solution.
- **Greedy Optimize often achieved high preference scores**, but it uses random restarts and preference-aware table ordering, so it is different from the simple First-Fit baseline.
- Finding **a valid solution** and finding **a high-quality solution** are different goals.

These findings describe our **tested scenarios**; they do not prove that one algorithm is always best. Forward Checking performs additional checks that are reflected in execution time but not counted as assignment attempts, so attempt counts are not identical measures of work across algorithms.

### Intentionally Infeasible Scenarios

We also tested three situations where no valid arrangement exists:

1. **Together and Apart conflict:** The same two guests must sit together and apart.
2. **Capacity conflict:** Three guests must sit together, but each table holds only two guests.
3. **Fixed table conflict:** Two guests must sit together but are fixed to different tables.

Each case was tested with **three algorithms × two modes = 18 runs**. None returned an invalid seating plan. Backtracking and MRV + Forward Checking finished these small exhaustive searches without a solution. Greedy Optimize reached its 10-second limit without finding one.

## Final Presentation

The Streamlit application supports the presentation of the problem, CSP formulation, algorithms and evaluation results through a live seating demonstration and the evaluation dashboard.

The main goal is to explain **what worked, what did not work, and what we learned** from comparing the algorithms.
