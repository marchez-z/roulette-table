#!/usr/bin/env python3
"""Roulette simulator: place one or more bets and spin the wheel N times.

Bet syntax  WHAT:AMOUNT
  Outside bets : red, black, odd, even, low (1-18), high (19-36),
                 dozen1, dozen2, dozen3, col1, col2, col3
  Inside bets  : comma-separated numbers; payout depends on how many numbers
                 17:5            straight  (35:1)
                 17,18:5         split     (17:1)
                 13,14,15:5      street    (11:1)
                 14,15,17,18:10  corner    (8:1)
                 1,2,3,4,5,6:10  six line  (5:1)
                 0:5             zero  (00 is also allowed with --american)

Examples
  python roulette_sim.py red:10 -n 1000
  python roulette_sim.py black:40 14,15,17,18:10 17,18,20,21:10 -n 100000
  python roulette_sim.py 17:1 -n 50 --show
  python roulette_sim.py            # interactive mode
"""
import argparse
import random
from collections import Counter

RED = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
DOUBLE_ZERO = 37  # internal code for "00"

OUTSIDE = {
    "red":    set(RED),
    "black":  set(range(1, 37)) - RED,
    "odd":    {n for n in range(1, 37) if n % 2},
    "even":   {n for n in range(1, 37) if not n % 2},
    "low":    set(range(1, 19)),
    "high":   set(range(19, 37)),
    "dozen1": set(range(1, 13)),
    "dozen2": set(range(13, 25)),
    "dozen3": set(range(25, 37)),
    "col1":   set(range(1, 37, 3)),
    "col2":   set(range(2, 37, 3)),
    "col3":   set(range(3, 37, 3)),
}
INSIDE_SIZES = {1, 2, 3, 4, 6}


def label(n):
    return "00" if n == DOUBLE_ZERO else str(n)


def colour(n):
    if n in (0, DOUBLE_ZERO):
        return "green"
    return "red" if n in RED else "black"


class Bet:
    def __init__(self, spec, american=False):
        try:
            what, amount = spec.rsplit(":", 1)
            self.amount = float(amount)
        except ValueError:
            raise ValueError(f"bad bet '{spec}': use WHAT:AMOUNT, e.g. red:10")
        if self.amount <= 0:
            raise ValueError(f"bad bet '{spec}': amount must be positive")
        what = what.strip().lower()
        if what in OUTSIDE:
            self.numbers = OUTSIDE[what]
        else:
            nums = set()
            for tok in what.split(","):
                tok = tok.strip()
                if tok == "00":
                    if not american:
                        raise ValueError("00 only exists on an American wheel (--american)")
                    nums.add(DOUBLE_ZERO)
                elif tok.isdigit() and 0 <= int(tok) <= 36:
                    nums.add(int(tok))
                else:
                    raise ValueError(f"bad bet '{spec}': unknown '{tok}'")
            if len(nums) not in INSIDE_SIZES:
                raise ValueError(f"bad bet '{spec}': inside bets cover 1,2,3,4 or 6 numbers")
            self.numbers = nums
        self.name = what
        # Standard payout: 36/k - 1 to 1 (35:1, 17:1, 11:1, 8:1, 5:1, 2:1, 1:1)
        self.payout = 36 // len(self.numbers) - 1

    def net(self, n):
        return self.amount * self.payout if n in self.numbers else -self.amount

    def __str__(self):
        return f"{self.name} x{self.amount:g} (pays {self.payout}:1)"


def simulate(bets, spins, american=False, bankroll=None, seed=None, show=False):
    rng = random.Random(seed)
    pockets = list(range(37)) + ([DOUBLE_ZERO] if american else [])
    stake = sum(b.amount for b in bets)
    net_of = {n: sum(b.net(n) for b in bets) for n in pockets}
    ev = sum(net_of.values()) / len(pockets)

    bank = 0.0
    peak = trough = 0.0
    wins = losses = pushes = 0
    hits = Counter()
    outcomes = Counter()
    played = 0
    busted = False

    for i in range(1, spins + 1):
        if bankroll is not None and bankroll + bank < stake:
            busted = True
            break
        n = rng.choice(pockets)
        r = net_of[n]
        bank += r
        played += 1
        hits[n] += 1
        outcomes[r] += 1
        wins += r > 0
        losses += r < 0
        pushes += r == 0
        peak, trough = max(peak, bank), min(trough, bank)
        if show:
            print(f"spin {i:>6}: {label(n):>2} {colour(n):<5}  {r:+10.2f}   total {bank:+12.2f}")

    wheel = "American (0, 00)" if american else "European (single 0)"
    print(f"\n=== {wheel} — {played:,} spins ===")
    print("Bets:")
    for b in bets:
        print(f"  {b}")
    print(f"Stake per spin: {stake:g}")
    print(f"Theoretical EV per spin: {ev:+.4f}  ({ev / stake:+.2%} of stake)")
    if played:
        print(f"\nWins {wins:,} ({wins / played:.2%})   losses {losses:,} ({losses / played:.2%})"
              + (f"   break-even {pushes:,}" if pushes else ""))
        print("Outcome per spin (theory | simulated):")
        for v in sorted(set(net_of.values())):
            k = sum(1 for n in pockets if net_of[n] == v)
            print(f"  {v:+10.2f}: {k:2d}/{len(pockets)} = {k / len(pockets):6.2%}   "
                  f"sim {outcomes[v]:>8,} = {outcomes[v] / played:6.2%}")
        print(f"\nFinal net: {bank:+,.2f}   avg/spin: {bank / played:+.4f}")
        print(f"Peak: {peak:+,.2f}   Trough: {trough:+,.2f}")
        print(f"Total wagered: {stake * played:,.2f}")
        top = ", ".join(f"{label(n)}×{c}" for n, c in hits.most_common(5))
        print(f"Most frequent numbers: {top}")
    if bankroll is not None:
        print(f"Bankroll: {bankroll:,.2f} -> {bankroll + bank:,.2f}"
              + (f"   BUSTED after {played:,} spins" if busted else ""))


def interactive():
    print("Roulette simulator — enter bets like  red:10   17:5   14,15,17,18:10")
    american = input("American wheel with 00? [y/N] ").strip().lower() == "y"
    bets = []
    while True:
        s = input("Bet (empty to finish): ").strip()
        if not s:
            if bets:
                break
            continue
        try:
            bets.append(Bet(s, american))
        except ValueError as e:
            print(" ", e)
    spins = int(input("How many spins? ") or 1)
    show = spins <= 100 and input("Show every spin? [Y/n] ").strip().lower() != "n"
    br = input("Starting bankroll (empty = unlimited): ").strip()
    simulate(bets, spins, american, float(br) if br else None, show=show)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("bets", nargs="*", help="bets as WHAT:AMOUNT")
    p.add_argument("-n", "--spins", type=int, default=1, help="number of spins (default 1)")
    p.add_argument("--american", action="store_true", help="use a 0/00 wheel")
    p.add_argument("--bankroll", type=float, help="stop when you can't cover the stake")
    p.add_argument("--seed", type=int, help="random seed for repeatable runs")
    p.add_argument("--show", action="store_true", help="print every spin")
    a = p.parse_args()
    if not a.bets:
        interactive()
        return
    try:
        bets = [Bet(s, a.american) for s in a.bets]
    except ValueError as e:
        p.error(str(e))
    simulate(bets, a.spins, a.american, a.bankroll, a.seed, a.show)


if __name__ == "__main__":
    main()
