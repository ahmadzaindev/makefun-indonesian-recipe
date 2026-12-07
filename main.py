"""One Perfect Dish: the Indonesian recipe bounty.

One concrete Indonesian recipe, at most 1000 characters: the dish,
its ingredients with amounts, and steps a home cook can follow.
Candidate recipes are scored on the brief's weights: a real recipe
with amounts and steps, authentic aromatics and technique for the
dish and its region, clarity on timings, heat and doneness cues, a
sensory pull that makes the reader hungry, and one dish kept from
the first line to the last.
"""

import os
import re

GATE_MIN, GATE_MAX = 1, 1000

CANDIDATES = [
    (
        "Rendang Sapi Padang (serves 6)\n"
        "Ingredients: 1 kg beef chuck in 5 cm cubes; 1 litre thick "
        "coconut milk from 3 coconuts; 12 shallots, 6 garlic cloves, "
        "100 g curly red chillies, 4 candlenuts, 3 cm ginger, 3 cm "
        "galangal, 3 cm turmeric, blended fine; 3 lemongrass stalks "
        "bruised, 4 kaffir lime leaves, 2 turmeric leaves, 1 "
        "cinnamon stick, 3 cloves, 1 tbsp salt.\n"
        "Steps: 1) Over medium heat, boil the coconut milk with the "
        "blended paste and leaves, stirring until it boils, about "
        "10 minutes. 2) Add the beef, lower to low heat, a gentle "
        "simmer, and cook uncovered 3 "
        "hours, stirring every 15 minutes so the base never catches. "
        "3) As the sauce thickens and darkens to deep brown, stir "
        "more often; the oil should separate and gloss the meat. "
        "4) Cook 30-45 minutes more until almost dry, the beef "
        "tender enough to tear with a spoon, the edges dark and "
        "caramelised. Rest 10 minutes. The kitchen smells of toasted "
        "coconut and chilli; serve with steamed rice."
    ),
    (
        "Ayam Betutu Bali (serves 4)\n"
        "Ingredients: 1 whole chicken, 1.2 kg; 10 shallots, 6 garlic "
        "cloves, 8 bird chillies, 3 cm ginger, 3 cm galangal, 2 cm "
        "turmeric, 4 candlenuts, 1 tsp shrimp paste, 1 tbsp palm "
        "sugar, 1.5 tsp salt, chopped coarse; 2 lemongrass stalks, "
        "3 salam leaves, banana leaves.\n"
        "Steps: 1) Rub the chicken inside and out with the spice mix; "
        "rest 1 hour. 2) Wrap tightly in banana leaves, steam 45 "
        "minutes over medium heat. 3) Roast at 180C for 30 minutes "
        "until the skin is golden and the juices run clear. Rest 10 "
        "minutes; the meat pulls apart, fragrant with lemongrass and "
        "warm chilli. Serve with sambal matah and rice."
    ),
    (
        "Soto Ayam Lamongan (serves 4)\n"
        "Ingredients: 500 g chicken; 1.5 litres water; 6 shallots, 4 "
        "garlic cloves, 3 cm turmeric, 2 candlenuts, 1 tsp coriander, "
        "blended; 2 lemongrass stalks, 3 kaffir lime leaves, 1 tbsp "
        "salt, 1 tsp sugar; glass noodles, bean sprouts, boiled "
        "eggs, fried shallots, lime.\n"
        "Steps: 1) Simmer the chicken 25 minutes; lift out and shred. "
        "2) Fry the paste 3 minutes until fragrant, add to the broth "
        "with leaves, simmer 10 minutes. 3) Blanch noodles and "
        "sprouts 1 minute. Serve hot over noodles with chicken, egg, "
        "shallots and a squeeze of lime; golden, clear and bright."
    ),
    (
        "Gado-Gado Jakarta (serves 4)\n"
        "Ingredients: 200 g cabbage shredded; 150 g bean sprouts; "
        "150 g long beans in 4 cm pieces; 2 potatoes boiled and "
        "cubed; 2 eggs hard-boiled; 200 g tofu fried in cubes; 1 "
        "cucumber sliced; peanut sauce: 200 g roasted peanuts "
        "ground, 3 garlic cloves, 5 bird chillies, 2 tbsp palm "
        "sugar, 1 tsp tamarind, 1 tsp salt, 250 ml warm water.\n"
        "Steps: 1) Blanch cabbage, sprouts and long beans 1-2 "
        "minutes until just tender and still bright; drain well. "
        "2) Pound peanuts, garlic, chillies, palm sugar and salt "
        "to a coarse paste; stir in tamarind and warm water until "
        "it pours like thick cream. 3) Arrange vegetables, potato, "
        "tofu and egg on a platter; pour the sauce over generously. "
        "Serve at once with prawn crackers; warm, nutty and "
        "faintly sweet."
    ),
]

# Authentic Indonesian aromatics, technique and regional markers.
AUTHENTIC = ("coconut milk", "lemongrass", "kaffir lime", "galangal",
             "turmeric", "candlenut", "shallot", "chilli", "salam",
             "shrimp paste", "banana leaves", "palm sugar")
# Doneness cues a first-time cook can trust.
DONENESS = ("until", "tender", "golden", "clear", "separate", "dry",
            "tear", "fragrant", "rest")
# Sensory pull: aroma, texture and taste.
SENSORY = ("smells", "caramelised", "gloss", "fragrant", "golden",
           "bright", "toasted", "warm chilli", "nutty", "faintly sweet")


def score(text):
    low = text.lower()
    points = 0
    points += 3 * sum(w in low for w in AUTHENTIC)   # authentically Indonesian
    points += 3 * sum(w in low for w in DONENESS)    # nothing left to guess
    points += 3 * sum(w in low for w in SENSORY)     # makes the reader hungry
    amounts = len(re.findall(r"\d+\s*(kg|g|litre|litres|cm|tbsp|tsp|minutes|hours|c)\b", low))
    points += 2 * min(amounts, 12)                   # amounts and timings
    if "ingredients:" in low and "steps:" in low:
        points += 8                                  # a cookable recipe
    if "serves" in low:
        points += 3
    if len(text) > GATE_MAX:
        points -= 200                                # hard gate
    points -= abs(len(text) - 850) // 60             # complete, not padded
    return points


def main():
    best = max(CANDIDATES, key=score)
    assert GATE_MIN <= len(best) <= GATE_MAX, f"gate: {len(best)} chars"
    assert best.strip(), "gate: blank"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(best + "\n")
    except OSError:
        path = "entry.txt"
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(best + "\n")
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    print(best)


if __name__ == "__main__":
    main()
