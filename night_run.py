import os
import random
import sys
import time
from types import SimpleNamespace

try:
    import msvcrt
except ImportError:
    msvcrt = None
    import termios
    import tty

RESET, BOLD = "\033[0m", "\033[1m"
ARROWS = {"\x1b[A": "up", "\x1bOA": "up", "\x1b[B": "down", "\x1bOB": "down", "\r": "enter", "\n": "enter"}
PURPLE, PINK, CYAN = "\033[38;5;141m", "\033[38;5;212m", "\033[38;5;117m"
GREEN, YELLOW, RED = "\033[38;5;114m", "\033[38;5;221m", "\033[38;5;203m"
WHITE, GREY = "\033[38;5;252m", "\033[38;5;244m"
ENEMIES = [
    ("Scrap drone", 32, 8, 1, 18, 12, "<[o_o]>"),
    ("Tunnel crawler", 42, 10, 2, 24, 16, "/\\(°°)/\\"),
    ("Rogue sentinel", 58, 13, 3, 35, 22, "[|◉|]"),
    ("Night stalker", 70, 15, 4, 48, 30, "^(>.<)^"),
    ("Core warden", 95, 18, 5, 75, 42, "═╣◉◉╠═"),
]
BOSS = ("The Hollow Core", 155, 20, 6, 180, 80, "(( ◉ ))")
ITEMS = [("Medkit", 28, "+1 medkit"), ("Battery", 22, "+2 energy"),
         ("Plating", 65, "+1 armor"), ("Edge module", 80, "+3 attack")]


def color(text, shade):
    return f"{shade}{text}{RESET}"


def bar(value, maximum, shade, width=24):
    filled = max(int(value > 0), round(width * value / maximum))
    return color("█" * filled, shade) + color("░" * (width - filled), GREY)


def panel(title, rows, shade=GREY):
    top, bottom = color(f"╭─ {title} " + "─" * (60 - len(title)), shade), color("╰" + "─" * 63, shade)
    return [top] + [color("│ ", shade) + row for row in rows] + [bottom]


def draw(lines):
    print("\033[H\033[2J" + "\n".join(lines), flush=True)


def read_key():
    if msvcrt:
        key = msvcrt.getwch()
        if key in ("\x00", "\xe0"):
            return {"H": "up", "P": "down"}.get(msvcrt.getwch(), "")
        if key == "\x03":
            raise KeyboardInterrupt
    else:
        fd = sys.stdin.fileno()
        saved = termios.tcgetattr(fd)
        try:
            tty.setcbreak(fd)
            termios.tcflush(fd, termios.TCIFLUSH)
            key = os.read(fd, 8).decode(errors="ignore")
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, saved)
        if key in ("", "\x04"):
            raise EOFError
    return ARROWS.get(key, key.lower())


class NightRun:
    def __init__(self):
        self.p = SimpleNamespace(name="Runner", hp=100, max_hp=100, energy=5, attack=12, armor=2,
                                 credits=0, medkits=2, depth=1, xp=0, level=1)
        self.running, self.rooms = True, 0
        self.log = "A signal is repeating below the city."

    def hud(self):
        p = self.p
        nodes = [color("▲" if n == 6 else "●" if n < p.depth else "◉" if n == p.depth else "○",
                       PINK if n == p.depth else GREEN if n < p.depth else GREY) for n in range(1, 7)]
        title = color("  HOLLOW / NIGHT 2026", WHITE + BOLD)
        tagline = color("  ZERO AI  ·  PURE SKILLS  ·  TERMINAL EDITION", GREY)
        return [title, tagline, "", "  route  " + color("───", GREY).join(nodes), ""] + panel(p.name, [
            f"level {p.level}   xp {p.xp}/{p.level * 35}   " + color(f"{p.credits} credits", YELLOW),
            f"health  {bar(p.hp, p.max_hp, RED)}  {p.hp}/{p.max_hp}",
            f"energy  {bar(p.energy, 5, CYAN)}  {p.energy}/5",
            f"attack {p.attack}   armor {p.armor}   medkits {p.medkits}"])

    def menu(self, title, body, options):
        cursor = 0
        while True:
            rows = []
            for i, (label, hint, enabled) in enumerate(options):
                marker = color("▶", PINK) if i == cursor else " "
                shade = GREY if not enabled else PINK + BOLD if i == cursor else WHITE
                rows.append(f"{marker} {i + 1}  {color(label.ljust(18), shade)}{color(hint, GREY)}")
            rows += ["", color("↑↓ or W/S move   enter confirm   number picks instantly", GREY)]
            draw(self.hud() + [""] + body + [""] + panel(title, rows, PURPLE))
            key = read_key()
            if key in ("up", "w", "down", "s"):
                cursor = (cursor + (1 if key in ("down", "s") else -1)) % len(options)
                continue
            if key.isdecimal() and 0 < int(key) <= len(options):
                cursor, key = int(key) - 1, "enter"
            if key == "enter" and options[cursor][2]:
                return cursor

    def notice(self, title, rows, shade=GREEN):
        draw(self.hud() + [""] + panel(title, rows, shade) + [color("  press any key to continue", GREY)])
        read_key()

    def intro(self):
        draw([])
        for text in ("H O L L O W   /   N I G H T   R U N", "A dead network has woken up beneath the city.",
                     "Descend five sectors. Find the source. Get out alive."):
            for char in "  " + text:
                print(color(char, PURPLE + BOLD), end="", flush=True)
                time.sleep(0.015)
            print("\n")
        self.p.name = input(color("  runner handle › ", PINK)).strip()[:16] or "Runner"

    def arena(self, enemy, message, shade=RED):
        return panel("hostile", [
            color(enemy.art, shade) + "  " + color(enemy.name, WHITE + BOLD),
            f"{bar(enemy.hp, enemy.max_hp, RED)}  {enemy.hp}/{enemy.max_hp}",
            color(f"attack {enemy.attack}   armor {enemy.armor}", GREY)], RED) + [color("  " + message, YELLOW)]

    def hit(self, enemy, damage, message):
        start, end = enemy.hp, max(0, enemy.hp - damage)
        for step in range(1, 7):
            enemy.hp = start - (start - end) * step // 6
            draw(self.hud() + [""] + self.arena(enemy, message, WHITE + BOLD if step % 2 else RED))
            time.sleep(0.07)

    def fight(self, stats, can_escape):
        p = self.p
        name, hp, attack, armor, reward, xp, art = stats
        enemy = SimpleNamespace(name=name, hp=hp, max_hp=hp, attack=attack, armor=armor, art=art)
        message = "The target has locked on."
        while p.hp > 0:
            options = [
                ("Strike", "reliable damage", True),
                ("Heavy attack", "double power, 2 energy", p.energy >= 2),
                ("Use medkit", "+35 health", p.medkits > 0 and p.hp < p.max_hp),
                ("Recover", "+2 energy", p.energy < 5)] + ([("Escape", "45% chance", True)] if can_escape else [])
            choice = self.menu("your move", self.arena(enemy, message), options)
            if choice < 2:
                p.energy -= 2 * choice
                damage = max(1, p.attack * (choice + 1) + random.randint(-2, 4) - enemy.armor)
                message = f"You hit for {damage}."
                self.hit(enemy, damage, message)
            elif choice == 2:
                p.medkits, p.hp = p.medkits - 1, min(p.max_hp, p.hp + 35)
                message = "Medkit applied."
            elif choice == 3:
                p.energy = min(5, p.energy + 2)
                message = "Energy recovered."
            elif random.random() < 0.45:
                self.log = "Escaped. The route is still open."
                return False
            else:
                message = "Escape failed."
            if enemy.hp == 0:
                return self.reward(name, reward, xp)
            incoming = max(1, enemy.attack + random.randint(-2, 3) - p.armor)
            p.hp = max(0, p.hp - incoming)
            message += f" {name} hits back for {incoming}."
        return False

    def reward(self, source, credits, xp):
        p = self.p
        p.credits, p.xp, self.log = p.credits + credits, p.xp + xp, f"{source} cleared. +{credits} credits."
        rows = [f"+{credits} credits   +{xp} xp"]
        if p.xp >= p.level * 35:
            p.xp -= p.level * 35
            p.level, p.max_hp, p.attack = p.level + 1, p.max_hp + 12, p.attack + 2
            p.hp = min(p.max_hp, p.hp + 20)
            rows.append(color(f"Level up. You are now level {p.level}.", PINK + BOLD))
        self.notice("success", rows)
        return True

    def combat(self):
        depth = self.p.depth - 1
        name, hp, attack, armor, reward, xp, art = ENEMIES[min(depth, 4)]
        hp, attack, armor = hp + depth * 5, attack + depth * 2, armor + depth // 2
        self.fight((name, hp, attack, armor, reward + depth * 5, xp + depth * 3, art), True)

    def cache(self):
        p = self.p
        for step in range(1, 5):
            draw(self.hud() + ["", color(f"  opening cache  {'■' * step}{'□' * (4 - step)}", CYAN)])
            time.sleep(0.2)
        roll = random.random()
        if roll < 0.35:
            amount = random.randint(25, 55)
            p.credits += amount
            self.log = f"Recovered {amount} credits."
        elif roll < 0.68:
            p.medkits += 1
            self.log = "Found one medkit."
        else:
            p.energy = min(5, p.energy + 2)
            self.log = "Battery pack restored energy."
        self.notice("cache opened", [self.log])

    def terminal(self):
        answer = random.choice(["EMBER", "GHOST", "STATIC", "ORBIT", "NIGHT"])
        key = answer
        while key == answer:
            key = "".join(random.sample(answer, len(answer)))
        for left in (3, 2, 1):
            draw(self.hud() + [""] + panel("access challenge", [
                "scrambled key   " + color("  ".join(key), CYAN + BOLD),
                "attempts left   " + color("◆ " * left, YELLOW)], CYAN))
            if input(color("\n  unscramble › ", PINK)).strip().upper() == answer:
                self.reward("Terminal", random.randint(35, 65), 10)
                return
        self.p.hp, self.log = max(1, self.p.hp - 8), "Security trace detected."
        self.notice("access denied", [f"The key was {answer}.  -8 health"], RED)

    def rest(self):
        self.p.hp, self.p.energy = min(self.p.max_hp, self.p.hp + 18), min(5, self.p.energy + 2)
        self.log = "You catch your breath."
        self.notice("quiet corridor", ["Health and energy restored."])

    def descend(self):
        choice = self.menu("choose a signal", [color("  " + self.log, GREY)], [
            ("Hostile contact", "a machine guards the route", True),
            ("Supply cache", "a sealed container", True),
            ("Data terminal", "an old terminal with power", True),
            ("Quiet corridor", "recover and move on", True),
            ("Back", "return to the deck", True)])
        if choice < 4:
            self.rooms += 1
            (self.combat, self.cache, self.terminal, self.rest)[choice]()
            self.p.depth += self.p.hp > 0

    def shop(self):
        p = self.p
        while True:
            options = [(name, f"{price} cr   {text}", p.credits >= price and (name != "Battery" or p.energy < 5))
                       for name, price, text in ITEMS]
            choice = self.menu("black market", [color("  " + self.log, GREY)], options + [("Leave", "", True)])
            if choice == 4:
                return
            name, price, _ = ITEMS[choice]
            p.credits -= price
            p.medkits, p.armor = p.medkits + (choice == 0), p.armor + (choice == 2)
            p.energy, p.attack = min(5, p.energy + 2 * (choice == 1)), p.attack + 3 * (choice == 3)
            self.log = f"Installed: {name}."

    def finish(self, title, message, shade):
        p = self.p
        self.running = False
        self.notice(title, [
            color(message, shade + BOLD),
            f"runner {p.name}   level {p.level}   depth {p.depth}",
            f"rooms {self.rooms}   credits {p.credits}"], shade)

    def run(self):
        self.intro()
        while self.running:
            final = self.p.depth > 5
            choice = self.menu("command deck", [color("  " + self.log, GREY)], [
                ("Face the core" if final else "Descend", "final fight" if final else "scan the next sector", True),
                ("Black market", "spend your credits", True),
                ("Quit run", "", True)])
            if choice == 0 and final:
                self.notice("core chamber", [color("CORE WARDEN ONLINE. No exit.", RED + BOLD)], RED)
                if self.fight(BOSS, False):
                    self.finish("signal terminated", "The city is quiet again.", GREEN)
            elif choice == 0:
                self.descend()
            elif choice == 1:
                self.shop()
            else:
                self.finish("run ended", "You left before finding the signal.", YELLOW)
            if self.p.hp <= 0:
                self.finish("connection lost", "Runner signal not found.", RED)


def main():
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        sys.exit("Run this game in an interactive terminal.")
    if msvcrt:
        os.system("")
        sys.stdout.reconfigure(encoding="utf-8")
    print("\033[?1049h", end="")
    try:
        NightRun().run()
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        print(RESET + "\033[?1049l" + "Runner disconnected.")


if __name__ == "__main__":
    main()