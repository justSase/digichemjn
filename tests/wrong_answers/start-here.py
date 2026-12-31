"""Expected wrong programs and other right ways for the coding exercise of the introduction (tests/regress/wrong_answers.py)."""
F = "def absorbance(e, c, d):\n"

WRONG = {
    "t5": [(F + "    return e + c + d\n", "You add the three values"), (F + "    return e * c\n", "path length d is missing"), (F + "    return e * d\n", "One factor is missing"),
           (F + "    return e * c / d\n", "You divide by one of the values"), (F + "    return e\n", "by hand and compare"),
           (F + "    return ...\n", "still a …"), (F + "    e * c * d\n", "Is a return missing?")],
}

RIGHT = {
    "t5": ["absorbance = lambda e, c, d: d * c * e\n", "import math\ndef absorbance(e, c, d):\n    return math.prod([e, c, d])\n"],
}
