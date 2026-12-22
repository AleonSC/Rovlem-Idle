"""Draws side by side on the machine's cores. Every job must draw the same picture whatever ran before it (seed its own
random.Random, put back any global it sets), so the art doesn't depend on how the jobs are shared out."""

import multiprocessing
import os

_calls = []  # what the forked workers run: they get it by fork, so jobs can be any function (closures too)


def _run(i):
    fn, args = _calls[i]
    return fn(*args)


def run(calls):
    """[(fn, arg, ...)] -> their results, in order. Where there is no fork (Windows) they run one by one."""
    global _calls
    calls = [(c[0], c[1:]) for c in calls]
    cores = min(os.cpu_count() or 1, len(calls), 8)
    if cores < 2 or "fork" not in multiprocessing.get_all_start_methods():
        return [fn(*args) for fn, args in calls]
    _calls = calls
    try:
        with multiprocessing.get_context("fork").Pool(cores) as pool:
            return pool.map(_run, range(len(calls)), 1)
    finally:
        _calls = []


def ahead(calls):
    """Runs the calls now and returns draw(fn, arg, ...), which hands back a call's result (or runs one not listed)."""
    calls = list(dict.fromkeys(calls))
    made = dict(zip(calls, run(calls)))
    return lambda *call: made[call] if call in made else call[0](*call[1:])
