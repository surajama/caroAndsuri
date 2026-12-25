"""Kulfi the cat, to sit in the venue drawings. His pen strokes are made by trace_kulfi.py from Caroline's photographs."""
import json
from pathlib import Path

KULFI = json.loads(Path(__file__).with_name('kulfi.json').read_text())


def kulfi(art, left, ledge, size):
    """Sitting on a ledge with his tail hanging over it. left: his nose side; size: units per photograph pixel."""
    for shape in KULFI['hides']:
        art.solid(None, [(left + x * size / 10, ledge + y * size / 10) for x, y in shape])
    art.ink(KULFI['strokes'], left, ledge, size / 10, 'ink')
    art.ink(KULFI['coat'], left, ledge, size / 10, 'coat')          # left out on phones, where it would blur
