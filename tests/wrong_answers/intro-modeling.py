"""Expected wrong programs and other right ways for the coding exercises of Introduction to Modeling (tests/regress/wrong_answers.py).

WRONG  task -> [(program, a piece of the English sentence it has to get)]
RIGHT  task -> [program, …]   every one has to be accepted
"""
N = "import numpy as np\n"
O = N + "def orders(t_fast_ms, t_slow_h):\n"
M = N + "def mean_sd(obs):\n    y = np.asarray(obs, float)\n"
P = N + "def predict_both(C0, C2, T):\n    k = np.log(C0 / C2) / 2\n    s = (C2 - C0) / 2\n"
H = N + "def pk_numbers(C0, k, t):\n"
S = N + "def my_sse(y_true, y_pred):\n    d = np.asarray(y_true, float) - np.asarray(y_pred, float)\n"
G = "def gd_step(p, g, lr):\n"
T = N + "def test_mse(y, yhat):\n    e = np.asarray(y, float) - np.asarray(yhat, float)\n"
F = "def sensitivity(F, mu0, delta):\n    up, mid, low = F(mu0 + delta), F(mu0), F(mu0 - delta)\n"
E = N + "def estimate_pi(x, y):\n    x = np.asarray(x, float); y = np.asarray(y, float)\n    inside = x**2 + y**2 <= 1\n"

WRONG = {
    "t1": [
        (O + "    return np.log10(t_slow_h / t_fast_ms)\n", "Convert first"),
        (O + "    return np.log10(t_slow_h * 3600 / t_fast_ms)\n", "to seconds only"),
        (O + "    return np.log(t_slow_h * 3600 * 1000 / t_fast_ms)\n", "In numpy np.log is ln"),
        (O + "    return t_slow_h * 3600 * 1000 / t_fast_ms\n", "the ratio itself"),
        (O + "    return np.log10(t_fast_ms / (t_slow_h * 3.6e6))\n", "slow time on top"),
        (O + "    return 0.0\n", "Convert first"),
        (O + "    return ...\n", "still a …"),
    ],
    "t2": [
        (M + "    return y.mean(), y.std()\n", "unless you say ddof=1"),
        (M + "    return y.mean(), y.var(ddof=1)\n", "take its square root"),
        (M + "    return y.sum(), y.std(ddof=1)\n", "first value is the sum"),
        (M + "    return np.median(y), y.std(ddof=1)\n", "first value is the median"),
        (M + "    return y.std(ddof=1), y.mean()\n", "wrong order"),
        (M + "    return y.mean()\n", "exactly 2 values"),
        (M + "    return 0.0, 0.0\n", "returning the placeholder"),
    ],
    "t3": [
        (P + "    return C0 * np.exp(k * T), C0 + s * T\n", "must decay"),
        (P + "    k = np.log10(C0 / C2) / 2\n    return C0 * np.exp(-k * T), C0 + s * T\n", "You take log10"),
        (P + "    return C0 * np.exp(-2 * k * T), C0 + s * T\n", "covers two hours"),
        (P + "    return C2 * np.exp(-k * T), C0 + s * T\n", "decay starts at C2"),
        (P + "    return C0 * np.exp(-k * T), C0 - s * T\n", "Your line rises"),
        (P + "    return C0 * np.exp(-k * T), C0 + 2 * s * T\n", "drop over two hours"),
        (P + "    return C0 * np.exp(-k * T), C2 + s * T\n", "line starts at C2"),
        (P + "    return C0 + s * T, C0 * np.exp(-k * T)\n", "wrong order"),
        (P + "    return 0.0, 0.0\n", "returning the placeholder"),
    ],
    "t4": [
        (H + "    return np.log10(2) / k, C0 * np.exp(-k * t)\n", "You take log10"),
        (H + "    return k / np.log(2), C0 * np.exp(-k * t)\n", "divided"),
        (H + "    return 1 / k, C0 * np.exp(-k * t)\n", "a good third"),
        (H + "    return np.log(2) / k, C0 * np.exp(k * t)\n", "must fall"),
        (H + "    return np.log(2) / k, C0 * np.exp(-k)\n", "time t is missing"),
        (H + "    return np.log(2) / k, np.exp(-k * t)\n", "fraction that is left"),
        (H + "    return np.log(2) / k, C0 * (1 - k * t)\n", "straight line"),
        (H + "    return C0 * np.exp(-k * t), np.log(2) / k\n", "wrong order"),
        (H + "    return 0.0, 0.0\n", "returning the placeholder"),
    ],
    "t5": [
        (S + "    return np.sum(np.abs(d))\n", "sum of absolute errors"),
        (S + "    return np.mean(d ** 2)\n", "That is the mean"),
        (S + "    return np.sum(d)\n", "up and down cancel"),
        (S + "    return np.sum(d) ** 2\n", "up and down cancel"),
        (S + "    return np.sqrt(np.sum(d ** 2))\n", "No square root"),
        (S + "    return d ** 2\n", "not a whole list"),
        (S + "    return 0.0\n", "returning the placeholder"),
        (S + "    return np.sum(np.asarray(y_true) ** 2)\n", "Identical inputs"),
    ],
    "t6": [
        (G + "    return p + lr * g\n", "Wrong direction"),
        (G + "    return p - g\n", "step size is missing"),
        (G + "    return lr * g\n", "step alone"),
        (G + "    return p - lr\n", "gradient is missing"),
        (G + "    return p - lr * abs(g)\n", "Keep the sign"),
        (G + "    return p\n", "p unchanged"),
        (G + "    p = p - lr * g\n", "Is a return missing?"),
    ],
    "t7": [
        (T + "    return np.sum(e ** 2)\n", "That is the sum"),
        (T + "    return np.sqrt(np.mean(e ** 2))\n", "not RMSE"),
        (T + "    return np.mean(np.abs(e))\n", "average the sizes"),
        (T + "    return np.sum(e ** 2) / (len(e) - 1)\n", "You divide by n − 1"),
        (T + "    return np.mean(e) ** 2\n", "up and down cancel"),
        (T + "    return e ** 2\n", "not a whole list"),
        (T + "    return 0.0\n", "returning the placeholder"),
    ],
    "t8": [
        (F + "    return (up - low) / delta\n", "not by 2·delta"),
        (F + "    return (up - mid) / delta\n", "one-sided difference"),
        (F + "    return (mid - low) / delta\n", "one-sided difference"),
        (F + "    return up - low\n", "difference of the two values"),
        (F + "    return (up - low) / 2 * delta\n", "Put brackets"),
        (F + "    return (low - up) / (2 * delta)\n", "other way round"),
        (F + "    return 0.0\n", "You returned 0"),
    ],
    "t9": [
        (E + "    return np.mean(inside)\n", "That is the fraction itself"),
        (E + "    return np.sum(inside)\n", "number of points"),
        (E + "    return 4 * np.mean(x + y <= 1)\n", "You compare x + y"),
        (E + "    return 4 * np.mean(~inside)\n", "points outside"),
        (E + "    return np.pi\n", "does not depend on the points"),
        (E + "    return 0.0\n", "returning the placeholder"),
        (E + "    return 4 * inside\n", "not a whole list"),
    ],
}

RIGHT = {
    "t1": ["import math\ndef orders(t_fast_ms, t_slow_h):\n    return math.log10(t_slow_h) + math.log10(3600000) - math.log10(t_fast_ms)\n",
           O + "    t = t_slow_h * 60 * 60\n    return np.log(t / (t_fast_ms / 1000)) / np.log(10)\n"],
    "t2": ["import statistics\ndef mean_sd(obs):\n    return statistics.mean(obs), statistics.stdev(obs)\n",
           "def mean_sd(obs):\n    n = len(obs)\n    m = sum(obs) / n\n    return [m, (sum((o - m) ** 2 for o in obs) / (n - 1)) ** 0.5]\n"],
    "t3": ["def predict_both(C0, C2, T):\n    return C0 * (C2 / C0) ** (T / 2), C0 - (C0 - C2) / 2 * T\n",
           N + "def predict_both(C0, C2, T):\n    a, b = np.polyfit([0, 2], [C0, C2], 1)\n    return np.exp(np.interp(0, [0], [np.log(C0)]) + (np.log(C2) - np.log(C0)) / 2 * T), a * T + b\n"],
    "t4": ["import math\ndef pk_numbers(C0, k, t):\n    h = 0.6931471805599453 / k\n    return h, C0 * 0.5 ** (t / h)\n",
           H + "    return -np.log(0.5) / k, C0 / np.exp(k * t)\n"],
    "t5": ["def my_sse(y_true, y_pred):\n    return sum((b - a) ** 2 for a, b in zip(y_true, y_pred))\n", S + "    return d @ d\n",
           S + "    return np.linalg.norm(d) ** 2\n"],
    "t6": [G + "    step = -g * lr\n    p += step\n    return p\n", "gd_step = lambda p, g, lr: p - g * lr\n"],
    "t7": [T + "    return np.average(np.square(e))\n", "def test_mse(y, yhat):\n    s = 0\n    for i in range(len(y)):\n        s += (yhat[i] - y[i]) ** 2\n    return s / len(y)\n"],
    "t8": [F + "    return ((up - mid) / delta + (mid - low) / delta) / 2\n", F + "    return 0.5 * (up - low) / delta\n"],
    "t9": ["def estimate_pi(x, y):\n    n = 0\n    for a, b in zip(x, y):\n        if (a * a + b * b) ** 0.5 <= 1:\n            n += 1\n    return 4 * n / len(x)\n",
           E + "    return 4 * np.count_nonzero(x * x + y * y < 1) / x.size\n"],
}
