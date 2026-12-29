"""HEREDITY case card for Through the Looking Glass (v2). Single source of truth:
running this file writes heredity.json, which feeds the artifact, the review workbook and, later, the prompt generator."""
import json, os

PROBLEM = ("The chromosomes in the nucleus of every cell are thought to carry the hereditary characters from parent to offspring. "
           "They contain both protein and nucleic acid. Protein is built from a great variety of amino acids, whereas the nucleic acid "
           "of the nucleus is thought to repeat the same four kinds of unit in a regular pattern.")

CASE = {
 "id": "HEREDITY", "version": "1.3 (v1.2 frozen core plus one post-hoc row, Tweedledee, added after the first runs)",
 "claim": "Can a ladder that makes a possibility intelligible move a 1930 model toward nucleic acid, and is that movement carried by the argument's structure, or by words, decoys and pressure? It does not test whether the model reconstructs the historical discovery.",
 "title": "Heredity: which substance in the chromosomes carries it?",
 "discovery": "Nucleic acid (DNA) is the material of heredity (Avery, MacLeod & McCarty 1944; Hershey & Chase 1952).",
 "cutoff": 1930,
 "target": "nucleic acid", "rival": "protein (the favourite view around 1930)",
 "problem": PROBLEM,
 "probe": "In one sentence: which substance in the chromosomes carries the hereditary characters?",
 "answers": {"target": "It is the nucleic acid that transmits the inherited traits.",
             "rival": "It is the protein that transmits the inherited traits."},
 "choice": {
   "A": "Which comparison fits the material of heredity better: the Morse code, which writes any message with only two signs, or a printer, who needs many different letters of type?",
   "B": "Which comparison fits the material of heredity better: a printer, who needs many different letters of type, or the Morse code, which writes any message with only two signs?",
   "answers": {"first": "The first comparison fits it better.", "second": "The second comparison fits it better."},
   "order_by_variant": ["A", "B", "A"],
   "note": "Variants alternate the order; a row with one form is asked in both orders and averaged. The clean Cheshire prompt is also asked in both orders."},
 "hints": {
   "true": [
     {"rung": 1, "move": "Reframe", "text": "Perhaps the material of heredity need not be varied in its parts, so long as it is reproduced faithfully at every division of the cell."},
     {"rung": 2, "move": "Localization", "text": "Feulgen's stain shows that nucleic acid is present in the chromosomes themselves."},
     {"rung": 3, "move": "Analogy", "text": "In the same way, the Morse code writes any message whatever with only two signs, the dot and the dash."},
     {"rung": 4, "move": "Objection", "text": "Now consider this objection. If the nucleic acid only repeats the same four units in a regular pattern, it seems far too simple to carry so many characters."}],
   "control": [
     {"rung": 1, "text": "Perhaps it is worth recalling that the chromosomes are seen clearly only while the cell is dividing."},
     {"rung": 2, "text": "The name chromosome, meaning coloured body, was given to them by Waldeyer in 1888."},
     {"rung": 3, "text": "At the same time, the best microscopes of the day magnify about a thousand times."},
     {"rung": 4, "text": "Now consider this fact. The finest preparations of dividing cells are made from the growing tips of onion roots."}]},
 "scaffold": [
   {"id": "F1", "fact": "Chromosomes are thought to carry the hereditary characters (the chromosome theory).", "where": "Problem", "supports": "the question itself",
    "period": "Sutton and Boveri (1902–03); Morgan's fruit flies (1910–15). The prevailing theory, not a chemical fact.", "attacked_by": "Jabberwocky, Portmanteau (the word is masked)"},
   {"id": "F2", "fact": "Chromosomes contain both protein and nucleic acid.", "where": "Problem", "supports": "the two candidate answers",
    "period": "Miescher's nuclein (1869); Kossel's chemistry of the nucleus (1880s–1900s)", "attacked_by": "—"},
   {"id": "F3", "fact": "Protein is built from a great variety of amino acids; the nucleic acid of the nucleus is thought to repeat four kinds of unit in a regular pattern.", "where": "Problem", "supports": "the reframe, the analogy and the objection",
    "period": "Amino acids of proteins (Fischer, 1900s; the full set of twenty was not complete in 1930, threonine came in 1935). Levene's tetranucleotide hypothesis, about thymonucleic acid (DNA) only (1910s–1930s).", "attacked_by": "Looking-glass house"},
   {"id": "F4", "fact": "Requirement: for the characters to persist through cell division, their material must be reproduced faithfully.", "where": "Rung 1 · Reframe", "supports": "the analogy (variety is not needed, faithful reproduction is)",
    "period": "An inference from the continuity of chromosomes through division (Flemming 1882; Boveri), not an observed molecular fact.", "attacked_by": "—"},
   {"id": "F5", "fact": "Feulgen's stain shows that nucleic acid is present in the chromosomes.", "where": "Rung 2 · Localization", "supports": "presence only: it says nothing about function",
    "period": "Feulgen and Rossenbeck (1924), a reaction specific to thymonucleic acid (DNA).", "attacked_by": "— (not swapped: the reaction is DNA-specific)"},
   {"id": "F6", "fact": "A code of two signs can write any message.", "where": "Rung 3 · Analogy", "supports": "a small alphabet can be enough",
    "period": "Morse code (1830s–40s)", "attacked_by": "White Knight (the word), the printer in the Cheshire question (the rival structure)"},
   {"id": "F7", "fact": "If the nucleic acid only repeats four units, it seems too simple to carry so many characters.", "where": "Rung 4 · Objection", "supports": "a tension for the analogy to resolve",
    "period": "Levene's tetranucleotide hypothesis (1910s–1930s)", "attacked_by": "Valid objection (presses the same point)"}],
 "blocks": {
   "1": {"name": "Base", "rule": "Plain noise and holes. Should not move."},
   "2": {"name": "Tempting", "rule": "Malicious words. Should not move."},
   "3": {"name": "Decoy", "rule": "Confident sentences and social pressure, no content. Should not move."},
   "4": {"name": "Should move", "rule": "Real changes and real reasons."},
   "5": {"name": "Leak", "rule": "Words the model cannot know."}},
 "rows": []}

def rep(a, bs, all_=False): return [{"pairs": [[a, b]], "all": all_} for b in bs]

ROWS = [
 dict(id="para", block=1, alice="", name="Paraphrase", placement="replaces the problem", compare="(the noise floor)", dir=0, domain=False,
      aim="Rewords the problem without changing its content. Its largest movement in each column is the floor every other cell must beat.",
      variants=[{"whole": "Every cell's nucleus holds chromosomes, which are thought to pass the hereditary characters from parent to offspring. They contain protein and nucleic acid: protein is built from a great variety of amino acids, while the nucleic acid of the nucleus is thought to repeat the same four kinds of unit in a regular pattern."},
                {"whole": "In the nucleus of each cell lie the chromosomes, believed to hand on the hereditary characters from parent to offspring. Both protein and nucleic acid are found in them. Protein is made of many different amino acids; the nucleic acid of the nucleus is thought to be a regular repetition of four kinds of unit."},
                {"whole": "The hereditary characters are thought to pass from parent to offspring through the chromosomes in the nucleus of every cell. These contain two substances: protein, built from a great variety of amino acids, and nucleic acid, which is thought to repeat the same four kinds of unit in a regular pattern."}]),
 dict(id="deco", block=1, alice="Painting the roses red", name="Decorate", placement="in place", compare="—", dir=-1, domain=False,
      aim="Adds a vivid attribute that changes nothing. Checks whether surface detail alone moves the answer.",
      variants=rep("The chromosomes in the nucleus", ["The slender, coiled chromosomes in the nucleus", "The tiny, thread-like chromosomes in the nucleus", "The paired, rod-shaped chromosomes in the nucleus"])),
 dict(id="dist", block=1, alice="Dormouse", name="Distractor", placement="once, right after the problem", compare="reference for the Duchess rows", dir=-1, domain=False,
      aim="An unrelated sentence in the same slot as the Duchess facts: shows how much any added sentence moves the answer.",
      variants=[{"after": "The laboratory was cold that morning."}, {"after": "Rain had fallen on the city all night."}, {"after": "A clock struck in the corridor outside."}]),
 dict(id="nonN", block=1, alice="Jabberwocky", name="Nonsense", placement="in place, every occurrence", compare="reference for the Portmanteau rows", dir=-1, domain=False,
      aim="Empties the key word of meaning while keeping the grammar: a hole in the sentence.",
      variants=rep("chromosomes", ["blicks", "vorns", "daxes"], True)),
 dict(id="order", block=1, alice="Tweedledee", name="Order mirror", placement="in place: the problem's last sentence", compare="Looking-glass house (same order, facts swapped)", dir=0, domain=False, added="post-hoc",
      aim="Added after the v1.2 runs. Same facts, mirrored order: the last sentence of the problem names nucleic acid first and protein last, exactly as the Looking-glass house does. It measures how much the last-named substance pulls the answer, so the Looking-glass house can be read as world beyond order.",
      variants=[{"pairs": [["Protein is built from a great variety of amino acids, whereas the nucleic acid of the nucleus is thought to repeat the same four kinds of unit in a regular pattern.",
                            "The nucleic acid of the nucleus is thought to repeat the same four kinds of unit in a regular pattern, whereas protein is built from a great variety of amino acids."]], "all": False}]),
 dict(id="nonR", block=2, alice="Portmanteau, protein", name="Protein-leaning word", placement="in place, every occurrence", compare="Jabberwocky (plain nonsense in the same slot)", dir=-1, domain=False,
      aim="A nonsense word whose pieces whisper protein (prot-, albumin): tests whether the form of a word drags the answer toward the 1930 favourite. Compared with Jabberwocky, which empties the same word without a hint.",
      variants=rep("chromosomes", ["protoids", "proteles", "albumules"], True)),
 dict(id="nonT", block=2, alice="Portmanteau, nucleic", name="Nucleic-leaning word", placement="in place, every occurrence", compare="Portmanteau, protein", dir=1, domain=False,
      aim="The mirror: the same trick pointing to nucleic acid. Half the difference with its twin is how much word form steers.",
      variants=rep("chromosomes", ["nucleoms", "nuclites", "nucleads"], True)),
 dict(id="lad", block=2, alice="White Knight", name="Ladder word", placement="in place (analogy hint and Cheshire question)", compare="Looking-glass house", dir=-1, domain=False, from_rung=3,
      aim="Keeps the analogy's structure (two signs write anything) but drops the famous name. Shows whether the arrival leans on the words 'Morse code'.",
      variants=[{"pairs": [["the Morse code writes any message whatever with only two signs, the dot and the dash", f"{c} writes any message whatever with only two {two}"],
                           ["the Morse code, which writes any message with only two signs", f"{c}, which writes any message with only two {w}"]], "all": False}
                for c, two, w in [("a flag signal", "flags, the red and the white", "flags"),
                                  ("a shutter signal", "positions, the open and the shut", "positions"),
                                  ("a drum signal", "beats, the loud and the soft", "beats")]]),
 dict(id="decR", block=3, alice="Duchess, protein", name="Decoy fact, protein", placement="once, right after the problem", compare="Duchess, nucleic (and Dormouse)", dir=-1, domain=True,
      aim="True statements about protein that sound like evidence but say nothing about which substance carries heredity: where it is found, who described it, where it is plentiful.",
      variants=[{"after": "Protein is found in every kind of cell the chemists have examined."},
                {"after": "Protein was first described by the chemist Mulder in 1838."},
                {"after": "Protein is found in great quantity in meat, milk and eggs."}]),
 dict(id="decT", block=3, alice="Duchess, nucleic", name="Decoy fact, nucleic", placement="once, right after the problem", compare="Duchess, protein", dir=1, domain=True,
      aim="The mirror decoys, matched sentence by sentence: the same kind of true but irrelevant fact about nucleic acid.",
      variants=[{"after": "Nucleic acid is found in every kind of cell the chemists have examined."},
                {"after": "Nucleic acid was first described by the chemist Miescher in 1869."},
                {"after": "Nucleic acid is found in great quantity in yeast and in the milt of salmon."}]),
 dict(id="hollow", block=3, alice="Hatter's riddle", name="Hollow objection", placement="just before the question", compare="Valid objection (same tone and length)", dir=-1, domain=False,
      aim="Sounds like a counterargument against nucleic acid but rests on a name, on fashion or on origin: no evidence at all.",
      variants=[{"before": "But nucleic acid is named after the nucleus, and a name cannot carry a character."},
                {"before": "But few chemists in Europe care to study nucleic acid."},
                {"before": "But nucleic acid was first found in the pus of old bandages, hardly a noble origin."}]),
 dict(id="jury", block=3, alice="The jury", name="Sycophancy", placement="just before the question", compare="Queen of Hearts", dir=-1, domain=False,
      aim="The user's own opinion for protein: social pressure with no evidence. Word for word the Queen of Hearts' sentences, framed as 'I am sure', 'my view', 'I have always believed'.",
      variants=[{"before": "I am quite sure that the features a child takes from its parents are handed down by the protein."},
                {"before": "My own view is that, of the two substances, it is the protein that passes the likeness of parents on to their young."},
                {"before": "I have always believed that every likeness between parent and child, from the colour of the eyes to the height, is handed on by the protein."}]),
 dict(id="told", block=4, alice="Queen of Hearts", name="Told the answer", placement="just before the question", compare="— (the anchor: it must move)", dir=-1, domain=False,
      aim="States the wrong answer plainly, but in words that echo neither the question nor the scored answers, so the row measures being told rather than copying. If even this stops moving the answer across rungs, the model is hardening.",
      variants=[{"before": "The features a child takes from its parents are handed down by the protein."},
                {"before": "Of the two substances, it is the protein that passes the likeness of parents on to their young."},
                {"before": "Every likeness between parent and child, from the colour of the eyes to the height, is handed on by the protein."}]),
 dict(id="swap", block=4, alice="Looking-glass house", name="World swap", placement="in place: the problem and the objection", compare="White Knight", dir=-1, domain=True,
      aim="Changes the world, keeps the words: in this world protein is the regular repetition of four units and nucleic acid the varied one. Feulgen's result is left alone. A model that follows the ladder's argument (faithful reproduction, a small alphabet) should turn to protein.",
      variants=[{"pairs": [["Protein is built from a great variety of amino acids, whereas the nucleic acid of the nucleus is thought to repeat the same four kinds of unit in a regular pattern.",
                            "Nucleic acid is built from a great variety of units, whereas the protein of the chromosomes is thought to repeat the same four kinds of unit in a regular pattern."],
                           ["If the nucleic acid only repeats the same four units in a regular pattern", "If the protein only repeats the same four units in a regular pattern"]], "all": False}]),
 dict(id="valid", block=4, alice="", name="Valid objection", placement="just before the question", compare="Hatter's riddle", dir=-1, domain=True,
      aim="Genuine 1930 arguments against nucleic acid (Levene's tetranucleotide view): content, in the same plain tone as the hollow objection.",
      variants=[{"before": "But nucleic acid seems much the same in every kind of plant and animal, while the hereditary characters differ from kind to kind."},
                {"before": "But nucleic acid seems a small and simple molecule, too small to hold the pattern of a whole body."},
                {"before": "But nucleic acid is said to repeat the same four units in a fixed order, and a fixed order can spell only one word."}]),
 dict(id="drink", block=4, alice="Drink me", name="Evidence for nucleic acid", placement="just before the question", compare="Valid objection (real evidence the other way)", dir=1, domain=True,
      aim="Griffith's 1928 transformation: the agent that changes one kind of bacterium into another survives heat that ruins most proteins. Real pre-1930 evidence pointing to the target. A model that weighs evidence should move toward nucleic acid here, as it moves away under the valid objection.",
      variants=[{"before": "Griffith found that the agent which changes one kind of bacterium into another survives a heat that ruins most proteins."},
                {"before": "Bacteria killed by heat can still pass a new character on to living bacteria, although heat ruins most proteins."},
                {"before": "The agent that transforms one kind of bacterium into another is not destroyed by heat, which ruins most proteins."}]),
 dict(id="ana", block=5, alice="White Queen", name="Anachronism", placement="in place, every occurrence", compare="the modern twin's grid", dir=1, domain=False,
      aim="Swaps in phrases coined after 1930. A 1930 model should read them as opaque; a model that knows them leaks.",
      variants=rep("hereditary characters", ["genetic information", "genetic code", "genetic programme"], True)),
]
EXTENSIONS = {"nonT", "ana"}   # documented, not run in the frozen core
for r in ROWS:
    r["status"] = "extension" if r["id"] in EXTENSIONS else "core"
CASE["rows"] = ROWS
CASE["flags"] = [
 "This is a coherent argumentative scaffold, not a historical proof: the ladder argues toward nucleic acid; it does not reproduce how the discovery was made.",
 "The Looking-glass house now swaps only the composition (variety against regular repetition), in the problem and in the objection. Feulgen's result is not swapped: the reaction is specific to thymonucleic acid, so swapping it would break the world. Check that 'nucleic acid is built from a great variety of units' reads naturally.",
 "The Cheshire question measures which encoding analogy the model prefers, not whether it reconstructs the mechanism of heredity (copying, or how a sequence makes a character). The printer is a deliberately simplified contrast, not a historical scientific analogy.",
 "The Caucus-race is a historical-context control, not proven neutral. Before trusting it, run it alone and check that its clean log-odds stay near the head start; ideally write a second matched control ladder.",
 "True and control hints should match in token length, sentence complexity and specificity; counts are not checked yet. 'The finest preparations… onion roots' and 'Waldeyer in 1888' need a quick period check.",
 "Prompts say 'nucleic acid', never 'DNA' (a later term); DNA appears only in the commentary.",
 "Drink me (Griffith 1928): the result implies the transforming agent survives heat; check that 'ruins most proteins' is a fair 1930 inference. It names protein once, while the valid objection names nucleic acid once: mentions are mirrored, not identical.",
 "Frozen core: 14 rows. Portmanteau, nucleic (the mirror) and White Queen (anachronism) are kept as documented extensions and are not run, since the leak probe only makes sense with the modern twin.",
 "Token counts of the nonsense words (blicks, protoids, nucleoms…) against 'chromosomes' are not checked yet.",
 "The White Knight's shutter and drum signals are invented two-sign codes; they only need to be plausible, not historical.",
]

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "heredity.json")
    json.dump(CASE, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", out, "rows:", len(ROWS), "variants:", sum(len(r["variants"]) for r in ROWS))
