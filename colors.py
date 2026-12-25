
import os
os.system("")   

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
PURPLE = "\033[95m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"


def title(text):
    print()
    print(CYAN + BOLD + "=" * 60 + RESET)
    print(YELLOW + BOLD + text.center(60) + RESET)
    print(CYAN + BOLD + "=" * 60 + RESET)


def success(text):
    print(GREEN + "  ✔ " + text + RESET)


def error(text):
    print(RED + "  ✘ " + text + RESET)


def info(text):
    print(BLUE + "  ➜ " + text + RESET)


def menu_option(number, text):
    print(f"  {PURPLE}{BOLD}[{number}]{RESET} {text}")


def status_color(status):
    if status == "Available":
        return GREEN + status + RESET
    elif status == "Rented":
        return RED + status + RESET
    else:
        return YELLOW + status + RESET
