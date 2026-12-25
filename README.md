# Roulette table

A roulette game that runs in the browser, plus a strategy lab that shows why betting systems don't beat the house edge.

**Play it:** https://marchez-z.github.io/roulette-table/

![The roulette table, with chips on red and 17](docs/table.png)

Everything is in one file, `index.html`. There is no build step and nothing to install. Open it in a browser, or serve the folder.

## The table

- **Wheels:** European single-zero (house edge 2.70%) or American double-zero (5.26%).
- **Bets:** every inside and outside bet, plus the five-number basket on the American layout.
- **Racetrack:** neighbour bets and the called bets (Tiers, Orphelins, Voisins, Zéro), on the European wheel only.
- **Payout map:** shows on each number what your current bets would win or lose.
- **Session tools:** stop loss, take profit, the La Partage rule, saved bets and auto-play.
- **Betting systems:** Martingale, Paroli, D'Alembert, Fibonacci, Labouchère, or a custom multiplier.
- **Session panel:** your result charted against what the house edge predicts, with a spin log you can copy as CSV.
- **Phone layout:** the felt turns vertical on narrow screens.
- **Keyboard:** Space spins, U undo, C clear, R rebet, D double, A auto-play, M payout map, 1–5 pick a chip.

## Strategy lab

Runs your current bet and system over many simulated sessions:

![Results of 200 simulated sessions of 1,000 spins each](docs/strategy-lab.png)

- **Results:** a distribution of results, the longest losing runs, and the edge you actually paid.
- **Compare:** every system on the same sequence of spins.
- **Bankroll risk:** a chart of how often a session goes broke at bankrolls from 5 to 500 units.
- **Seed:** set one to get repeatable runs.

## Command-line simulator

`roulette_sim.py` is a separate Python 3 script with no dependencies:

```sh
python roulette_sim.py red:10 -n 1000
python roulette_sim.py 17:1 -n 50 --show
python roulette_sim.py            # interactive mode
```

Run `python roulette_sim.py --help` for every option, including `--american`.

The game and the simulator are for learning and fun. They use no real money.
