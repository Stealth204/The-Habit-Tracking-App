import csv
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

csvfile = "HabitProgress.csv"
FIELDS = ["habit", "periodicity", "created", "completions"]
DAILY, WEEKLY = "daily", "weekly"

# This is a "PERIOD HELPER"
# that maps a date to an integer so that consecutive periods differ by 1.
# This is useful for calculating streaks and completions of habits.


def period_index(d, periodicity):
    if periodicity == DAILY:
        return d.toordinal()
    if periodicity == WEEKLY:
        # The start of the weeks aligns on Monday.
        return (d.toordinal() - 1) // 7
    raise ValueError(f"Unknown periodicity: {periodicity}")

# For the "DATA MODEL" we use @dataclass
# So that we define a Habit class's name, periodicity, created and completion dates.


@dataclass
class Habit:
    name: str
    periodicity: str = DAILY
    created: date = field(default_factory=date.today)
    completions: set = field(default_factory=set)

    def check_off(self, when=None):
        self.completions.add(when or date.today())

    def _completed_periods(self):
        return sorted({period_index(d, self.periodicity) for d in self.completions})

    def streaks(self):
        """Lenghts of every run of consecutive compeleted periodss."""
        periods = self._completed_periods()
        runs, run = [], 0
        for i, p in enumerate(periods):
            run = run + 1 if i and p == periods[i - 1] + 1 else 1
            if i == len(periods) - 1 or periods[i + 1] != p + 1:
                runs. append(run)
        return runs

    def longest_streak(self):
        return max(self.streaks(), default=0)

    def current_streak(self, today=None):
        """Streak is still alive: Latest completed period is this current or previous one."""
        periods = self._completed_periods()
        if not periods:
            return 0
        now = period_index(today or date.today(), self.periodicity)
        if periods[-1] < now - 1:
            return 0
        streak = 1
        for earlier, later in zip(reversed(periods[:-1]), reversed(periods)):
            if later - earlier != 1:
                break
            streak += 1
        return streak

    def done_in_current_period(self):
        now = period_index(date.today(), self.periodicity)
        return any(period_index(d, self.periodicity) == now for d in self.completions)

    def missed_periods(self, start, end):
        """Periods in [start, end] (not before creation) with no completion."""
        start = max(start, self.created)
        if start > end:
            return 0
        done = set(self._completed_periods())
        expected = range(period_index(start, self.periodicity),
                         period_index(end, self.periodicity) + 1)
        return sum(1 for p in expected if p not in done)

# This is the feature for "ANALYTICS"
# this can provide the summary of habits, longest streak, and which habit struggles the most


def habits_by_periodicity(habits, periodicity):
    return [h.name for h in habits if h.periodicity == periodicity]


def longest_streak_overall(habits):
    if not habits:
        return None
    Consistent = max(habits, key=lambda h: h.longest_streak())
    return Consistent.name, Consistent.longest_streak()


def last_month_range(today=None):
    today = today or date.today()
    end = today.replace(day=1) - timedelta(days=1)
    return end.replace(day=1), end


def struggled_most(habits, today=None):
    start, end = last_month_range(today)
    scored = [(h.name, h.missed_periods(start, end)) for h in habits]
    return sorted(scored, key=lambda t: t[1], reverse=True)

# The storage is a CSV file


def parsedate(text):
    return datetime.strptime(text, "%Y-%m-%d").date()


def loadHabits():
    habits = []
    try:
        with open(csvfile, 'r', newline='') as file:
            for row in csv.DictReader(file):
                if "completions" in row:
                    completions = {
                        parsedate(d) for d in row["completions"].split(";") if d}
                    habits.append(Habit(row["habit"], row["periodicity"],
                                        parsedate(row["created"]), completions))
                else:
                    last = parsedate(row["lastDone"])
                    completions = {last - timedelta(days=i)
                                   for i in range(int(row["streak"]))}
                    habits.append(Habit(row["habit"], DAILY,
                                        min(completions, defauly=last), completions))
    except FileNotFoundError:
        pass
    return habits


def saveHabits(habits):
    with open(csvfile, 'w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        for h in habits:
            writer.writerow({
                "habit": h.name,
                "periodicity": h.periodicity,
                "created": h.created.strftime("%Y-%m-%d"),
                "completions": ";".join(d.strftime("%Y-%m-%d") for d in sorted(h.completions)),
            })

# The Menu Actions for users to Interact with The Habit Tracking App


def askNumber(prompt, upper):
    """Return a 0-based index, or None if the input is invalid."""
    try:
        choice = int(input(prompt)) - 1
    except ValueError:
        return None
    return choice if 0 <= choice < upper else None


def addHabit(habits):
    name = input("Enter new habit: ").strip()
    if not name:
        print("Name cannot be empty.")
        return
    kind = input("Periodicity - 1, daily. 2. weekly: ").strip()
    periodicity = WEEKLY if kind == "2" else DAILY
    habits.append(Habit(name, periodicity))
    saveHabits(habits)
    print(f"{periodicity.capitalize()} habit '{name}' added.")


def markDone(habits):
    if not habits:
        print("No Habits yet.")
        return
    print("Select Habit to complete")
    for i, h in enumerate(habits):
        print(f"{i + 1}. {h.name} ({h.periodicity})")
    choice = askNumber("Enter Number: ", len(habits))
    if choice is None:
        print("Invalid Choice.")
        return
    habit = habits[choice]
    if habit.done_in_current_period():
        unit = "day" if habit.periodicity == DAILY else "week"
        print(f"'{habit.name}' is already done for this {unit}.")
        return
    habit.check_off()
    saveHabits(habits)
    print(
        f"Habit '{habit.name}' Mark as Done. Current streak: {habit.current_streak()}")


def viewHabits(habits):
    print("Habits")
    for h in habits:
        last = max(h.completions).isoformat() if h.completions else "never"
        print(f"Habit: {h.name} ({h.periodicity}), Current Streak: {h.current_streak()}, "
              f"Longest: {h.longest_streak()}, Last Done: {last}")


def analyze(habits):
    if not habits:
        print("No habits yet.")
        return
    print("\nAnalytics:\n1. Longest streak overall\n2. List daily habits\n3. List weekly habits\n4. Struggled the most last month")
    choice = input("Enter your choice: ")
    if choice == "1":
        name, length = longest_streak_overall(habits)
        print(f"Longest streak: '{name}' with {length} period(s)")
    elif choice == "2":
        print(f"Daily habits:", ",".join(
            habits_by_periodicity(habits, DAILY)) or "none")
    elif choice == "3":
        print("Weekly habits", ",".join(
            habits_by_periodicity(habits, WEEKLY)) or "none")
    elif choice == "4":
        for name, missed in struggled_most(habits):
            print(f"{name}: {missed} missed period(s)")
    else:
        print("Invalid Choice.")


def main():
    habits = loadHabits()

    while True:
        print("\nHabit Tracker Menu:\n1. Add New Habit\n2. Mark Habit as Done\n3. View Habits\n4. Analyze Habits\n5. Exit")
        choice = input("Enter your choice: ")
        if choice == "1":
            addHabit(habits)
        elif choice == "2":
            markDone(habits)
        elif choice == "3":
            viewHabits(habits)
        elif choice == "4":
            analyze(habits)
        elif choice == "5":
            break
        else:
            print("Invalid Choice.")


if __name__ == "__main__":
    main()
