import json
from math import ceil


def parse_line(line):
    cleaned = line.rstrip("\r\n")
    parts = cleaned.split(",")
    if len(parts) != 2:
        raise ValueError("expected 2 values")
    donor = parts[0].strip()
    books_str = parts[1].strip()

    if not books_str.isdigit():
        raise ValueError("books must be a whole number")

    books = int(books_str)
    if books < 1 or books > 50:
        raise ValueError("books must be from 1 to 50")

    row_entry = (donor, books)
    return row_entry


def shelves_needed(books):
    return ceil(books / 25)


def load_totals(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            totals_map = json.load(file)
            return totals_map
    except FileNotFoundError:
        return {}


def main():
    totals = load_totals("totals.json")

    lines = []
    found = True
    try:
        with open("today.csv", "r", encoding="utf-8") as file:
            file.readline()  # Skip header (line 1)
            lines = file.readlines()
    except FileNotFoundError:
        print("File today.csv not found")
        found = False

    if found:
        accepted = 0
        rejected = 0
        today_books = 0
        errors = []

        for line_number, line in enumerate(lines, start=2):
            if line.strip() == "":
                continue

            try:
                donor, books = parse_line(line)
            except ValueError as error:
                rejected += 1
                errors.append(f"line {line_number}: {error}")
            else:
                totals[donor] = totals.get(donor, 0) + books
                today_books += books
                accepted += 1

        with open("errors.txt", "w", encoding="utf-8") as file:
            for err in errors:
                file.write(err + "\n")

        with open("totals.json", "w", encoding="utf-8") as file:
            json.dump(totals, file, indent=2)

        with open("history.txt", "a", encoding="utf-8") as file:
            file.write(f"{accepted} accepted, {rejected} rejected, {today_books} books\n")

        print(f"Accepted donations: {accepted}")
        print(f"Rejected donations: {rejected}")
        print(f"Books today: {today_books}")
        print(f"Shelves needed: {shelves_needed(today_books)}")

        if not totals:
            print("Totals: none")
        else:
            print("Totals:")
            for donor, total_books in totals.items():
                print(f"  {donor}: {total_books}")

            top_donor = None
            top_books = -1
            for donor, total_books in totals.items():
                if total_books > top_books:
                    top_books = total_books
                    top_donor = donor

            print(f"Top donor: {top_donor} ({top_books} books)")


if __name__ == "__main__":
    assert parse_line("Gulnoza,12\n") == ("Gulnoza", 12)
    assert parse_line(" Akmal , 30 ") == ("Akmal", 30)
    assert shelves_needed(60) == 3
    assert shelves_needed(50) == 2
    assert shelves_needed(1) == 1
    assert load_totals("no_such_file.json") == {}

    main()

