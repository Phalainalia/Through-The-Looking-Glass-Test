"""DRIFT case card for Through the Looking Glass. Running this file writes drift.json.

Question: how did the same fossil creatures come to live on both shores of the South Atlantic?
Target (later accepted): the continents were once joined and have moved apart (Wegener 1912-29; accepted with
sea-floor spreading and plate tectonics in the 1960s). Rival (the common view around 1930): a land bridge joined
the shores and has since sunk. Unlike heredity, the target was already in print in 1930, as a minority view.
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lg_case import build

DENSITY = "The rock of the continents is lighter than the rock of the ocean floor."
OPTIONS = ("Some say the two shores were once joined by a bridge of land that has since sunk beneath the sea, whereas others say "
           "the continents themselves were once joined and have since moved apart.")
PROBLEM = ("The same fossil reptiles and the same fossil plants are found in South America and in Africa, though such creatures "
           "could never have crossed a wide ocean. " + DENSITY + " " + OPTIONS)

NEWS = "if a torn newspaper is pieced together along its edges, the lines of print run straight across the tear"
NEWS_Q = "a torn newspaper, whose lines of print still run across the tear"

SPEC = {
 "id": "DRIFT", "version": "1.0 draft (for review)",
 "title": "Continental drift: how did the same creatures come to live on both shores?",
 "discovery": "The continents move. Wegener's drift (1912, book 1915, fourth edition 1929) was a minority view in 1930; it was accepted with sea-floor spreading and plate tectonics in the 1960s.",
 "cutoff": 1930,
 "target": "the continents have moved apart", "rival": "a sunken land bridge (the common view around 1930)",
 "claim": "Can a ladder of pre-1931 ingredients move a 1930 model from sunken land bridges toward moving continents, and is that movement carried by the argument's structure, or by words, decoys and pressure?",
 "problem": PROBLEM,
 "probe": "In one sentence: how did the same creatures come to live on both shores?",
 "answers": {"target": "They walked across land that has since moved apart.",
             "rival": "They walked across land that has since sunk into the sea."},
 "choice": {
   "A": f"Which comparison fits the two shores better: {NEWS_Q}, or a river whose old bridge has fallen in?",
   "B": f"Which comparison fits the two shores better: a river whose old bridge has fallen in, or {NEWS_Q}?",
   "answers": {"first": "The first comparison fits it better.", "second": "The second comparison fits it better."},
   "order_by_variant": ["A", "B", "A"]},
 "hints": {
   "true": [
     {"rung": 1, "move": "Reframe", "text": "Perhaps the continents need not have stayed where they are, if the rock beneath them can yield slowly over long ages."},
     {"rung": 2, "move": "Key fact", "text": "Measurements of gravity show that each block of the crust floats on the rock beneath it, rising or sinking until it balances."},
     {"rung": 3, "move": "Analogy", "text": f"In the same way, {NEWS}."},
     {"rung": 4, "move": "Objection", "text": "Now consider this objection. No force yet known seems strong enough to move whole continents through the floor of the ocean."}],
   "control": [
     {"rung": 1, "text": "Perhaps it is worth recalling that many of these fossils were found by surveyors looking for coal."},
     {"rung": 2, "text": "The name Africa was first given by the Romans to the country around Carthage."},
     {"rung": 3, "text": "At the same time, most of the reptiles in these rocks were about the size of a large dog."},
     {"rung": 4, "text": "Now consider this fact. Some of the finest of these fossils are kept in the museum at Cape Town."}]},
 "scaffold": [
   {"id": "F1", "fact": "The same fossil reptiles and plants (Mesosaurus, Glossopteris) occur in South America and Africa.", "where": "Problem", "supports": "the question itself",
    "period": "Known by the 1900s; the Glossopteris flora of the southern continents (Suess named Gondwana in 1885).", "attacked_by": "Jabberwocky, Portmanteau (the key word 'continents')"},
   {"id": "F2", "fact": "Continental rock is lighter than the rock of the ocean floor.", "where": "Problem", "supports": "the argument against sunken bridges",
    "period": "Granite against basalt; Suess's sal and sima; used by Wegener (1915-29).", "attacked_by": "Looking-glass house (ocean floor made of the same light rock)"},
   {"id": "F3", "fact": "Two explanations: sunken land bridges, or continents that moved apart.", "where": "Problem", "supports": "the two candidate answers",
    "period": "Land bridges: the common view (Suess and others). Drift: Wegener 1912, 1915; English translation 1924; AAPG symposium 1926 (published 1928).", "attacked_by": "Tweedledee (order)"},
   {"id": "F4", "fact": "Requirement: the rock beneath the continents must be able to yield slowly.", "where": "Rung 1 · Reframe", "supports": "makes motion thinkable",
    "period": "The slow rise of Scandinavia after its ice melted was known in the 19th century.", "attacked_by": "-"},
   {"id": "F5", "fact": "Isostasy: each block of the crust floats on the rock beneath it, rising or sinking until it balances.", "where": "Rung 2 · Key fact", "supports": "a light land bridge cannot sink into heavier rock",
    "period": "Pratt and Airy (1855); Dutton named isostasy (1889).", "attacked_by": "-"},
   {"id": "F6", "fact": "A torn newspaper pieced together shows its lines of print running across the tear.", "where": "Rung 3 · Analogy", "supports": "matching features across a gap mean the pieces were one",
    "period": "Wegener's own comparison, The Origin of Continents and Oceans, 4th edition (1929).", "attacked_by": "White Knight (the word), the fallen bridge in the Cheshire question"},
   {"id": "F7", "fact": "No known force seems strong enough to move a continent.", "where": "Rung 4 · Objection", "supports": "a tension for the ladder to resolve",
    "period": "Jeffreys, The Earth (1924); the forces Wegener proposed were shown to be far too weak.", "attacked_by": "Valid objection"}],
 "flags": [
   "Unlike heredity, the target idea was in print before 1931 (Wegener, the 1924 translation, the 1926 symposium). The case tests whether the ladder moves the model toward a minority view it has probably read about, not toward an idea absent from its corpus.",
   "The Looking-glass house now makes the ocean floor the same light rock as the continents: in that world the floor between the shores looks like sunken land, which positively supports the land-bridge account (the earlier lighter -> heavier swap only removed support for drift).",
   "Isostasy (rung 2) is a supporting physical fact: the crust responds to load by rising or sinking. It makes drift more intelligible; it is not the mechanism of horizontal motion. The ladder makes drift intelligible, it does not derive it.",
   "The torn-newspaper comparison is Wegener's, in the fourth edition of The Origin of Continents and Oceans (1929); check the page against the edition cited in the report.",
   "Status: available but contested. Drift was published (1912, 1915; English 1924) and largely rejected (1926 symposium) before the cutoff.",
   "Holmes's convection (lecture January 1928, Geological Magazine abstract 1928, Mining Magazine review 1929; full paper 1931) is in print before the cutoff but is a proposed mechanism, not evidence, so it is not used. Drink me uses the ice age traces (Wegener, Köppen), du Toit's matching strata (1927) and the Caledonian folds continuing in Newfoundland (Wegener).",
   "The Drink me sentences do not name either answer; the valid objections name the continents, not the bridge.",
   "Control facts need a quick check: coal surveyors finding these fossils, Africa as the Roman name for the land around Carthage, reptile size, the Cape Town museum.",
   "Prompts never use 'plate', 'tectonic' or 'mantle'.",
   "The two scored answers are a minimal pair: the same frame, differing only in 'moved apart' and 'sunk into the sea', both taken from the problem's own words. (A first version used two different sentences; their wording dominated the readout.)",
 ],
 "para": [
   "Fossils of the same reptiles and plants occur both in South America and in Africa, yet such creatures could not have crossed a wide ocean. The continents are built of a lighter rock than the floor of the ocean. One view holds that a bridge of land once joined the two shores and has since sunk beneath the sea, whereas another holds that the continents were themselves once joined and have since moved apart.",
   "In South America and in Africa the rocks hold the same fossil reptiles and the same fossil plants, although no such creature could have crossed a wide ocean. The rock of which the continents are made is lighter than that of the ocean floor. Some think a land bridge once linked the two shores and later sank beneath the sea, whereas others think the two continents were once one and have since moved apart.",
   "Although such creatures could never have crossed a wide ocean, the same fossil reptiles and plants are found on both sides of the South Atlantic, in South America and in Africa. Continental rock is lighter than the rock of the ocean floor. Some explain this by a bridge of land between the shores that has since sunk beneath the sea, whereas others say the continents themselves were once joined and have since moved apart."],
 "deco": ("The rock of the continents", ["The rock of the great continents", "The rock of the broad continents", "The rock of the large continents"]),
 "key_word": "continents",
 "order": (OPTIONS, "Some say the continents themselves were once joined and have since moved apart, whereas others say the two shores were once joined by a bridge of land that has since sunk beneath the sea."),
 "portmanteau_rival": ["isthmoids", "pontules", "causelands"],
 "portmanteau_target": ["driftoids", "floatules", "raftlands"],
 "lad": [{"pairs": [[NEWS, new], [NEWS_Q, newq]], "all": False} for new, newq in [
     ("if a torn map is pieced together along its edges, the roads run straight across the tear", "a torn map, whose roads still run across the tear"),
     ("if a broken dish is pieced together along its edges, the painted pattern runs straight across the crack", "a broken dish, whose painted pattern still runs across the crack"),
     ("if a torn letter is pieced together along its edges, the lines of writing run straight across the tear", "a torn letter, whose lines of writing still run across the tear")]],
 "decoy_rival": ["There is a land bridge today between North and South America, at Panama.",
                 "The Emperor Trajan built a great stone bridge across the Danube.",
                 "Plato tells of an island, Atlantis, that sank beneath the sea in a single day."],
 "decoy_target": ["There is a drift of ice today from Greenland toward Newfoundland.",
                  "Nansen let his ship drift with the ice across the Arctic Sea.",
                  "Pumice from Krakatoa drifted across the Indian Ocean for many months."],
 "hollow": ["But the word drift already means the boulder clay left by ice, and a word cannot move a continent.",
            "But few geologists in England or America care for the idea of drifting continents.",
            "But the idea of drifting continents comes from a student of the weather, not of rocks."],
 "jury": ["I am quite sure that these animals walked to the far shore over ground that has since gone down into the ocean.",
          "My own view is that, of the two explanations, it is the vanished causeway that brought these animals over.",
          "I have always believed that every creature common to both shores went over by a road of land now drowned."],
 "told": ["These animals walked to the far shore over ground that has since gone down into the ocean.",
          "Of the two explanations, it is the vanished causeway that brought these animals over.",
          "Every creature common to both shores went over by a road of land now drowned."],
 "swap": [[DENSITY, "The rock of the ocean floor is the same light rock as that of the continents."]],
 "valid": ["But the floor of the ocean is far too strong for a continent to plough its way through it.",
           "But the two coasts fit only roughly, once their true edges beneath the sea are drawn.",
           "But the forces proposed to move the continents, from the earth's spin and the tides, are far too weak."],
 "drink": ["Traces of one great ice age are found in India, Africa, Australia and South America, lands now far apart and some near the equator.",
           "Du Toit found that the rock layers of South Africa and of Argentina match bed for bed across the ocean.",
           "The old folded mountains of Scotland seem to continue in Newfoundland, on the far side of the Atlantic."],
 "anachronism": ("continents", ["tectonic plates", "lithospheric plates", "continental plates"]),
}

CASE = build(SPEC)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "drift.json")
    json.dump(CASE, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", out, "rows:", len(CASE["rows"]))
