"""Expected wrong programs and other right ways for the coding exercises of ML, LLMs and AI (tests/regress/wrong_answers.py).

WRONG  task -> [(program, a piece of the English sentence it has to get)]
RIGHT  task -> [program, …]   every one has to be accepted
"""
N = "import numpy as np\n"
M = N + "def my_mse(y_true, y_pred):\n    e = np.asarray(y_true) - np.asarray(y_pred)\n"
G = "def gd_step(p, g, lr):\n"
S = N + "def my_sigmoid(z):\n    z = np.asarray(z, dtype=float)\n"
C = N + "def cosine(a, b):\n    a = np.asarray(a, dtype=float); b = np.asarray(b, dtype=float)\n    n = np.linalg.norm\n"
X = N + "def my_softmax(z):\n    z = np.asarray(z, dtype=float)\n    e = np.exp(z)\n"
T = N + "def softmax(z):\n    e = np.exp(z - np.max(z))\n    return e / e.sum()\ndef apply_temperature(logits, T):\n    z = np.asarray(logits, dtype=float)\n"

WRONG = {
    "t1": [
        (M + "    return np.sum(e ** 2)\n", "didn't average"),
        (M + "    return np.mean(np.abs(e))\n", "sizes of the errors"),
        (M + "    return np.mean(e)\n", "up and down cancel"),
        (M + "    return np.mean(e) ** 2\n", "up and down cancel"),
        (M + "    return np.sqrt(np.mean(e ** 2))\n", "took a square root"),
        (M + "    return e ** 2\n", "not a whole list"),
        (M + "    return 0.0\n", "returning the placeholder"),
        (M + "    np.mean(e ** 2)\n", "Is a return missing?"),
    ],
    "t2": [
        (G + "    return p + lr * g\n", "Wrong direction"),
        (G + "    return p - g\n", "forgot the step size"),
        (G + "    return lr * g\n", "step alone"),
        (G + "    return p - lr\n", "gradient is missing"),
        (G + "    return p - lr * abs(g)\n", "Keep the sign"),
        (G + "    return p\n", "p unchanged"),
    ],
    "t3": [
        (S + "    return 1 / (1 + np.exp(z))\n", "It's flipped"),
        (S + "    return 1 / 1 + np.exp(-z)\n", "denominator in brackets"),
        (S + "    return 1 / np.exp(-z)\n", "forget the +1"),
        (S + "    return np.tanh(z)\n", "That is tanh"),
        (S + "    return z\n", "z unchanged"),
        (S + "    1 / (1 + np.exp(-z))\n", "Is a return missing?"),
    ],
    "t4": [
        (C + "    return a @ b\n", "not the normalisation"),
        (C + "    return a @ b / n(a)\n", "one length only"),
        (C + "    return a @ b / (n(a) + n(b))\n", "add the two lengths"),
        (C + "    return a @ b / (n(a) ** 2 * n(b) ** 2)\n", "squared lengths"),
        (C + "    return np.arccos(a @ b / (n(a) * n(b)))\n", "the angle itself"),
        (C + "    return a * b / (n(a) * n(b))\n", "not a whole list"),
        (C + "    return 0.0\n", "returning the placeholder"),
    ],
    "t5": [
        (X + "    return z\n", "scores unchanged"),
        (X + "    return z / z.sum()\n", "np.exp is missing"),
        (X + "    return e\n", "must also sum to 1"),
        (X + "    return e / len(z)\n", "number of scores"),
        (X + "    return e / e.max()\n", "must also sum to 1"),
        (X + "    e = np.exp(-z)\n    return e / e.sum()\n", "upside down"),
        (X + "    return (e / e.sum()).max()\n", "one probability per score"),
    ],
    "t6": [
        (T + "    return softmax(z)\n", "ignoring it"),
        (T + "    return softmax(z * T)\n", "wrong way round"),
        (T + "    return z / T\n", "the softmax is missing"),
        (T + "    return softmax(z) / T\n", "after the softmax"),
        (T + "    return softmax(z - T)\n", "ignoring it"),
        (T + "    softmax(z / T)\n", "Is a return missing?"),
    ],
}

RIGHT = {
    "t1": ["def my_mse(y_true, y_pred):\n    return sum((b - a) ** 2 for a, b in zip(y_true, y_pred)) / len(y_true)\n", M + "    return (e @ e) / e.size\n"],
    "t2": [G + "    p -= g * lr\n    return p\n", "gd_step = lambda p, g, lr: p + -lr * g\n"],
    "t3": ["import math\ndef my_sigmoid(z):\n    return math.exp(z) / (1 + math.exp(z))\n", S + "    return 0.5 * (1 + np.tanh(z / 2))\n"],
    "t4": ["def cosine(a, b):\n    d = sum(x * y for x, y in zip(a, b))\n    return d / (sum(x * x for x in a) ** 0.5 * sum(y * y for y in b) ** 0.5)\n",
           C + "    return np.dot(a / n(a), b / n(b))\n"],
    "t5": ["import math\ndef my_softmax(z):\n    s = sum(math.exp(x) for x in z)\n    return [math.exp(x) / s for x in z]\n", X + "    z = z - z.max()\n    return np.exp(z) / np.exp(z).sum()\n"],
    "t6": [T + "    return softmax(z / T)\n", T + "    e = np.exp(z / T)\n    return e / np.sum(e)\n"],
}
