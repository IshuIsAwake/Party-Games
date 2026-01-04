import json
import random
import os

DATA_FILE = "C:\\Users\\dell\\Desktop\\GitHub Repos\\PartyGames\\Data\\dares.json"

def load_dares():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_dares(dares):
    with open(DATA_FILE, "w") as f:
        json.dump(dares, f, indent=4)

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def settings_menu(dares):
    while True:
        clear()
        print("\nSETTINGS")
        print("1. Add a dare")
        print("2. Delete a dare")
        print("3. Back")
        choice = input("> ")

        if choice == "1":
            dare = input("Enter new dare: ")
            dares.append(dare)
            save_dares(dares)
        elif choice == "2":
            for i, d in enumerate(dares):
                print(f"{i+1}. {d}")
            idx = int(input("Enter number to delete: ")) - 1
            if 0 <= idx < len(dares):
                dares.pop(idx)
                save_dares(dares)
        elif choice == "3":
            break

def main():
    dares = load_dares()
    deck = dares.copy()
    discarded = []

    while True:
        clear()
        print("\nPASSING THE PARCEL")
        print("1. Draw a dare")
        print("2. Shuffle discarded back")
        print("3. Settings")
        print("4. Exit")
        choice = input("> ")

        if choice == "1":
            if not deck:
                print("No dares left! Reshuffle discarded.")
            else:
                dare = random.choice(deck)
                deck.remove(dare)
                print("\n Dare:", dare)
                discarded.append(dare)
        elif choice == "2":
            deck.extend(discarded)
            discarded.clear()
            print("Dares reshuffled back.")
        elif choice == "3":
            settings_menu(dares)
            dares = load_dares()
            deck = dares.copy()
        elif choice == "4":
            break
        else:
            print("Invalid choice.")
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
