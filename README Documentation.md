# The Habit Tracking App

This file shows the command-line for The Habit Tracking App written in Python 3. This Habit Tracking App allows you to create your daily and weekly habits and mark them off as complete, view your streaks, and analyze your progress. Every data is stored within a CSV file, so that you can continue with your saved progress the next time you want to start the app.

# Features

Create Habits - Add a habit by typing the name and select the periodicity if the habit is a daily or weekly

Manage Habits - It checks the habit off once per period, as it automatically saves it.

Inspect Habits - Allows you to view each habit's current streak, longest streak, and the last completion date.

Streaks - If you complete a habit in a consecutive periods, that will read it as a streak 

Analyze Habiits - It analyzes the longest streak overall, lists of daily or weekly habits, and the habits you struggled with the most last month.

# Requirements

- Python 3 or newer
- No additional packages, as it only uses the standard library: ('csv', 'dataclasses', 'datetime')

The code is saved in a file called ('SMP_HabitTrackingApp.py').

Then by running the code, it creates 'HabitProgress.csv' in the same folder as soon as a Habit is added

# How to use the app

Run the code in the terminal as it shows you this display.

Habit Tracker Menu:
1. Add New Habit
2. Mark Habit as Done
3. View Habits
4. Analyze Habits
5. Exit

# How each options works

1. Add New Habit - it asks for a name, then '1' for daily and the other '2' for weekly. Empty prompts are counted as an error.

2. Mark Habit as Done - lists your habits; and asks you to choose a number. A habit can only be completed once per day (daily) or once per week (weekly). Shows your current streak.

3. View Habits - Prints every habit added along with its periodicity, current streak, longest streak, and last done date.

4. Analyze Habits - Opens a sub menu: 'longest streak overall', 'list daily habits', 'list weekly habits', and 'the habits you struggled with the most last month'.

5. Exit - Quits the App.

# Data file format

Habits are stored in `HabitProgress.csv`, one row per habit:

```
habit,periodicity,created,completions
Workout,daily,2026-11-01,2026-11-01;2026-11-02;2026-11-03
Clean flat,weekly,2026-11-01,
```

| Column | Meaning |
|---|---|
| `habit` | The habit's name |
| `periodicity` | `daily` or `weekly` |
| `created` | The date the habit was created (`YYYY-MM-DD`) |
| `completions` | Every date the habit was completed, separated by `;` (empty if never completed) |

# How streaks work

1. **Dates become period numbers.** Every date is converted to a whole number: a day for daily habits, a Monday-aligned week for weekly habits. This means "the next period" always means "the number plus one", even across month and year boundaries.
2. **Runs of consecutive numbers are streaks.** The completed periods are sorted and split wherever the gap is bigger than 1. Each run's length is a streak.
3. **Longest streak** is the longest of those runs.
4. **Current streak** is the run that ends with your most recent completion, but only while it is still alive: the latest completion must be in the current period or the one just before it. If a whole period passes with no completion, the current streak drops to 0.

# The rest explains the functionality in each line of code
# Code walkthrough

Line numbers refer to the script as submitted. The file reads top to bottom in five sections.

 1. Imports and constants (lines 1-7)

| Lines | What they do |
|---|---|
| 1-3 | Import `csv` (read and write the data file), `dataclass` and `field` (to define the `Habit` class concisely) and `date`, `datetime`, `timedelta` (work with dates). |
| 5 | `csvfile` is the name of the file where habits are saved. |
| 6 | `FIELDS` lists the CSV column names, in order. |
| 7 | `DAILY` and `WEEKLY` are constants for the two periodicities, so the code never relies on typed-out strings that could contain typos. |

 2. Period helper (lines 9-20)

**`period_index(d, periodicity)`** converts a date `d` into an integer so that consecutive periods differ by exactly 1.

- Daily (lines 15-16): returns `d.toordinal()`, the number of days since year 1.
- Weekly (lines 17-19): returns `(d.toordinal() - 1) // 7`. Dividing the day number by 7 groups days into weeks, and the `- 1` makes each week start on Monday.
- Any other value (line 20) raises a `ValueError`, so a typo in a periodicity cannot silently produce wrong results.

 3. Data model: the `Habit` class (lines 22-79)

`@dataclass` (line 26) automatically generates the constructor for the class. The fields are:

| Line | Field | Meaning |
|---|---|---|
| 28 | `name` | The habit's name |
| 29 | `periodicity` | `"daily"` (default) or `"weekly"` |
| 30 | `created` | Creation date; `default_factory=date.today` means every new habit gets today's date |
| 31 | `completions` | A `set` of completion dates. A set cannot hold duplicates, so completing twice on one day is harmless. `default_factory=set` gives each habit its own empty set. |

Methods:

| Lines | Method | What it does |
|---|---|---|
| 33-34 | `check_off(when=None)` | Adds a completion date (today if none is given). |
| 36-37 | `_completed_periods()` | Converts all completion dates to period numbers, removes duplicates and sorts them. The leading underscore marks it as an internal helper. |
| 39-47 | `streaks()` | Returns the length of every run of consecutive periods. Line 44 extends the current run if this period follows the previous one, otherwise restarts it at 1. Lines 45-46 save the run's length when it ends (at the last period, or when the next period is not the following one). |
| 49-50 | `longest_streak()` | The longest run, or 0 if the habit has never been completed (`default=0`). |
| 52-65 | `current_streak(today=None)` | Lines 55-56: no completions means 0. Line 57: find the current period number. Lines 58-59: if the latest completion is older than the previous period, the streak is broken, so 0. Lines 60-65: count backwards from the latest completion while the periods stay consecutive. |
| 67-69 | `done_in_current_period()` | `True` if any completion falls in today's period. Used to stop duplicate check-offs. |
| 71-79 | `missed_periods(start, end)` | Counts the periods between `start` and `end` with no completion. It never counts periods before the habit was created (line 73), returns 0 if the range is empty (lines 74-75), then counts expected periods that are not in the completed set (lines 76-79). |

 4. Analytics (lines 81-105)

These functions take the list of all habits and answer the user's questions.

| Lines | Function | Answers |
|---|---|---|
| 85-86 | `habits_by_periodicity(habits, periodicity)` | "What is the list of my daily (or weekly) habits?" Returns the names of matching habits. |
| 89-93 | `longest_streak_overall(habits)` | "What is my longest streak?" Finds the habit with the highest `longest_streak()` using `max(..., key=...)` and returns `(name, length)`. Returns `None` if there are no habits. |
| 96-99 | `last_month_range(today=None)` | Helper: first and last day of the previous calendar month. Line 98 goes to the first day of this month and steps back one day; line 99 returns that month's start and end. |
| 102-105 | `struggled_most(habits, today=None)` | "Which habits did I struggle with most last month?" Scores every habit by missed periods in last month and returns `(name, missed)` pairs sorted from most missed to least. |

 5. Storage (lines 107-145)

| Lines | Function | What it does |
|---|---|---|
| 110-111 | `parsedate(text)` | Converts text like `"2026-11-21"` into a `date`. |
| 114-132 | `loadHabits()` | Reads `HabitProgress.csv` and returns a list of `Habit` objects. If the file has a `completions` column (lines 119-123), it builds each habit from its stored values. Otherwise it treats the row as the old `habit,streak,lastDone` format (lines 124-129) and rebuilds the history by counting back one day per streak point from `lastDone`. If the file does not exist yet (lines 130-131), it returns an empty list. |
| 135-145 | `saveHabits(habits)` | Writes all habits to the CSV. Dates are formatted as `YYYY-MM-DD`, and completions are sorted and joined with `;` (line 144). |

 6. Menu actions (lines 147-244)

| Lines | Function | What it does |
|---|---|---|
| 150-156 | `askNumber(prompt, upper)` | Asks for a number and returns it as a 0-based list index, or `None` if the input is not a number or is out of range. This is what keeps bad input from crashing the app. |
| 159-168 | `addHabit(habits)` | Asks for a name and periodicity, creates a `Habit`, adds it to the list, saves, and confirms. |
| 171-190 | `markDone(habits)` | Lists the habits, asks which one, rejects invalid choices, rejects a second completion in the same period (lines 183-186), otherwise checks the habit off, saves, and shows the current streak. |
| 193-198 | `viewHabits(habits)` | Prints each habit's periodicity, current streak, longest streak and last done date (or `never`). |
| 201-220 | `analyze(habits)` | Shows the analytics submenu and calls the matching analytics function from section 4. |
| 223-240 | `main()` | Loads the saved habits, then repeats the main menu in a `while True` loop until the user chooses 5 (`break`). |
| 243-244 | `if __name__ == "__main__":` | Runs `main()` only when the file is executed directly, not when it is imported by another script. |