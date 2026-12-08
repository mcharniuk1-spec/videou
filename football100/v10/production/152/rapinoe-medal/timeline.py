"""Frame boundaries for the 31-second Short and the two synchronous audio cuts."""

from pathlib import Path


FPS, TOTAL = 24, 744
AWARD, PODIUM = 2570, 174
VOW_SHIFT = 3.75
QUOTE_START, QUOTE_END, QUOTE_LOCAL = 384, 468, 17.94
APPLAUSE_START, APPLAUSE_LOCAL = 690, 63.65


def source_path(source_id):
    return Path(__file__).resolve().parent / 'media' / f'official-clip-{source_id}.mp4'
