"""Words that may be the same in a German and an English figure, with the reason (reader_figure_lang, reader_run_live)."""
SAME = {
    # function names and symbols
    "log", "sin", "cos", "arctan", "min", "relu", "sigmoid", "tanh", "iii", "exp", "max",
    # units
    "mmol",
    # abbreviations
    "mse", "sse", "auc", "dauc",
    # names and terms German uses unchanged ("Rate", "Test" and "Regression" are German words)
    "euler", "quadrant", "white", "black", "box", "rate", "test", "regression", "start", "query", "attention", "token", "tokens", "ids", "dim", "means",
    "morgan", "division", "text", "browser", "code", "name", "form", "band", "ipynb",
    "run", "all", "cells",      # the Jupyter menu "Run ▸ Run All Cells"
    # the toy corpus of the language model is English on purpose ("the cat sat on the mat")
    "the", "cat", "dog", "mat", "sat", "ran",
}
