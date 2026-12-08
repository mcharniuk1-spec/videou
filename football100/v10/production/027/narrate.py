#!/usr/bin/env python3
"""Run the existing local narration and alignment steps for 027."""

import importlib.util
from pathlib import Path

from assemble_plan import PRONUNCIATIONS


HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / '040'


def bind(filename):
    spec = importlib.util.spec_from_file_location(Path(filename).stem, SHARED / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.HERE = HERE
    return module


def main():
    voice = bind('record_voice.py')
    voice.PRONUNCIATION = PRONUNCIATIONS
    voice.main()
    alignment = bind('align_voice.py')
    alignment.MAP = {'11': 'eleven', '10': 'ten', '7': 'seven', '0': 'zero', '1': 'one', '2': 'two', '35': 'thirtyfive', '20': 'twenty'}
    alignment.main()
    (HERE / '040.srt').replace(HERE / '027.srt')


if __name__ == '__main__':
    main()
