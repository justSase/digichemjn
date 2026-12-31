"""Expected wrong programs and other right ways for the coding exercises of Sets (used by tests/regress/wrong_answers.py).

WRONG  task -> [(program, a piece of the English sentence it has to get)]
RIGHT  task -> [program, …]   every one has to be accepted
"""
A = "def about(A):\n"
C = "def counts(A, B):\n    A, B = set(A), set(B)\n"
P = "def product_size(m1, m2):\n"
D = "def de_morgan(M, A, B):\n    M, A, B = set(M), set(A), set(B)\n"
H = "from fractions import Fraction\ndef smallest_home(x):\n"
S = "import math\ndef sigma_pi(m, n, k):\n"
K = "import math\ndef choose(n, k):\n"

WRONG = {
    "t1": [
        (A + "    n = len(A)\n    return (n, 2 ** n)\n", "the 5 stands twice, but a set"),
        (A + "    return (len(set(A)), 2 ** len(A))\n", "still use the length of the list"),
        (A + "    n = len(set(A))\n    return (n, 2 ** n - 1)\n", "One subset is missing"),
        (A + "    n = len(set(A))\n    return (n, n ** 2)\n", "You square the number"),
        (A + "    n = len(set(A))\n    return (n, 2 * n)\n", "You double the number"),
        (A + "    n = len(set(A))\n    return (2 ** n, n)\n", "wrong order"),
        (A + "    n = sum(set(A))\n    return (n, 2 ** n)\n", "You add the elements up"),
        (A + "    return set(A), 2 ** len(set(A))\n", "not the elements themselves"),
        (A + "    return len(set(A))\n", "exactly 2 values"),
        (A + "    n = ...\n    return (..., ...)\n", "still a …"),
        (A + "    n = len(set(A))\n    print(n, 2 ** n)\n", "Is a return missing?"),
        (A + "    return ('three', 8)\n", "is not a number"),
    ],
    "t2": [
        ("def counts(A, B):\n    return (len(set(A) & set(B)), len(A) + len(B), len(set(A) - set(B)))\n", "counts the shared elements twice"),
        (C + "    return (len(A & B), len(A ^ B), len(A - B))\n", "leaves the shared elements out"),
        (C + "    return (len(A & B), len(A | B), len(B - A))\n", "B \\ A. The order matters"),
        (C + "    return (len(A & B), len(A | B), len(A))\n", "is all of A"),
        (C + "    return (len(A | B), len(A & B), len(A - B))\n", "in the wrong order"),
        (C + "    return (len(A - B), len(A | B), len(A - B))\n", "The first value is not right"),
        (C + "    return (A & B, A | B, A - B)\n", "not the elements themselves"),
        (C + "    return (..., ..., ...)\n", "still a …"),
    ],
    "t3": [
        (P + "    return (m1 + m2, m1 * m1)\n", "You add m1 and m2"),
        (P + "    return (m1 * m2, m1 * m2)\n", "still uses m2"),
        (P + "    return (m1 * m2, m1 * (m1 - 1))\n", "pairs of equal elements are missing"),
        (P + "    return (m1 * m2, m1 * (m1 + 1) // 2)\n", "You ignore the order"),
        (P + "    return (m1 * m2, 2 * m1)\n", "You double m1"),
        (P + "    return (m1 * m1, m1 * m2)\n", "wrong order"),
        (P + "    import itertools\n    return (list(itertools.product(range(m1), range(m2))), m1 * m1)\n", "not the elements themselves"),
        (P + "    return (..., ...)\n", "still a …"),
    ],
    "t4": [
        (D + "    return (len(M - (A & B)), False)\n", "An element of (A ∪ B)ᶜ is outside"),
        (D + "    return (len(A | B), (A | B) == (A & B))\n", "The complement is still missing"),
        (D + "    return (len(M) - len(A) - len(B), False)\n", "taken off twice"),
        (D + "    return (len(M - (A | B)), False)\n", "are the same set"),
        (D + "    return (len(M - (A | B)), True)\n", "the two complements differ"),
        (D + "    return (M - (A | B), M - (A | B) == M - (A & B))\n", "not the elements themselves"),
        (D + "    return (len(M - (A | B)), 'no')\n", "yes-or-no question"),
        (D + "    return (..., ...)\n", "still a …"),
    ],
    "t5": [
        (H + "    if isinstance(x, Fraction) and x.denominator == 1:\n        return 'N' if x >= 0 else 'Z'\n    return 'Q' if isinstance(x, Fraction) else 'R'\n",
         "0 is not a counting number"),
        (H + "    if isinstance(x, Fraction) and x.denominator == 1:\n        return 'N'\n    return 'Q' if isinstance(x, Fraction) else 'R'\n", "negative number into ℕ"),
        (H + "    if isinstance(x, Fraction):\n        return 'N' if x >= 1 else 'Z'\n    return 'R'\n", "Look at the denominator"),
        (H + "    if x == int(x):\n        return 'N' if x >= 1 else 'Z'\n    return 'R'\n", "3/4 is a fraction"),
        (H + "    if x == int(x):\n        return 'N' if x >= 1 else 'Z'\n    return 'Q'\n", "irrational number for a rational one"),
        (H + "    return 'R'\n", "too large a set"),
        (H + "    if x == int(x):\n        return 'N' if x >= 1 else 'Z'\n", "Every branch needs a return"),
        (H + "    return 'natural'\n", "one of the four letters"),
        (H + "    return ...\n", "still a …"),
    ],
    "t6": [
        (S + "    return (sum(j * j for j in range(m, n)), math.factorial(k))\n", "stops one term early"),
        (S + "    return (sum(range(m, n + 1)), math.factorial(k))\n", "Each term is j * j"),
        (S + "    return (sum(range(m, n + 1)) ** 2, math.factorial(k))\n", "square afterwards"),
        (S + "    return (sum(j * j for j in range(m + 1, n + 1)), math.factorial(k))\n", "The first term is missing"),
        (S + "    return (sum(j * j for j in range(m, n + 1)), sum(range(1, k + 1)))\n", "A factorial multiplies them"),
        (S + "    f = 1\n    for j in range(1, k):\n        f *= j\n    return (sum(j * j for j in range(m, n + 1)), f)\n", "range(1, k) leaves k out"),
        (S + "    f = 1\n    for j in range(k + 1):\n        f *= j\n    return (sum(j * j for j in range(m, n + 1)), f)\n", "Your product is 0"),
        (S + "    f = k\n    for j in range(1, k):\n        f *= j\n    return (sum(j * j for j in range(m, n + 1)), f)\n", "does not work for k = 0"),
        (S + "    return (math.factorial(k), sum(j * j for j in range(m, n + 1)))\n", "wrong order"),
        (S + "    return (..., ...)\n", "still a …"),
    ],
    "t7": [
        (K + "    return (n ** k, math.comb(n, k))\n", "You multiply by n every time"),
        (K + "    return (math.perm(n, k), math.perm(n, k))\n", "still the ordered count"),
        (K + "    return (math.perm(n, k), math.perm(n, k) // max(k, 1))\n", "You divide by k"),
        (K + "    return (math.comb(n, k), math.perm(n, k))\n", "wrong order"),
        (K + "    return (math.comb(n, k), math.comb(n, k))\n", "already the count without order"),
        (K + "    return (math.factorial(n), math.comb(n, k))\n", "all the way down to 1"),
        (K + "    return (math.perm(n, k + 1), math.comb(n, k))\n", "off by one"),
        (K + "    if k == 0:\n        return (0, 0)\n    return (math.perm(n, k), math.comb(n, k))\n", "does not work for k = 0"),
        (K + "    return (..., ...)\n", "still a …"),
    ],
}

RIGHT = {
    "t1": [A + "    s = []\n    for x in A:\n        if x not in s:\n            s.append(x)\n    return [len(s), 2.0 ** len(s)]\n",
           "import numpy as np\n" + A + "    n = len(np.unique(A))\n    return np.int64(n), np.power(2, n)\n",
           "from itertools import combinations\n" + A + "    A = set(A)\n    return len(A), sum(1 for r in range(len(A) + 1) for _ in combinations(A, r))\n",
           "about = lambda A: (len(set(A)), 1 << len(set(A)))\n"],
    "t2": ["def counts(A, B):\n    both = [x for x in A if x in B]\n    return len(both), len(A) + len(B) - len(both), len(A) - len(both)\n",
           C + "    return [len(A.intersection(B)), len(A.union(B)), len(A.difference(B))]\n"],
    "t3": [P + "    return m1 * m2, m1 ** 2\n", P + "    n = 0\n    for i in range(m1):\n        for j in range(m2):\n            n += 1\n    return n, float(m1 * m1)\n"],
    "t4": [D + "    return len((M - A) & (M - B)), (M - A) & (M - B) == (M - A) | (M - B)\n",
           "def de_morgan(M, A, B):\n    left = [x for x in M if x not in A and x not in B]\n    other = [x for x in M if not (x in A and x in B)]\n    return len(left), left == other\n"],
    "t5": [H + "    if not isinstance(x, Fraction):\n        return 'r'\n    if x.denominator > 1:\n        return 'q'\n    return 'n' if x > 0 else 'z'\n",
           H + "    if type(x) is float:\n        return 'R'\n    return 'Q' if x % 1 else ('Z' if x <= 0 else 'N')\n"],
    "t6": [S + "    s = 0\n    while m <= n:\n        s += m ** 2\n        m += 1\n    return s, math.gamma(k + 1)\n",
           "import numpy as np\ndef sigma_pi(m, n, k):\n    j = np.arange(m, n + 1)\n    return (j ** 2).sum(), np.prod(np.arange(1, k + 1), dtype=float)\n",
           "def sigma_pi(m, n, k):\n    def f(x):\n        return 1 if x == 0 else x * f(x - 1)\n    return n * (n + 1) * (2 * n + 1) / 6 - (m - 1) * m * (2 * m - 1) / 6, f(k)\n"],
    "t7": [K + "    return math.perm(n, k), math.comb(n, k)\n",
           K + "    o = math.factorial(n) / math.factorial(n - k)\n    return o, o / math.factorial(k)\n",
           K + "    L = math.lgamma\n    o = math.exp(L(n + 1) - L(n - k + 1))\n    return o, o / math.exp(L(k + 1))\n",      # rounding noise
           K + "    c = 1.0\n    for j in range(k):\n        c = c * (n - j) / (j + 1)\n    return c * math.factorial(k), c\n"],
}
