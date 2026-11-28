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

| Mode | Goal |
| --- | --- |
| **Find First Valid Solution** | Stop as soon as a complete seating plan satisfies all hard constraints. |
| **Optimize Preferences** | Keep looking for a better valid seating plan, save the best one found, and stop when all preferences are satisfied or the time limit is reached. |

How optimization works in each algorithm:

- **Greedy Optimize:** Still places guests one at a time without backtracking. It tries different guest/table orders with random restarts, prefers the table of an already-seated preferred guest when possible, and keeps the best valid result.
- **Backtracking Optimize:** Continues exploring complete valid assignments and saves the one with the highest preference score.
- **MRV + Forward Checking Optimize:** Continues searching with MRV, Degree Heuristic, and Forward Checking. It also tries tables that satisfy preferences with already-seated guests first.

**Time limit:** Optimization runs use a **10-second limit per algorithm**. Backtracking and MRV + Forward Checking also use this limit in First Valid mode. The basic Greedy First-Fit baseline usually finishes quickly and does not have an internal timer.

We report these results:

- **Solved:** Found a valid solution and finished before the limit.
- **Solved (limit):** Found a valid solution, but reached the time limit while looking for a better one.
- **Timeout:** Reached the time limit without finding a valid solution.
- **Failed:** Greedy could not complete its current seating plan.
- **No solution:** An exhaustive search finished without a valid solution.

A timeout or a Greedy failure **does not prove** that a scenario is impossible.

## Project Files

| File | Purpose |
| --- | --- |
| `app.py` | Main Streamlit interface: event settings, results, algorithm comparison, and seating charts. |
| `pages/1_Evaluation_Results.py` | Streamlit evaluation dashboard using the saved experiment results. |
| `main.py` | Terminal interface for running and comparing algorithms. |
| `scenarios.py` | Generates reproducible seating scenarios. |
| `constraints.py` | Checks hard constraints and counts satisfied preferences. |
| `greedy.py` | Greedy First-Fit and Greedy Optimize. |
| `backtracking.py` | Plain Backtracking in both search modes. |
| `mrv_fc.py` | MRV, Degree Heuristic, Forward Checking, and both search modes. |
| `evaluation.py` | Runs the automated experiments. |
| `evaluation_results.csv` | Saved results from the 162 feasible-scenario experiments. |
| `test_infeasible.py` | Tests three intentionally impossible scenarios in both modes. |

## How to Run the Project

### Requirements

- Python 3
- Streamlit, pandas, and Altair for the graphical application

Install the packages from the project folder:

```bash
python -m pip install streamlit pandas altair
```

The terminal algorithms use Python's standard library. The extra packages are for the Streamlit interface and evaluation dashboard.

### Run the graphical application

```bash
python -m streamlit run app.py
```

The Streamlit sidebar gives access to two pages:

- **Event Seating Planner:** Choose the event size, constraint level, random seed, algorithm, and search mode. Run the planner to see real results and table arrangements.
- **Evaluation Results:** Explore success rates, preference satisfaction, execution times, and the saved experiment results. This page reads `evaluation_results.csv`; it does **not** rerun the experiments.

### Run the terminal version

```bash
python main.py
```

The terminal version includes a 6-guest demo and the three main event sizes:

| Event | Guests | Tables | Capacity per table |
| --- | ---: | ---: | ---: |
| Demo (terminal only) | 6 | 2 | 8 |
| Small | 12 | 2 | 8 |
| Medium | 24 | 3 | 8 |
| Large | 36 | 5 | 8 |

Choose a constraint level (**Low**, **Medium**, or **High**), an algorithm (or **Compare All**), a search mode, and a random seed. The default seed is **42**.

## How We Generate Scenarios

We use `generate_scenario()` in `scenarios.py` to create guests, tables, hard constraints, and soft preferences automatically.

The generator first creates a reference seating arrangement and then builds **compatible hard constraints**. This guarantees that each automatically generated scenario has at least one valid solution. The reference seating arrangement is **not given to the algorithms**.

We use fixed seeds to make experiments reproducible. Our main evaluation uses seeds **42, 43, and 44**.

## Evaluation and Results

We tested:

- **Event sizes:** 12, 24, and 36 guests
- **Constraint levels:** Low, Medium, and High
- **Random seeds:** 42, 43, and 44
- **Algorithms:** Greedy, Plain Backtracking, and MRV + Forward Checking
- **Modes:** Find First Valid Solution and Optimize Preferences

This gives **27 feasible scenarios × 3 algorithms × 2 modes = 162 runs**. The results are saved in `evaluation_results.csv`.

### Success Rate

A successful run finds a complete assignment that satisfies **all hard constraints**.

| Algorithm | First Valid | Optimize Preferences |
| --- | ---: | ---: |
| Greedy | 6/27 (22.2%) | 26/27 (96.3%) |
| Plain Backtracking | 20/27 (74.1%) | 20/27 (74.1%) |
| MRV + Forward Checking | **27/27 (100%)** | **27/27 (100%)** |

In **First Valid** mode, the success rates by event size were:

| Algorithm | 12 guests | 24 guests | 36 guests |
| --- | ---: | ---: | ---: |
| Greedy | 5/9 | 1/9 | 0/9 |
| Plain Backtracking | 9/9 | 8/9 | 3/9 |
| MRV + Forward Checking | **9/9** | **9/9** | **9/9** |

### Preference Satisfaction in Optimize Mode

Among runs that found a valid solution, the average percentage of soft preferences satisfied was:

| Algorithm | Average preferences satisfied | Perfect scores |
| --- | ---: | ---: |
| Greedy Optimize | 89.7% | 18 |
| Plain Backtracking | 83.3% | 13 |
| MRV + Forward Checking | 78.4% | 15 |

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

### Reproduce the Evaluation

```bash
python evaluation.py
```

This runs the 162 feasible-scenario experiments and **overwrites** `evaluation_results.csv`. Keep a copy of the existing results if you want to preserve them for the presentation. Some runs use the full 10-second limit.

To run the impossible-scenario tests:

```bash
python test_infeasible.py
```

This runs 18 tests. Greedy Optimize can use the full 10 seconds in each of the three impossible scenarios.

## Final Presentation

Our presentation focuses on the problem, the CSP formulation, the three algorithms, and the results of our experiments. We can demonstrate the seating planner and the evaluation dashboard directly in Streamlit.

The main goal is to explain **what worked, what did not work, and what we learned** from comparing the algorithms.
