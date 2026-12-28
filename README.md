# Job Finder

A small command-line program that searches job ads in Sweden using the public
[JobTech Job Search API](https://jobsearch.api.jobtechdev.se/) (data from Arbetsförmedlingen).

You enter a job title, a city and how many ads you want. The program shows the ads,
saves the results to a CSV file and lets you keep a separate list of the ads you applied to.

## Features

- Search by **job title**, **city** and **number of ads** (1–100).
- Shows title, link, company, city, salary, application deadline, ad ID and how to apply.
- Saves every search to its own CSV file, named after the search (for example `python_lulea.csv`).
- Asks which ads you applied to and saves them to `applied.csv` with the **applied date**
  (press Enter to use today's date).
- Never saves the same ad twice in `applied.csv`.
- Handles common problems with a clear message: unknown city, empty or invalid input,
  no results, no internet connection, and a CSV file that is open in Excel.

## Supported cities

`lulea`, `pitea`, `boden`, `kalix`, `haparanda`, `alvsbyn`, `gallivare`, `kiruna`,
`umea`, `stockholm`, `goteborg`, `malmo`, `uppsala`, `linkoping`, `orebro`, `vasteras`

Type the name without Swedish letters (`goteborg`, not `göteborg`). Upper and lower case do not matter.
More cities can be added to the `municipality_codes` dictionary in `main.py`.

## Requirements

- Python 3 (developed with Python 3.14)
- The `requests` library

## Setup

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Windows (Git Bash)
source .venv/Scripts/activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Example session:

```
What job are you looking for? python
which city are you looking for job in? lulea
How many ads would you like to see? 5
job1: ...
Saved to python_lulea.csv
Which ads did you apply to? Enter numbers like 1,3 (or press Enter for none): 1,3
Applied date (YYYY-MM-DD), or press Enter for today (2026-12-28):
Saved 2 new applied job(s) to applied.csv
```

## Output files

| File | Content |
|---|---|
| `<job>_<city>.csv` | All ads from the latest search with that job and city (overwritten each time) |
| `applied.csv` | The ads you applied to, with the applied date (new rows are appended) |

The CSV files use UTF-8 with a BOM so that Excel shows `å`, `ä` and `ö` correctly.
Close a CSV file in Excel before running the program again, otherwise it cannot be saved.
CSV files are listed in `.gitignore` and are not committed.

## Tests

The tests use [pytest](https://pytest.org). They do not use the internet and they work in
temporary folders, so they never touch your real CSV files.

```bash
pip install pytest
python -m pytest
```

## Project structure

```
main.py          # the program: input, API search, display and saving
job_class.py     # the Job class that holds the data of one ad
test_main.py     # automated tests
requirements.txt # Python dependencies
```

## How it works

1. `search_jobs` sends the search to the API (the city is converted to a municipality code).
2. `create_job` turns each raw ad (a large dictionary) into a clean `Job` object
   and replaces missing values with `Not specified`.
3. `show_jobs` prints the ads and `save_jobs` / `save_applied_jobs` write the CSV files.

## Notes

- The program is a learning project and is not affiliated with Arbetsförmedlingen.
- Some ads have several workplaces, so an ad can belong to another city than the one searched.
  The `City` column shows the city stored in the ad.
- Many ads have no salary information.
