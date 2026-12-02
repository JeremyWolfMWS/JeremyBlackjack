# This project is under the MIT License.
# Credits go to Jeremy Wolf

import time as t
import random as r
import json
import os

playing = False
balance = 500
difficulty = 1

name = "Player" + str(r.randint(1, 99999999))

# ==========================================
# SAVE SYSTEM
# ==========================================

saveFile = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "blackjack_save.json"
)

stats = {
    "classic": {
        "wins": 0,
        "losses": 0,
        "draws": 0
    },
    "endless": {
        "wins": 0,
        "losses": 0,
        "draws": 0
    },
    "42": {
        "wins": 0,
        "losses": 0,
        "draws": 0
    },
    "highest42": 0,
    "highestEndlessDifficulty": 0
}


def saveGame(silent=False):
    data = {
        "version": 1,
        "name": name,
        "balance": balance,
        "difficulty": difficulty,
        "stats": stats
    }

    try:
        with open(saveFile + ".tmp", "w") as file:
            json.dump(data, file, indent=4)

        os.replace(saveFile + ".tmp", saveFile)

        if not silent:
            print("Game saved successfully!")

    except OSError as error:
        print("Failed to save game:", error)


def loadGame():
    global name, balance, difficulty, stats

    if not os.path.exists(saveFile):
        print("Creating new player profile...")
        saveGame(True)
        return

    try:
        with open(saveFile, "r") as file:
            data = json.load(file)

        name = data.get("name", name)
        balance = data.get("balance", balance)
        difficulty = data.get("difficulty", difficulty)

        savedStats = data.get("stats", {})

        for key in stats:
            if key in savedStats:
                if isinstance(stats[key], dict):
                    stats[key].update(savedStats[key])
                else:
                    stats[key] = savedStats[key]

        print("Welcome back, " + name + "!")
        print("Balance:", balance)

    except (OSError, ValueError, TypeError) as error:
        print("Unable to load save file:", error)
        print("Using temporary default profile.")


def recordResult(mode, result):
    results = {
        "win": "wins",
        "loss": "losses",
        "draw": "draws"
    }

    if result in results:
        stats[mode][results[result]] += 1
        saveGame(True)


def displayStats():
    print("\n==============================")
    print("       PLAYER STATISTICS")
    print("==============================")

    print("Player:", name)
    print("Balance:", balance)

    totalGames = 0
    totalWins = 0

    for mode, title in [
        ("classic", "Classic Blackjack"),
        ("endless", "Endless Blackjack"),
        ("42", "42 Mode")
    ]:
        modeStats = stats[mode]

        wins = modeStats["wins"]
        losses = modeStats["losses"]
        draws = modeStats["draws"]
        games = wins + losses + draws

        winRate = wins / games * 100 if games else 0

        totalGames += games
        totalWins += wins

        print("\n" + title)
        print("Games:", games)
        print("Wins:", wins)
        print("Losses:", losses)
        print("Draws:", draws)
        print("Win rate:", round(winRate, 2), "%")

    print("\nPersonal Records")
    print("Highest 42 score:", stats["highest42"])
    print(
        "Highest endless difficulty:",
        stats["highestEndlessDifficulty"]
    )

    print("\nTotal games:", totalGames)
    print("Total wins:", totalWins)
    print("==============================")

# ==========================================
# GENERAL FUNCTIONS
# ==========================================

def drawCard():
    return r.choice([
        2, 3, 4, 5, 6, 7, 8, 9,
        10, "J", "Q", "K", "A"
    ])


def cardValue(card):
    if card == "A":
        return 11

    if card in ["J", "Q", "K"]:
        return 10

    return card


def cardTotal(cards):
    total = 0
    aces = 0

    for card in cards:
        total += cardValue(card)

        if card == "A":
            aces += 1

    while total > 21 and aces > 0:
        total -= 10
        aces -= 1

    return total


def getDifficulty(starting=False):
    while True:
        try:
            if starting:
                level = int(input("Starting difficulty (1-10)... "))
            else:
                level = int(input("Difficulty (1-10)... "))

            if 1 <= level <= 10:
                return level

        except ValueError:
            pass

        print("Enter a number between 1 and 10.")


# ==========================================
# NORMAL BLACKJACK
# ==========================================

def playRound(difficulty):
    global balance

    if balance <= 0:
        print("You have no credits left!")
        return "bankrupt"

    bet = min(25, balance)

    print("\nDifficulty:", difficulty)
    print("Balance:", balance)
    print("Round cost:", bet)

    playerCards = [drawCard(), drawCard()]
    dealerCards = [drawCard(), drawCard()]

    while True:
        playerTotal = cardTotal(playerCards)

        print("\nYour cards:", playerCards)
        print("Your total:", playerTotal)
        print("Dealer's cards:", [dealerCards[0], "?"])

        if playerTotal > 21:
            print("Bust! You lose.")
            balance -= bet
            return "loss"

        if playerTotal == 21:
            print("Blackjack!")
            break

        action = input("Hit or stand? (h/s)... ").lower()

        if action in ["h", "hit"]:
            playerCards.append(drawCard())

        elif action in ["s", "stand"]:
            break

        else:
            print("Invalid command.")

    print("\nDealer's turn...")
    t.sleep(1)

    dealerTarget = 15 + (difficulty - 1) // 3

    while True:
        dealerTotal = cardTotal(dealerCards)

        print("Dealer's cards:", dealerCards)
        print("Dealer's total:", dealerTotal)
        t.sleep(.5)

        if dealerTotal >= dealerTarget:
            break

        print("Dealer hits.")
        dealerCards.append(drawCard())

    playerTotal = cardTotal(playerCards)
    dealerTotal = cardTotal(dealerCards)

    print("\nYour total:", playerTotal)
    print("Dealer total:", dealerTotal)

    if dealerTotal > 21 or playerTotal > dealerTotal:
        print("You win!")
        balance += bet
        return "win"

    elif playerTotal == dealerTotal:
        print("Draw!")
        return "draw"

    else:
        print("Dealer wins!")
        balance -= bet
        return "loss"


# ==========================================
# ENDLESS BLACKJACK
# ==========================================

def endlessMode(difficulty):
    rounds = 0
    wins = 0
    losses = 0
    draws = 0

    print("\nWelcome to Endless Mode!")

    while balance > 0:
        rounds += 1

        print("\n========================")
        print("Round:", rounds)
        print("========================")

        result = playRound(difficulty)

        stats["highestEndlessDifficulty"] = max(
            stats["highestEndlessDifficulty"],
            difficulty
        )

        recordResult("endless", result)

        if result == "win":
            wins += 1

            if difficulty < 10:
                difficulty += 1
                print("Difficulty increased!")

        elif result == "loss":
            losses += 1

        elif result == "draw":
            draws += 1

        print("Balance:", balance)

        if balance <= 0:
            print("Game over!")
            break

        action = input(
            "ENTER to continue, q to quit... "
        ).lower()

        if action == "q":
            break

    print("\n===== ENDLESS RESULTS =====")
    print("Rounds:", rounds)
    print("Wins:", wins)
    print("Losses:", losses)
    print("Draws:", draws)
    print("Final difficulty:", difficulty)
    print("Final balance:", balance)


# ==========================================
# 42 MODE
# ==========================================

def create42Player(playerName):
    return {
        "name": playerName,
        "score": 0,
        "streak": 0,
        "safeDraws": 5,
        "shields": 0,
        "protected": False,
        "standing": False,
        "busted": False,
        "draws": 0,
        "checkpoints": []
    }


def display42Board(player, dealer):
    print("\n================================")

    for person in [player, dealer]:
        score = person["score"]

        filled = max(0, min(25, score // 20))
        bar = "#" * filled + "-" * (25 - filled)

        print(person["name"])
        print("[" + bar + "]", score, "/ 500")

        if person["busted"]:
            print("BUSTED")

        elif person["standing"]:
            print("STANDING")

        print()

    print("Your safe draws:", player["safeDraws"])
    print("Your shields:", player["shields"])
    print("Your 42 streak:", player["streak"])

    if player["protected"]:
        print("SHIELD ACTIVE")

    print("================================")


def check42Checkpoints(person):
    for checkpoint in [100, 200, 300, 400]:
        if (
            person["score"] >= checkpoint
            and checkpoint not in person["checkpoints"]
        ):
            person["checkpoints"].append(checkpoint)
            person["safeDraws"] += 1

            print(
                person["name"],
                "reached checkpoint",
                checkpoint
            )
            print("+1 Safe Draw!")


def perform42Draw(person, action):
    cards = [drawCard(), drawCard()]
    rawPoints = cardTotal(cards)
    oldScore = person["score"]

    person["draws"] += 1

    print("\n" + person["name"] + " draws:", cards)

    # SAFE DRAW

    if action == "f":
        person["safeDraws"] -= 1

        points = min(
            cardValue(cards[0]),
            cardValue(cards[1])
        )

        person["streak"] = 0

        print("Safe draw!")

    # NORMAL AND RISK DRAWS

    else:
        points = rawPoints

        if rawPoints == 21:
            person["streak"] += 1
            person["shields"] += 1

            points = 42 * person["streak"]

            print("BLACKJACK!")
            print("42 streak:", person["streak"])
            print("+1 Shield!")

        else:
            person["streak"] = 0

        # RISK DRAW

        if action == "r":
            if rawPoints <= 12:
                points = -rawPoints
                print("Risk failed!")

            else:
                points *= 2
                print("Risk successful! Double points!")

    # APPLY POINTS

    person["score"] = max(
        0,
        person["score"] + points
    )

    print("Points:", points)
    print("New score:", person["score"])

    # CHECK FOR BUST

    if person["score"] > 500:
        if person["protected"]:
            person["protected"] = False
            person["score"] = oldScore
            person["streak"] = 0

            print("SHIELD ACTIVATED!")
            print("Bust prevented.")
            print("Score restored to", oldScore)

        else:
            person["busted"] = True
            print(person["name"] + " BUSTED!")
            return

    # CHECK FOR PERFECT SCORE

    if person["score"] == 500:
        person["standing"] = True

        print("PERFECT 500!")
        return

    check42Checkpoints(person)


# ==========================================
# 42 MODE DEALER AI
# ==========================================

def dealer42Action(dealer, player, difficulty):
    score = dealer["score"]
    remaining = 500 - score

    # Dealer becomes less random at higher levels.

    if r.random() < (10 - difficulty) * .035:
        return "h"

    # Win by standing if the player already stopped
    # and the dealer has a higher score.

    if player["standing"] and score > player["score"]:
        return "s"

    # Dealer stopping threshold

    threshold = 455 + difficulty * 4

    if score >= threshold:
        if score > player["score"]:
            return "s"

        if player["standing"] and score == player["score"]:
            if remaining < 5:
                return "s"

    # Use shields near the target.

    if (
        remaining <= 100
        and dealer["shields"] > 0
        and not dealer["protected"]
    ):
        return "b"

    # Use safe draws near the target.

    if remaining <= 25 and dealer["safeDraws"] > 0:
        return "f"

    # Risk early in the game or when falling behind.

    if score < 250:
        if r.random() < .25 + difficulty * .04:
            return "r"

    if player["score"] - score > 70 and remaining > 100:
        return "r"

    # Decide whether to settle for the current score.

    if remaining <= 10:
        if not player["standing"] or score >= player["score"]:
            return "s"

    return "h"


# ==========================================
# 42 MODE PLAYER INPUT
# ==========================================

def player42Action(player):
    while True:
        print("\nAvailable actions:")
        print("[H] Hit   - Normal two-card draw")
        print("[R] Risk  - Double points or lose points")
        print("[F] Safe  - Keep the lower card")
        print("[B] Shield - Protect against a bust")
        print("[S] Stand - Lock in your score")
        print("[Q] Quit")

        action = input("Your action... ").lower()

        aliases = {
            "hit": "h",
            "risk": "r",
            "safe": "f",
            "shield": "b",
            "stand": "s",
            "quit": "q"
        }

        action = aliases.get(action, action)

        if action not in ["h", "r", "f", "b", "s", "q"]:
            print("Invalid action.")
            continue

        if action == "f" and player["safeDraws"] <= 0:
            print("You have no safe draws remaining.")
            continue

        if action == "b":
            if player["protected"]:
                print("You already have an active shield.")
                continue

            if player["shields"] <= 0:
                print("You have no shields!")
                continue

        return action


def execute42Action(person, action):
    if action == "s":
        person["standing"] = True

        print(
            person["name"],
            "stands at",
            person["score"]
        )

    elif action == "b":
        person["shields"] -= 1
        person["protected"] = True

        print(person["name"] + " activated a shield!")

    else:
        perform42Draw(person, action)


# ==========================================
# MAIN 42 MODE
# ==========================================

def mode42(difficulty):
    player = create42Player(name)
    dealer = create42Player("Dealer")

    turns = 0

    print("\n==============================")
    print("       WELCOME TO 42 MODE")
    print("==============================")
    print("Reach 500 without going over.")
    print("Every Blackjack becomes 42.")
    print("Consecutive Blackjacks multiply.")
    print("Difficulty:", difficulty)

    t.sleep(2)

    while True:
        turns += 1

        display42Board(player, dealer)
        print("Turn:", turns)

        # PLAYER TURN

        if not player["standing"]:
            action = player42Action(player)

            if action == "q":
                print("You abandoned the game.")
                return "quit"

            execute42Action(player, action)

        # CHECK PLAYER RESULT

        if player["busted"]:
            print("Dealer wins!")
            result = "loss"
            break

        if player["score"] == 500:
            print("Perfect victory!")
            result = "win"
            break

        t.sleep(.5)

        # DEALER TURN

        if not dealer["standing"]:
            print("\nDealer's turn...")
            t.sleep(.5)

            action = dealer42Action(
                dealer,
                player,
                difficulty
            )

            execute42Action(dealer, action)

        # CHECK DEALER RESULT

        if dealer["busted"]:
            print("Dealer busted! You win!")
            result = "win"
            break

        if dealer["score"] == 500:
            print("Dealer achieved a perfect score!")
            result = "loss"
            break

        # BOTH PLAYERS HAVE FINISHED

        if player["standing"] and dealer["standing"]:
            if player["score"] > dealer["score"]:
                result = "win"

            elif player["score"] == dealer["score"]:
                result = "draw"

            else:
                result = "loss"

            break

        t.sleep(.5)

    # FINAL RESULTS

    print("\n==============================")
    print("        42 MODE RESULTS")
    print("==============================")

    print("Your score:", player["score"])
    print("Dealer score:", dealer["score"])
    print("Your draws:", player["draws"])
    print("Dealer draws:", dealer["draws"])
    print("Total turns:", turns)

    if result == "win":
        print("YOU WIN!")

    elif result == "loss":
        print("YOU LOSE!")

    else:
        print("DRAW!")

    print("==============================")

    if not player["busted"]:
        stats["highest42"] = max(
            stats["highest42"],
            player["score"]
        )

    recordResult("42", result)

    return result


# ==========================================
# MAIN MENU
# ==========================================

print("Welcome to Jeremy Wolf Jeremy Blackjack")

loadGame()

t.sleep(2)

try:
    while playing == False:
        print("\n==============================")
        print("Command List")
        print("==============================")

        for command in [
            "/name",
            "/balance",
            "/play",
            "/endless",
            "/42",
            "/stats",
            "/save",
            "/reset",
            "/quit"
        ]:
            print(command)
            t.sleep(.1)

        playerInput = input(
            "Type command... "
        ).lower().strip()

        if playerInput == "/name":
            name = input("Name? ...").strip()
            print("Your name is " + name)
            saveGame(True)

        elif playerInput == "/balance":
            print(name + "'s balance:", balance)

        elif playerInput == "/play":
            difficulty = getDifficulty()

            playing = True
            result = playRound(difficulty)
            playing = False

            recordResult("classic", result)

            print("Balance:", balance)

        elif playerInput == "/endless":
            difficulty = getDifficulty(True)

            playing = True
            endlessMode(difficulty)
            playing = False

            saveGame(True)

        elif playerInput == "/42":
            difficulty = getDifficulty()

            playing = True
            mode42(difficulty)
            playing = False

            saveGame(True)

        elif playerInput == "/stats":
            displayStats()

        elif playerInput == "/save":
            saveGame()

        elif playerInput == "/reset":
            confirmation = input(
                "Type RESET to delete all progress: "
            )

            if confirmation == "RESET":
                balance = 500
                difficulty = 1

                for mode in ["classic", "endless", "42"]:
                    stats[mode] = {
                        "wins": 0,
                        "losses": 0,
                        "draws": 0
                    }

                stats["highest42"] = 0
                stats["highestEndlessDifficulty"] = 0

                saveGame(True)
                print("Progress reset!")

            else:
                print("Reset cancelled.")

        elif playerInput == "/quit":
            print("Goodbye, " + name + "!")
            break

        else:
            print("Unknown command.")

        t.sleep(.5)

except (KeyboardInterrupt, EOFError):
    print("\nClosing game...")

finally:
    saveGame()