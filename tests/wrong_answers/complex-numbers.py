"""Expected wrong programs and other right ways for the coding exercises of Complex Numbers (tests/regress/wrong_answers.py).

WRONG  task -> [(program, a piece of the English sentence it has to get)]
RIGHT  task -> [program, …]   every one has to be accepted
"""
N = "import numpy as np\n"
R = N + "def roots_of(q):\n    r = np.sqrt(q)\n"
Q = "def quadrant(a, b):\n"
S = "def add_sub(a1, b1, a2, b2):\n"
M = "def mul(a1, b1, a2, b2):\n"
D = "def divide(a1, b1, a2, b2):\n    den = a2**2 + b2**2\n    if den == 0:\n        raise ZeroDivisionError('z2 is zero')\n    x, y = complex(a1, b1), complex(a2, b2)\n"
P = N + "def to_polar(a, b):\n    r = np.hypot(a, b)\n"
I = N + "def impedance(f, R, C):\n    w = 2 * np.pi * f\n"
T = N + "def rotate(a, b, phi):\n    z = complex(a, b)\n"

WRONG = {
    "t1": [
        (R + "    return (r, -r)\n", "The i is missing"),
        (R + "    return (1j * q, -1j * q)\n", "You use q itself"),
        (R + "    return (1j * r, 1j * r)\n", "same root twice"),
        (N + "def roots_of(q):\n    r = np.sqrt(-q)\n    return (r, -r)\n", "Your result is nan"),
        (R + "    return 1j * r\n", "exactly 2 values"),
        (R + "    return (1j * r / 2, -1j * r / 2)\n", "Square one of them"),
        (R + "    return (..., ...)\n", "still a …"),
    ],
    "t2": [
        (Q + "    if a > 0:\n        return 1 if b > 0 else 4\n    return 2 if b > 0 else 3\n", "the axes are not"),
        (Q + "    if a == 0 or b == 0:\n        return 0\n    if a > 0:\n        return 1 if b > 0 else 2\n    return 4 if b > 0 else 3\n", "You count clockwise"),
        (Q + "    if a > 0 and b > 0:\n        return 1\n    if a < 0 and b > 0:\n        return 2\n    if a < 0 and b < 0:\n        return 3\n    if a > 0 and b < 0:\n        return 4\n",
         "returns nothing"),
        (Q + "    if a == 0 or b == 0:\n        return '0'\n    return '1'\n", "without quotation marks"),
        (Q + "    if a == 0 or b == 0:\n        return 0\n    return 1\n", "Sketch the point"),
        (Q + "    if a == 0 or b == 0:\n        return 0\n    if a > 0:\n        return 0 if b > 0 else 3\n    return 1 if b > 0 else 2\n", "from 1 to 4"),
    ],
    "t3": [
        (S + "    return (complex(a1 - a2, b1 - b2), complex(a1 + a2, b1 + b2))\n", "other way round"),
        (S + "    return (complex(a1 + a2, b1 + b2), complex(a2 - a1, b2 - b1))\n", "Your difference is z₂ − z₁"),
        (S + "    return (complex(a1 + a2, b1 + b2), complex(a1 - a2, b1 + b2))\n", "subtracted too"),
        (S + "    return (complex(a1 + b1, a2 + b2), complex(a1 - a2, b1 - b2))\n", "two parts of one number"),
        (S + "    return (a1 + a2, a1 - a2)\n", "imaginary part of the sum is missing"),
        (S + "    return (a1 + a2, b1 + b2, a1 - a2, b1 - b2)\n", "exactly 2 values"),
        (S + "    s = complex(a1 + a2, b1 + b2)\n    return (s, ...)\n", "still a …"),
    ],
    "t4": [
        (M + "    return complex(a1*a2 + b1*b2, a1*b2 + a2*b1)\n", "Sign error"),
        (M + "    return complex(a1*a2, b1*b2)\n", "part by part"),
        (M + "    return complex(a1*a2 - b1*b2, a1*b2 - a2*b1)\n", "mixed products are added"),
        (M + "    return complex(a1*b2 + a2*b1, a1*a2 - b1*b2)\n", "are swapped"),
        (M + "    return (a1*a2 - b1*b2, a1*b2 + a2*b1)\n", "one complex number"),
        (M + "    return complex(a1*a2 - b1*b2, a1*b2)\n", "imaginary part is not"),
        (M + "    print(complex(a1*a2 - b1*b2, a1*b2 + a2*b1))\n", "Is a return missing?"),
    ],
    "t5": [
        (D + "    return y / x\n", "other way round"),
        (D + "    return x * y.conjugate()\n", "only the numerator"),
        (D + "    return x * y / den\n", "by z₂ itself"),
        (D + "    return (x / y).conjugate()\n", "That is the conjugate"),
        (D + "    return x * y.conjugate() / den ** 0.5\n", "You divide by |z₂|"),
        (D + "    return complex(a1 + a2, b1 + b2)\n", "times z₂ has to give z₁"),
        ("def divide(a1, b1, a2, b2):\n    den = a2**2 + b2**2\n    if den == 0:\n        return 0\n    return complex((a1*a2 + b1*b2)/den, (a2*b1 - a1*b2)/den)\n", "should raise ZeroDivisionError"),
    ],
    "t6": [
        (P + "    return (r, np.arctan(b / a) % (2*np.pi) if a else np.pi / 2 * np.sign(b) % (2*np.pi))\n", "Off by exactly π"),
        (P + "    return (r, np.degrees(np.arctan2(b, a)) % 360)\n", "in degrees"),
        (P + "    return (r, np.arctan2(b, a))\n", "outside [0, 2π)"),
        (P + "    return (r, np.arctan2(a, b) % (2*np.pi))\n", "takes the imaginary part first"),
        (P + "    return (a**2 + b**2, np.arctan2(b, a) % (2*np.pi))\n", "square root is missing"),
        (P + "    return (abs(a) + abs(b), np.arctan2(b, a) % (2*np.pi))\n", "the hypotenuse"),
        (P + "    return (np.arctan2(b, a) % (2*np.pi), r)\n", "wrong order"),
        (P + "    import math\n    phi = math.atan(b / a)\n    return (r, phi + math.pi if a < 0 else phi % (2*math.pi))\n", "you divide by zero"),
    ],
    "t7": [
        (T + "    return z * np.exp(-1j * phi)\n", "rotating clockwise"),
        (T + "    return z\n", "does not move"),
        (T + "    return np.exp(1j * phi)\n", "only the turning factor"),
        (T + "    return z * np.exp(1j * np.radians(phi))\n", "from degrees"),
        (T + "    return z + np.exp(1j * phi)\n", "To turn a number, multiply"),
        (T + "    return z * np.exp(phi)\n", "must not change the length"),
        (T + "    w = z * np.exp(1j * phi)\n    return w.real, w.imag\n", "one complex number"),
    ],
    "t8": [
        (I + "    return R / (1 + 1j * f * R * C)\n", "as the angular frequency"),
        (I + "    return R / (1 - 1j * w * R * C)\n", "sign of the imaginary part"),
        (I + "    return abs(R / (1 + 1j * w * R * C))\n", "only the modulus"),
        (I + "    return 1 / R + 1j * w * C\n", "That is 1/Z"),
        (I + "    return R + 1 / (1j * w * C)\n", "in series"),
        (I + "    return R / (1 + w * R * C)\n", "The i is missing"),
        (I + "    return 1 / (1 / R + 1 / (1 / (1j * w * C)))\n", "divide by zero"),
    ],
}

RIGHT = {
    "t1": ["import cmath\ndef roots_of(q):\n    w = cmath.sqrt(-q)\n    return -w, w\n", "def roots_of(q):\n    return [complex(0, q ** 0.5), complex(0, -q ** 0.5)]\n"],
    "t2": [Q + "    if a * b == 0:\n        return 0\n    if a * b > 0:\n        return 1 if a > 0 else 3\n    return 2 if a < 0 else 4\n",
           N + Q + "    return 0 if a == 0 or b == 0 else int(np.arctan2(b, a) % (2*np.pi) // (np.pi/2)) + 1\n"],
    "t3": [S + "    x, y = a1 + 1j*b1, a2 + 1j*b2\n    return x + y, x - y\n", S + "    return [complex(a1, b1) + complex(a2, b2), complex(a1, b1) - complex(a2, b2)]\n"],
    "t4": [M + "    return (a1 + b1*1j) * (a2 + b2*1j)\n", N + M + "    return np.complex128(complex(a1, b1)) * complex(a2, b2)\n"],
    "t5": ["def divide(a1, b1, a2, b2):\n    return complex(a1, b1) / complex(a2, b2)\n", D + "    return x * y.conjugate() / den\n"],
    "t6": ["import cmath, math\ndef to_polar(a, b):\n    r, phi = cmath.polar(complex(a, b))\n    return r, phi if phi >= 0 else phi + 2 * math.pi\n",
           P + "    phi = np.arccos(a / r)\n    return [r, phi if b >= 0 else 2*np.pi - phi]\n"],
    "t7": [T + "    return z * np.exp(1j * phi)\n", "import cmath\ndef rotate(a, b, phi):\n    r, p = cmath.polar(complex(a, b))\n    return cmath.rect(r, p + phi)\n"],
    "t8": [I + "    return 1 / (1 / R + 1j * w * C)\n", I + "    d = 1 + (w * R * C) ** 2\n    return complex(R / d, -w * R**2 * C / d)\n"],
}
