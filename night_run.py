import os
import random
import sys
import time
from dataclasses import dataclass, field
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
PURPLE = "\033[38;5;141m"
PINK = "\033[38;5;212m"
CYAN = "\033[38;5;117m"
GREEN = "\033[38;5;114m"
YELLOW = "\033[38;5;221m"
RED = "\033[38;5;203m"
WHITE = "\033[38;5;252m"
GREY = "\033[38;5;244m"
WIDTH = 76
HEIGHT = 20
def color(value, shade):
    return f"{shade}{value}{RESET}"
def clear():
    os.system("cls" if os.name == "nt" else "clear")
def pause():
    input(color("\n  press enter to continue ", GREY))
def line(char="─", width=WIDTH):
    return char * width
def panel(title, rows, width=WIDTH):
    top = "╭" + "─" * (width - 2) + "╮"
    bottom = "╰" + "─" * (width - 2) + "╯"
    print(color(top, GREY))
    heading = f"  {title}"
    print(color("│", GREY) + color(heading, PURPLE + BOLD) + " " * max(0, width - len(heading) - 2) + color("│", GREY))
    print(color("├" + "─" * (width - 2) + "┤", GREY))
    for row in rows:
        visible = len(row)
        print(color("│", GREY) + row + " " * max(0, width - visible - 2) + color("│", GREY))
    print(color(bottom, GREY))
def header(location, depth, credits):
    print(color("  HOLLOW / NIGHT 2026", WHITE + BOLD))
    print(color("  ZERO AI  ·  PURE SKILLS  ·  TERMINAL EDITION", GREY))
    print(color(line(), GREY))
    left = f"  SECTOR {location:<18} DEPTH {depth:02d}"
    right = f"CREDITS {credits:04d}  "
    print(color(left, PURPLE) + " " * max(1, WIDTH - len(left) - len(right)) + color(right, YELLOW))
    print()
def bar(value, maximum, width=18, shade=GREEN):
    filled = int(width * max(0, value) / maximum) if maximum else 0
    return color("█" * filled, shade) + color("░" * (width - filled), GREY)
@dataclass
class Player:
    name: str = "Runner"
    hp: int = 100
    max_hp: int = 100
    energy: int = 5
    max_energy: int = 5
    attack: int = 12
    armor: int = 2
    credits: int = 0
    medkits: int = 2
    depth: int = 1
    xp: int = 0
    level: int = 1
    weapon: str = "Worn pulse blade"
    inventory: list = field(default_factory=list)
@dataclass
class Enemy:
    name: str
    hp: int
    attack: int
    armor: int
    reward: int
    xp: int
    symbol: str
ENEMIES = [
    ("Scrap drone", 32, 8, 1, 18, 12, "◈"),
    ("Tunnel crawler", 42, 10, 2, 24, 16, "⌁"),
    ("Rogue sentinel", 58, 13, 3, 35, 22, "▣"),
    ("Night stalker", 70, 15, 4, 48, 30, "◆"),
    ("Core warden", 95, 18, 5, 75, 42, "◉"),
]
ITEMS = [
    ("Medkit", "Restore 35 health", 28),
    ("Battery", "Restore 2 energy", 22),
    ("Plating", "Gain 1 permanent armor", 65),
    ("Edge module", "Gain 3 permanent attack", 80),
]
class NightRun:
    def __init__(self):
        self.player = Player()
        self.running = True
        self.log = [
            "Connection established.",
            "A signal is repeating below the city.",
            "Find the source. Get out alive."
        ]
        self.rooms_cleared = 0
        self.boss_defeated = False
    def add_log(self, message):
        self.log.append(message)
        self.log = self.log[-5:]
    def screen(self, title="RUN STATUS"):
        clear()
        p = self.player
        header("LOWER GRID", p.depth, p.credits)
        stats = [
            f"  {color(p.name, WHITE + BOLD)}   LVL {p.level}   XP {p.xp}/{p.level * 35}",
            f"  HP      {bar(p.hp, p.max_hp, 22, RED)}  {p.hp:>3}/{p.max_hp}",
            f"  ENERGY  {bar(p.energy, p.max_energy, 22, CYAN)}  {p.energy:>3}/{p.max_energy}",
            f"  ATTACK  {p.attack:<3}     ARMOR  {p.armor:<3}     MEDKITS  {p.medkits}",
            f"  WEAPON  {p.weapon}"
        ]
        panel(title, stats)
        print()
        panel("RECENT ACTIVITY", [f"  {color('›', PURPLE)} {entry}" for entry in self.log])
        print()
    def ask(self, prompt="  command"):
        return input(color(prompt + "  › ", PURPLE + BOLD)).strip().lower()
    def intro(self):
        clear()
        title = [
            "",
            "  ██╗  ██╗ ██████╗ ██╗     ██╗      ██████╗ ██╗    ██╗",
            "  ██║  ██║██╔═══██╗██║     ██║     ██╔═══██╗██║    ██║",
            "  ███████║██║   ██║██║     ██║     ██║   ██║██║ █╗ ██║",
            "  ██╔══██║██║   ██║██║     ██║     ██║   ██║██║███╗██║",
            "  ██║  ██║╚██████╔╝███████╗███████╗╚██████╔╝╚███╔███╔╝",
            "  ╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚══════╝ ╚═════╝  ╚══╝╚══╝",
            "",
            "                 NIGHT RUN  /  TERMINAL BUILD",
            ""
        ]
        for row in title:
            print(color(row, PURPLE + BOLD))
        panel("MISSION BRIEF", [
            "  A dead network has woken up beneath the city.",
            "  Descend through five sectors, collect credits and survive.",
            "  Every room is a choice. Every fight costs something.",
            "",
            color("  W A S D", CYAN) + "  navigate menus     " + color("ENTER", CYAN) + "  confirm"
        ])
        print()
        name = input(color("  runner handle › ", PURPLE + BOLD)).strip()
        if name:
            self.player.name = name[:16]
        self.add_log(f"Runner identity set to {self.player.name}.")
        self.add_log("Mission accepted. Descent authorized.")
        pause()
    def status(self):
        self.screen("RUNNER PROFILE")
        p = self.player
        print(color("  LOADOUT", PURPLE + BOLD))
        print(f"  weapon       {p.weapon}")
        print(f"  attack       {p.attack}")
        print(f"  armor        {p.armor}")
        print(f"  medkits      {p.medkits}")
        print(f"  rooms cleared {self.rooms_cleared}")
        pause()
    def choose_room(self):
        options = [
            ("1", "HOSTILE CONTACT", "A machine is guarding the route.", RED),
            ("2", "SUPPLY CACHE", "A sealed container is nearby.", GREEN),
            ("3", "DATA TERMINAL", "An old terminal still has power.", CYAN),
            ("4", "QUIET CORRIDOR", "Catch your breath and move on.", GREY),
        ]
        self.screen("SECTOR SCAN")
        print(color("  FOUR SIGNALS DETECTED", PURPLE + BOLD))
        print()
        for key, name, description, shade in options:
            print(f"  {color('[' + key + ']', shade + BOLD)}  {color(name, WHITE + BOLD)}")
            print(f"      {color(description, GREY)}")
            print()
        choice = self.ask("select route")
        if choice not in {"1", "2", "3", "4"}:
            self.add_log("Invalid route. Scanner returned no selection.")
            return
        self.rooms_cleared += 1
        if choice == "1":
            self.combat()
        elif choice == "2":
            self.cache()
        elif choice == "3":
            self.terminal_event()
        else:
            self.rest()
    def make_enemy(self):
        index = min(len(ENEMIES) - 1, (self.player.depth - 1) // 1)
        data = ENEMIES[index]
        scale = max(0, self.player.depth - 1)
        return Enemy(
            data[0],
            data[1] + scale * 5,
            data[2] + scale * 2,
            data[3] + scale // 2,
            data[4] + scale * 5,
            data[5] + scale * 3,
            data[6]
        )
    def combat_view(self, enemy, message=""):
        self.screen("HOSTILE CONTACT")
        print(color(f"  {enemy.symbol}  {enemy.name.upper()}", RED + BOLD))
        print(f"  integrity  {bar(enemy.hp, max(1, enemy.hp + 1), 28, RED)}  {enemy.hp} HP")
        print(f"  threat     {enemy.attack}     armor {enemy.armor}")
        print()
        if message:
            print(color("  " + message, YELLOW))
        print()
        print(color("  [1] STRIKE       [2] HEAVY ATTACK", WHITE))
        print(color("  [3] USE MEDKIT   [4] RECOVER ENERGY", WHITE))
        print(color("  [5] ATTEMPT ESCAPE", GREY))
        print()
    def combat(self):
        enemy = self.make_enemy()
        self.add_log(f"Hostile contact: {enemy.name}.")
        message = "The target has locked on."
        while enemy.hp > 0 and self.player.hp > 0:
            self.combat_view(enemy, message)
            choice = self.ask("combat")
            p = self.player
            if choice == "1":
                damage = max(1, p.attack + random.randint(-3, 4) - enemy.armor)
                enemy.hp -= damage
                message = f"You strike for {damage} damage."
            elif choice == "2":
                if p.energy < 2:
                    message = "Not enough energy for a heavy attack."
                    continue
                p.energy -= 2
                damage = max(2, p.attack * 2 + random.randint(-2, 5) - enemy.armor)
                enemy.hp -= damage
                message = f"Heavy attack lands for {damage} damage."
            elif choice == "3":
                if p.medkits < 1:
                    message = "No medkits remaining."
                    continue
                if p.hp == p.max_hp:
                    message = "Health is already full."
                    continue
                p.medkits -= 1
                healed = min(35, p.max_hp - p.hp)
                p.hp += healed
                message = f"Medkit restored {healed} HP."
            elif choice == "4":
                gained = min(2, p.max_energy - p.energy)
                p.energy += gained
                message = f"Recovered {gained} energy."
            elif choice == "5":
                if random.random() < 0.45:
                    self.add_log("Escape successful. The route is still open.")
                    return
                message = "Escape failed. The enemy closes in."
            else:
                message = "Choose a valid combat action."
                continue
            if enemy.hp > 0:
                incoming = max(1, enemy.attack + random.randint(-2, 3) - p.armor)
                p.hp -= incoming
                message += f" Enemy hits for {incoming}."
            if p.hp <= 0:
                break
        if self.player.hp <= 0:
            self.add_log("Runner signal lost.")
            return
        reward = enemy.reward
        self.player.credits += reward
        self.player.xp += enemy.xp
        self.add_log(f"{enemy.name} disabled. +{reward} credits.")
        self.check_level()
        pause()
    def check_level(self):
        p = self.player
        needed = p.level * 35
        if p.xp >= needed:
            p.xp -= needed
            p.level += 1
            p.max_hp += 12
            p.hp = min(p.max_hp, p.hp + 20)
            p.attack += 2
            self.add_log(f"LEVEL UP. You are now level {p.level}.")
    def cache(self):
        self.screen("SUPPLY CACHE")
        roll = random.random()
        if roll < 0.35:
            amount = random.randint(25, 55)
            self.player.credits += amount
            message = f"Recovered {amount} credits."
        elif roll < 0.68:
            self.player.medkits += 1
            message = "Found one medkit."
        else:
            self.player.energy = min(self.player.max_energy, self.player.energy + 2)
            message = "Battery pack restored energy."
        self.add_log(message)
        panel("CACHE OPENED", [f"  {color(message, GREEN + BOLD)}", "", "  The container locks itself again."])
        pause()
    def terminal_event(self):
        self.screen("DATA TERMINAL")
        codes = ["EMBER", "GHOST", "STATIC", "ORBIT", "NIGHT"]
        answer = random.choice(codes)
        scrambled = list(answer)
        random.shuffle(scrambled)
        hint = "".join(scrambled)
        panel("ACCESS CHALLENGE", [
            "  A scrambled access key is displayed.",
            f"  KEY FRAGMENT: {color(hint, CYAN + BOLD)}",
            "  Unscramble the letters to unlock the terminal.",
            "  You have three attempts."
        ])
        success = False
        for attempt in range(3):
            guess = self.ask(f"attempt {attempt + 1}/3").upper()
            if guess == answer:
                success = True
                break
            print(color("  Access denied.", RED))
        if success:
            reward = random.randint(35, 65)
            self.player.credits += reward
            self.player.xp += 10
            self.add_log(f"Terminal cracked. +{reward} credits, +10 XP.")
            print(color(f"\n  ACCESS GRANTED  +{reward} CREDITS", GREEN + BOLD))
            self.check_level()
        else:
            self.add_log("Terminal locked. Security trace detected.")
            self.player.hp = max(1, self.player.hp - 8)
            print(color("\n  ACCESS DENIED  -8 HP", RED + BOLD))
        pause()
    def rest(self):
        self.screen("QUIET CORRIDOR")
        p = self.player
        hp = min(18, p.max_hp - p.hp)
        energy = min(2, p.max_energy - p.energy)
        p.hp += hp
        p.energy += energy
        self.add_log(f"Quiet corridor: +{hp} HP, +{energy} energy.")
        panel("SYSTEM RECOVERY", [
            f"  Health restored  {color('+' + str(hp), GREEN)}",
            f"  Energy restored  {color('+' + str(energy), CYAN)}",
            "",
            "  No movement detected nearby."
        ])
        pause()
    def shop(self):
        while True:
            self.screen("BLACK MARKET")
            print(color("  An abandoned service bot offers a few upgrades.", GREY))
            print()
            for index, item in enumerate(ITEMS, 1):
                name, description, price = item
                print(f"  [{index}] {color(name, WHITE + BOLD):<26} {description:<25} {color(str(price) + ' cr', YELLOW)}")
            print()
            print(color("  [5] Leave market", GREY))
            choice = self.ask("purchase")
            if choice == "5":
                return
            if choice not in {"1", "2", "3", "4"}:
                continue
            name, description, price = ITEMS[int(choice) - 1]
            if self.player.credits < price:
                self.add_log(f"Purchase failed: {name} costs {price} credits.")
                continue
            self.player.credits -= price
            if name == "Medkit":
                self.player.medkits += 1
            elif name == "Battery":
                self.player.energy = min(self.player.max_energy, self.player.energy + 2)
            elif name == "Plating":
                self.player.armor += 1
            elif name == "Edge module":
                self.player.attack += 3
            self.add_log(f"Purchased {name}.")
            print(color(f"\n  INSTALLED: {name}", GREEN + BOLD))
            pause()
    def boss_room(self):
        self.screen("SIGNAL SOURCE")
        panel("CORE CHAMBER", [
            "  The repeating signal is coming from a machine",
            "  that should have been offline for decades.",
            "",
            color("  CORE WARDEN ONLINE", RED + BOLD),
            "  No exit route will open until it is disabled."
        ])
        pause()
        enemy = Enemy("The Hollow Core", 155, 20, 6, 180, 80, "◉")
        self.add_log("The Hollow Core has awakened.")
        message = "The chamber lights turn red."
        while enemy.hp > 0 and self.player.hp > 0:
            self.combat_view(enemy, message)
            choice = self.ask("core combat")
            p = self.player
            if choice == "1":
                damage = max(1, p.attack + random.randint(0, 4) - enemy.armor)
                enemy.hp -= damage
                message = f"Direct strike: {damage} damage."
            elif choice == "2" and p.energy >= 2:
                p.energy -= 2
                damage = max(2, p.attack * 2 + random.randint(1, 5) - enemy.armor)
                enemy.hp -= damage
                message = f"Charged strike: {damage} damage."
            elif choice == "3" and p.medkits > 0 and p.hp < p.max_hp:
                p.medkits -= 1
                healed = min(35, p.max_hp - p.hp)
                p.hp += healed
                message = f"Medkit restored {healed} HP."
            elif choice == "4":
                p.energy = min(p.max_energy, p.energy + 2)
                message = "Energy reserves recharged."
            else:
                message = "That action is unavailable."
                continue
            if enemy.hp > 0:
                incoming = max(2, enemy.attack + random.randint(-2, 4) - p.armor)
                p.hp -= incoming
                message += f" Core pulse deals {incoming}."
        if self.player.hp > 0:
            self.boss_defeated = True
            self.player.credits += enemy.reward
            self.add_log("Core disabled. The signal has stopped.")
            self.victory()
        else:
            self.add_log("Runner signal lost in the core chamber.")
    def victory(self):
        clear()
        print()
        panel("SIGNAL TERMINATED", [
            "",
            color("  THE CITY IS QUIET AGAIN.", GREEN + BOLD),
            "",
            f"  Runner       {self.player.name}",
            f"  Final level  {self.player.level}",
            f"  Credits      {self.player.credits}",
            f"  Rooms        {self.rooms_cleared}",
            "",
            "  Extraction confirmed. Mission complete.",
            ""
        ])
        self.running = False
        pause()
    def game_over(self):
        clear()
        print()
        panel("CONNECTION LOST", [
            "",
            color("  RUNNER SIGNAL NOT FOUND.", RED + BOLD),
            "",
            f"  Runner       {self.player.name}",
            f"  Depth        {self.player.depth}",
            f"  Rooms        {self.rooms_cleared}",
            f"  Credits      {self.player.credits}",
            "",
            "  The lower grid keeps its secrets.",
            ""
        ])
        self.running = False
        pause()
    def hub(self):
        while self.running and self.player.hp > 0:
            self.screen("COMMAND DECK")
            print(color("  [1] DESCEND TO NEXT SECTOR", WHITE + BOLD))
            print(color("  [2] BLACK MARKET", WHITE))
            print(color("  [3] RUNNER PROFILE", WHITE))
            print(color("  [4] QUIT RUN", GREY))
            print()
            choice = self.ask("deck")
            if choice == "1":
                if self.player.depth > 5:
                    self.boss_room()
                    if self.boss_defeated:
                        break
                else:
                    self.choose_room()
                    if self.player.hp > 0:
                        self.player.depth += 1
                        if self.player.depth == 6:
                            self.add_log("A massive signal is blocking the next route.")
            elif choice == "2":
                self.shop()
            elif choice == "3":
                self.status()
            elif choice == "4":
                self.running = False
                break
            if self.player.hp <= 0:
                self.game_over()
    def run(self):
        self.intro()
        self.hub()
        if not self.boss_defeated and self.player.hp > 0:
            clear()
            panel("RUN ENDED", [
                "  You left the lower grid before the signal was found.",
                f"  Final credits: {self.player.credits}",
                f"  Rooms cleared: {self.rooms_cleared}"
            ])
def main():
    try:
        NightRun().run()
    except KeyboardInterrupt:
        print(color("\n\n  Session interrupted. Runner disconnected.", GREY))
    except EOFError:
        print(color("\n  Input stream closed. Runner disconnected.", GREY))
if __name__ == "__main__":
    main()
