import json, random, time, os, threading

DATA_FILE = "data/taboo_cards.json"
TIMER_DURATION = 60

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def load_cards():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_cards(cards):
    with open(DATA_FILE, "w") as f:
        json.dump(cards, f, indent=4)

def settings_menu(cards):
    global TIMER_DURATION
    while True:
        clear()
        print("\nSETTINGS")
        print("1. Add a card")
        print("2. Delete a card")
        print("3. Change timer duration (current: {}s)".format(TIMER_DURATION))
        print("4. Back")
        choice = input("> ")

        if choice == "1":
            word = input("Enter main word: ")
            taboo = input("Enter 5 taboo words (comma-separated): ").split(",")
            cards.append({"word": word, "taboo": [t.strip() for t in taboo]})
            save_cards(cards)
        elif choice == "2":
            for i, c in enumerate(cards):
                print(f"{i+1}. {c['word']}")
            idx = int(input("Enter number to delete: ")) - 1
            if 0 <= idx < len(cards):
                cards.pop(idx)
                save_cards(cards)
        elif choice == "3":
            TIMER_DURATION = int(input("Enter new duration (seconds): "))
        elif choice == "4":
            break

def draw_card(deck, discarded):
    if not deck:
        print("\n⚠️  No cards left! Reshuffling discarded pile...")
        deck.extend(discarded)
        discarded.clear()
    card = random.choice(deck)
    deck.remove(card)
    return card

class CountdownTimer(threading.Thread):
    def __init__(self, duration):
        super().__init__()
        self.duration = duration
        self.remaining = duration
        self.running = True
        self.lock = threading.Lock()

    def run(self):
        while self.remaining > 0 and self.running:
            time.sleep(1)
            with self.lock:
                self.remaining -= 1
        self.running = False

    def stop(self):
        with self.lock:
            self.running = False

    def time_left(self):
        with self.lock:
            return self.remaining

def play_round(team, player, deck, discarded):
    global TIMER_DURATION
    clear()
    print(f"\n🎯 {team}'s turn! Player: {player}")
    input("Press Enter to start timer...")

    timer = CountdownTimer(TIMER_DURATION)
    timer.start()
    points = 0

    while timer.running:
        card = draw_card(deck, discarded)
        discarded.append(card)

        clear()
        print(f"Team: {team} | Player: {player}")
        print(f"Time left: {timer.time_left()}s | Current score: {points}")
        print(f"Word: {card['word']}")
        print("Taboo words:", ", ".join(card['taboo']))
        print("\nOptions:")
        print("1. ✅ Guessed! (+1 point)")
        print("2. 🚫 Caught (end round)")
        print("3. 🔁 Skip card")
        print("4. ⏹ End round manually")

        if not timer.running:
            break

        choice = input("> ").strip()

        if choice == "1":
            points += 1
            print("✅ +1 point!")
            time.sleep(0.8)
        elif choice == "2":
            print("🚫 Taboo word used! Round over.")
            timer.stop()
            break
        elif choice == "3":
            print("Skipping...")
            time.sleep(0.5)
        elif choice == "4":
            timer.stop()
            break
        else:
            print("Invalid option.")
            time.sleep(0.5)

        if timer.time_left() <= 0:
            print("\n⏰ Time’s up!")
            break

    timer.stop()
    print(f"\nRound over! {team} scored {points} points this round.")
    input("Press Enter to continue...")
    return points

def main():
    cards = load_cards()
    deck = cards.copy()
    discarded = []

    clear()
    print("=== TABOO GAME ===")
    num_teams = int(input("Enter number of teams: "))
    teams = []
    players = {}
    for i in range(num_teams):
        team_name = input(f"Enter name for Team {i+1}: ")
        teams.append(team_name)
        num_players = int(input(f"How many players in {team_name}? "))
        players[team_name] = [input(f"Enter player {j+1} name: ") for j in range(num_players)]

    scores = {team: 0 for team in teams}
    current_player_index = {team: 0 for team in teams}
    round_number = 1

    while True:
        clear()
        print("\n=== TABOO MENU ===")
        print("1. Start next round")
        print("2. View scores")
        print("3. Settings")
        print("4. Exit")
        choice = input("> ")

        if choice == "1":
            team = teams[(round_number - 1) % len(teams)]
            player_idx = current_player_index[team]
            player = players[team][player_idx]

            points = play_round(team, player, deck, discarded)
            scores[team] += points

            current_player_index[team] = (player_idx + 1) % len(players[team])
            round_number += 1

        elif choice == "2":
            clear()
            print("\n🏆 CURRENT SCORES 🏆")
            for t, s in scores.items():
                print(f"{t}: {s} points")
            input("\nPress Enter to continue...")

        elif choice == "3":
            settings_menu(cards)
            cards = load_cards()
            deck = cards.copy()

        elif choice == "4":
            clear()
            print("\n🎉 Final Scores 🎉")
            for t, s in scores.items():
                print(f"{t}: {s} points")
            print("\nThanks for playing Taboo!")
            break

        else:
            print("Invalid choice.")
            time.sleep(1)

if __name__ == "__main__":
    main()
