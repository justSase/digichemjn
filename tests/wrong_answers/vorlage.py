"""Expected wrong programs and other right ways for the coding exercises of the template (tests/regress/wrong_answers.py).

WRONG  task -> [(program, a piece of the English sentence it has to get)]
RIGHT  task -> [program, …]   every one has to be accepted
A new notebook copies this file under its own id.
"""
Y = "def y_von(a, x):\n"
Z = "def zunahme(a):\n"
H = "import numpy as np\ndef halb(phi):\n"
A = "import numpy as np\ndef abstand(x, y, tx, ty):\n    dx, dy = x - tx, y - ty\n"

WRONG = {
    "t1": [(Y + "    return a + x\n", "You add a and x"), (Y + "    return a ** x\n", "raises to a power"), (Y + "    return a\n", "by hand and compare"),
           (Y + "    return ...\n", "still a …"), (Y + "    a * x\n", "Is a return missing?")],
    "t2": [(Y + "    return a + x\n", "You add a and x"), (Y + "    return a ** x\n", "raises to a power"), (Y + "    return x\n", "by hand and compare"),
           (Y + "    return ...\n", "still a …")],
    "t3": [(Z + "    return a >= 0\n", "the line is flat"), (Z + "    return a < 0\n", "other way round"), (Z + "    return True\n", "same for every a"), (Z + "    return ...\n", "still a …")],
    "t4": [(H + "    return phi + np.pi\n", "outside [0, 2π)"), (H + "    return phi + 180\n", "180 degrees"), (H + "    return phi\n", "the old angle"),
           (H + "    return (phi + np.pi / 2) % (2 * np.pi)\n", "Half a circle more"), (H + "    return ...\n", "still a …")],
    "t5": [(A + "    return dx ** 2 + dy ** 2\n", "square root is missing"), (A + "    return abs(dx) + abs(dy)\n", "add the two sides"),
           (A + "    return -np.hypot(dx, dy)\n", "never negative"), (A + "    return abs(dx)\n", "is not right for abstand"), (A + "    return ...\n", "still a …")],
}

RIGHT = {
    "t1": [Y + "    return x * a\n", Y + "    return sum([a] * x)\n"],
    "t2": [Y + "    return float(a) * x\n"],
    "t3": [Z + "    return True if a > 0 else False\n", Z + "    if a > 0:\n        return True\n"],
    "t4": ["import math\ndef halb(phi):\n    p = phi + math.pi\n    return p - 2 * math.pi if p >= 2 * math.pi else p\n"],
    "t5": ["def abstand(x, y, tx, ty):\n    return ((tx - x) ** 2 + (ty - y) ** 2) ** 0.5\n", "import math\ndef abstand(x, y, tx, ty):\n    return math.dist((x, y), (tx, ty))\n"],
}
