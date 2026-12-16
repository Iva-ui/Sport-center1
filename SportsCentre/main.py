from pathlib import Path

from sportscentre import DataStore
from sportscentre.menu import ask_yes_no, run_menu

CENTRE_NAME = "Campus Sports Centre"

PROJECT_FOLDER = Path(__file__).parent
DATA_FOLDER = PROJECT_FOLDER / "data"
REPORTS_FOLDER = PROJECT_FOLDER / "reports"


def main():
    store = DataStore(DATA_FOLDER, REPORTS_FOLDER)
    centre = store.load_centre(CENTRE_NAME)
    print(f"Welcome to the {CENTRE_NAME} booking system.")
    print(centre)

    try:
        for warning in store.warnings:
            print("  -", warning)
        if store.warnings:
            print("Skipped records will be left out of the next save.")
            if not ask_yes_no("Continue anyway?"):
                print("Nothing was changed. Fix the files and try again.")
                return

        store.log("Program started")
        run_menu(centre, store)
        print("Goodbye!")
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.")
    finally:
        store.log("Program closed")


if __name__ == "__main__":
    main()
