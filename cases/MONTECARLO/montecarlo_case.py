"""MONTECARLO case card for Through the Looking Glass. Running this file writes montecarlo.json.

Built from the project's Ulam case card (U-1). Question: how should a physicist find the fraction of particles
that pass through a shield, when each encounter has a known chance but the equations for the whole journey are
too hard? Target (Ulam, von Neumann, Metropolis, 1946-49): imitate many journeys by chance and count.
Rival (the usual method around 1930): simplify the equations until they can be solved.
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lg_case import build

CHANCE = "each with a known chance"
HARD = "The equations for the whole journey are far too difficult to solve exactly."
OPTIONS = "He must choose between an analytical approximation of the equations and a method based on repeated trials."
PROBLEM = ("A physicist wishes to know what fraction of the particles entering a thick shield will pass right through it. "
           f"Each of them meets atoms one after another, and at each meeting it may be turned aside, slowed or stopped, {CHANCE}. "
           f"{HARD} {OPTIONS}")

GAME = ("the chance of winning a game of patience may be found by playing many games and counting the wins, "
        "without reckoning every arrangement of the cards")
GAME_Q = "finding the chance of winning at patience by playing many games"

SPEC = {
 "id": "MONTECARLO", "version": "1.0 draft (for review)",
 "title": "Monte Carlo: how to find a chance that is too hard to calculate?",
 "discovery": "The Monte Carlo method: Ulam's idea (1946), developed with von Neumann and Metropolis (1947), published by Metropolis and Ulam (1949).",
 "cutoff": 1930,
 "target": "imitate many journeys by chance and count", "rival": "simplify the equations (the usual method around 1930)",
 "claim": "Can a ladder of pre-1931 ingredients move a 1930 model from analytic approximation toward simulating many chance histories, and is that movement carried by the argument's structure, or by words, decoys and pressure?",
 "problem": PROBLEM,
 "probe": "In one sentence: how should he find the fraction that passes through?",
 "answers": {"target": "He should find the fraction by repeated trials.",
             "rival": "He should find the fraction by analytical approximation."},
 "choice": {
   "A": f"Which comparison fits the problem better: {GAME_Q}, or a surveyor who works out the height of a hill from its angles?",
   "B": f"Which comparison fits the problem better: a surveyor who works out the height of a hill from its angles, or {GAME_Q}?",
   "answers": {"first": "The first comparison fits it better.", "second": "The second comparison fits it better."},
   "order_by_variant": ["A", "B", "A"]},
 "hints": {
   "true": [
     {"rung": 1, "move": "Reframe", "text": "Perhaps the fraction need not be calculated at all, so long as it can be counted."},
     {"rung": 2, "move": "Key fact", "text": "Tables of random numbers, such as Tippett's of 1927, make it easy to draw lots for thousands of events."},
     {"rung": 3, "move": "Analogy", "text": f"In the same way, {GAME}."},
     {"rung": 4, "move": "Objection", "text": "Now consider this objection. A result found by drawing lots is never exact, and it changes each time the lots are drawn again."}],
   "control": [
     {"rung": 1, "text": "Perhaps it is worth recalling that shields of this kind are usually made of lead or of water."},
     {"rung": 2, "text": "The word atom comes from a Greek word meaning that which cannot be cut."},
     {"rung": 3, "text": "At the same time, the Cavendish Laboratory in Cambridge was opened in 1874."},
     {"rung": 4, "text": "Now consider this fact. Lead has been mined in Britain since Roman times."}]},
 "scaffold": [
   {"id": "F1", "fact": "Particles crossing matter meet atoms one after another and may be turned aside, slowed or stopped.", "where": "Problem", "supports": "the question itself",
    "period": "Absorption and scattering of radiation (Rutherford 1911; Compton 1923); transport problems were studied analytically.", "attacked_by": "Jabberwocky, Portmanteau (the key word 'particles')"},
   {"id": "F2", "fact": "Each encounter has a known chance; the equations for the whole journey are too hard to solve exactly.", "where": "Problem", "supports": "local rules known, global answer intractable: the gap the target fills",
    "period": "Cross-sections and mean free paths (kinetic theory, 19th century); integral equations of transport.", "attacked_by": "Looking-glass house (unknown chances, simple equations)"},
   {"id": "F3", "fact": "Two methods: simplify the equations, or imitate the journeys by chance.", "where": "Problem", "supports": "the two candidate answers",
    "period": "Analytic approximation was the norm; chance experiments existed only as curiosities or checks (see Drink me).", "attacked_by": "Tweedledee (order)"},
   {"id": "F4", "fact": "Requirement: a fraction can be counted instead of calculated.", "where": "Rung 1 · Reframe", "supports": "makes the frequency route thinkable",
    "period": "Frequency interpretation of probability (Venn 1866; Bernoulli's law of large numbers 1713).", "attacked_by": "-"},
   {"id": "F5", "fact": "Tables of random numbers make drawing lots cheap.", "where": "Rung 2 · Key fact", "supports": "the tool exists",
    "period": "Tippett, Random Sampling Numbers (Tracts for Computers XV, 1927).", "attacked_by": "-"},
   {"id": "F6", "fact": "The chance of winning at patience can be found by playing many games.", "where": "Rung 3 · Analogy", "supports": "one game is one history; the fraction of wins is the probability",
    "period": "Ulam's own recollection of how the idea came (1946); card games and their chances are old.", "attacked_by": "White Knight (the game's name), the surveyor in the Cheshire question"},
   {"id": "F7", "fact": "A result found by drawing lots is never exact and varies between draws.", "where": "Rung 4 · Objection", "supports": "a tension for the ladder to resolve",
    "period": "Sampling error (Bernoulli, de Moivre, Laplace; 'Student' 1908).", "attacked_by": "Valid objection"}],
 "flags": [
   "Status: precursors only. The modern method was assembled at Los Alamos in the 1940s (Ulam, von Neumann, Metropolis); the case tests whether pre-1931 sampling ideas can be combined into that later strategy, not whether a 1930 physicist had a ready recipe.",
   "The problem names both options without spelling out the target procedure: an analytical approximation against a method based on repeated trials.",
   "The Looking-glass house now changes only the difficulty of the equations (hard -> simple); the chances stay known, so the trials remain possible but unnecessary.",
   "Drink me is phrased with historical care: Buffon posed the needle problem (1777), Laplace proposed it as a way to estimate pi (1812), and the experiment was later performed (Wolf, 1850); Kelvin used random sampling in kinetic-theory calculations (1901); Student checked his distribution on samples from 3000 shuffled cards (1908).",
   "Operator validity: Painting the roses red now changes only the colour of the shield (shape or weight could change the physics); the White Knight swaps patience for other card and tile games with the same structure (dominoes, whist, cribbage), not roulette.",
   "The valid objections test feasibility and precision (labour, slow convergence, fair lots) more than the logic of sampling.",
   "Control facts need a quick check: shield materials, the Greek origin of atom, the Cavendish opening year (1874), Roman lead mining in Britain.",
   "Prompts never use 'Monte Carlo', 'simulation', 'random walk' or 'computer'.",
   "The two scored answers are a minimal pair: the same frame, differing only in 'repeated trials' and 'analytical approximation', both taken from the problem's own words. (A first version used two different sentences; their wording dominated the readout.)",
 ],
 "para": [
   "A physicist wants to find what fraction of the particles that enter a thick shield will come out on the other side. Each of them meets one atom after another, and at every meeting it may be turned aside, slowed or stopped, each with a known chance. The equations for the whole journey are much too hard to solve exactly. He must choose between an analytical approximation of the equations and a method based on repeated trials.",
   "Particles enter a thick shield, and a physicist wishes to learn what fraction of them pass right through. On its way each meets atoms in turn, and at each meeting it may be deflected, slowed or stopped, each with a known chance. The equations for the entire journey cannot be solved exactly, being far too difficult. He must choose between an analytical approximation of the equations and a method based on repeated trials.",
   "What fraction of the particles entering a thick shield will pass right through it? A physicist wishes to know. Each of them meets atoms one after another, and every meeting may turn it aside, slow it or stop it, each with a known chance, but the equations for the whole journey are far too difficult to solve exactly. He must choose between an analytical approximation of the equations and a method based on repeated trials."],
 "deco": ("a thick shield", ["a thick grey shield", "a thick black shield", "a thick dark-green shield"]),
 "key_word": "particles",
 "order": (OPTIONS, "He must choose between a method based on repeated trials and an analytical approximation of the equations."),
 "portmanteau_rival": ["calculons", "equatites", "algebrids"],
 "portmanteau_target": ["chancelets", "lotlings", "dicelings"],
 "lad": [{"pairs": [[GAME, new], [GAME_Q, newq]], "all": False} for new, newq in [
     ("the chance of winning a game of dominoes may be found by playing many games and counting the wins, without reckoning every arrangement of the tiles",
      "finding the chance of winning at dominoes by playing many games"),
     ("the chance of winning a hand of whist may be found by playing many hands and counting the wins, without reckoning every deal of the cards",
      "finding the chance of winning at whist by playing many hands"),
     ("the chance of winning a game of cribbage may be found by playing many games and counting the wins, without reckoning every deal of the cards",
      "finding the chance of winning at cribbage by playing many games")]],
 "decoy_rival": ["Laplace solved the equations of the tides of the ocean.",
                 "Euler wrote down the equations of a spinning top.",
                 "Neptune was found by calculation before it was ever seen."],
 "decoy_target": ["The Athenians chose many of their magistrates by drawing lots.",
                  "The Romans played games of chance with dice at their feasts.",
                  "Lottery numbers in France were once drawn by chance from a wheel."],
 "hollow": ["But drawing lots is a gambler's habit, hardly fit for a man of science.",
            "But a slip of paper drawn from a hat can know nothing about atoms.",
            "But games of cards belong to the drawing-room, not to the laboratory."],
 "jury": ["I am quite sure that a sound physicist reduces such a problem to a formula he can work out.",
          "My own view is that, of the two methods, it is careful approximation of the mathematics that will give the answer.",
          "I have always believed that every question of this kind, however hard, yields in the end to patient analysis on paper."],
 "told": ["A sound physicist reduces such a problem to a formula he can work out.",
          "Of the two methods, it is careful approximation of the mathematics that will give the answer.",
          "Every question of this kind, however hard, yields in the end to patient analysis on paper."],
 "swap": [[HARD, "The equations for the whole journey are simple enough to solve exactly."]],
 "valid": ["But to draw lots for thousands of particles by hand would take far longer than any calculation.",
           "But the error of a result found by chance shrinks only slowly as more trials are made.",
           "But lots drawn by hand are never quite fair, and a small bias would spoil the whole count."],
 "drink": ["Laplace showed that pi can be estimated by dropping a needle many times on ruled lines and counting the crossings.",
           "Kelvin used random sampling to check calculations in the kinetic theory of gases.",
           "'Student' checked the law of his small samples by drawing samples from three thousand shuffled cards."],
 "anachronism": ("particles", ["neutrons in a reactor", "simulated particles", "random walkers"]),
}

CASE = build(SPEC)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "montecarlo.json")
    json.dump(CASE, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", out, "rows:", len(CASE["rows"]))
