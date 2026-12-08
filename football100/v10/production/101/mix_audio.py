"""Generate the original soundtrack, football accents, and speech mix for 101."""

import json
from pathlib import Path
import math
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
SR = 48000
TWO_PI = math.tau
rng = np.random.default_rng(20261201101)

def axis(seconds):
    return np.arange(round(seconds * SR)) / SR

def envelope(t, rise, decay):
    return (1 - np.exp(-t/rise)) * np.exp(-t/decay)

def swing(frequency, t, season=0):
    omega = TWO_PI * frequency
    return (np.sin(omega*t+season) + .28*np.sin(2*omega*t+season) + .11*np.sin(3*omega*t+season)) / 1.39

def noise(t):
    return rng.normal(0, .35, len(t))

def highpassed(x):
    return np.diff(np.pad(x, (1, 0)))

def add(stereo, seconds, signal, gain, pan=0):
    i = round(seconds*SR)
    start, end = max(i, 0), min(i+len(signal), len(stereo))
    if end > start:
        position = (pan + 1) * math.pi/4
        stereo[start:end] += signal[start-i:end-i, None] * gain * np.array([math.cos(position), math.sin(position)])

def opening_cue():
    t = axis(.42)
    chirp = np.sin(TWO_PI*(740*t-235*t*t))
    return chirp * envelope(t, .008, .076) + .08 * highpassed(noise(t)) * np.exp(-t/.06)

def foot_contact():
    t = axis(.48)
    low = np.sin(TWO_PI*(105*t-56*t*t)) * np.exp(-t/.052)
    shape = low * .45 + highpassed(noise(t)) * .45 * np.exp(-t/.027)
    return shape * (1 - np.exp(-t/.004))

def crowd_lift():
    t = axis(.64)
    air = noise(t)
    band = np.convolve(air, np.hanning(181)/np.hanning(181).sum(), mode='same')
    return (band*5 + .09*air)*envelope(t, .12, .23)

def net_cue():
    t = axis(.44)
    mesh = highpassed(noise(t)) * (.66 + .34*np.sin(TWO_PI*25*t)) * envelope(t, .008, .075)
    return mesh + .2*np.sin(TWO_PI*168*t)*np.exp(-t/.074)

def riff(length):
    track = np.zeros((length, 2))
    seq = [0, 0, 3, 5, 0, 0, 7, 3]
    period = 60/128
    for n in range(math.ceil(length / SR / period)):
        stamp = n * period
        root = 55*2**(seq[(n//4) % len(seq)]/12)
        t = axis(.37)
        add(track, stamp, swing(root, t) * envelope(t, .017, .14), .085)
        if n % 4 != 2:
            kick_time = axis(.30)
            kick = np.sin(TWO_PI*(57*kick_time + 2.4*(1-np.exp(-kick_time/.026))))
            add(track, stamp, kick * envelope(kick_time, .004, .048), .135)
        if n % 4 in (1, 3):
            snare_time = axis(.18)
            snare = .78*highpassed(noise(snare_time)) + .22*np.sin(TWO_PI*190*snare_time)
            add(track, stamp, snare * envelope(snare_time, .002, .041), .08, .10)
        h = axis(.075)
        add(track, stamp + period*.52, highpassed(noise(h)) * envelope(h, .002, .017), .055, -.28)
        if n % 8 in (2, 3, 6, 7):
            p = axis(.44)
            tone = root * 4 * (1.5 if n % 2 else 1)
            pluck = (swing(tone,p,.2) + .25*np.sin(TWO_PI*tone*2.002*p)) * envelope(p, .017, .12)
            add(track, stamp + period*.30, pluck, .075, -.28 if n%2 else .30)
    return track

def build():
    timings = json.loads((HERE/'voice-beat-timing.json').read_text())
    beats, seconds = timings['beats'], timings['seconds']
    duration = math.ceil((seconds + .85) * 24) / 24
    length = round(duration*SR)
    music, effects = riff(length), np.zeros((length, 2))
    names = [(5, 'HEAD / DULL BALL IMPACT'), (7, 'RIGHT / HARD BOOT STRIKE'), (9, 'LEFT / BOOT AND NET')]
    cue_manifest = [{'time': 0.10, 'sound':'original turnstile-style opening chime'}]
    add(effects, .10, opening_cue(), .08, -.22)
    for (number, identity), pan in zip(names, [-.32, .21, -.09]):
        interval = beats[number]['start'] - beats[number-1]['start']
        impact = round(beats[number-1]['start']*24)/24 + .42 * min(2.5, interval)
        if number == 5:
            t = axis(.19)
            impact_signal = np.sin(TWO_PI*(117*t-150*t*t))*envelope(t,.006,.034)
        else:
            impact_signal = foot_contact()
        add(effects, impact, impact_signal, .15, pan)
        add(effects, impact + .09, crowd_lift(), .12)
        add(effects, impact + .19, net_cue(), .085, pan*.65)
        cue_manifest.append({'time':round(impact,3),'sound':identity+' / crowd lift'})
        start, end = int((impact-.25)*SR), int((impact+.16)*SR)
        music[start:end] *= (.40 + .60*np.abs(np.linspace(-1, 1, end-start)))[:,None]
    t = axis(.55)
    cadence = swing(660, t) * envelope(t,.011,.078) + .36*swing(880, t)*envelope(t,.10,.15)
    add(effects, seconds-.02, cadence, .10, .22)
    cue_manifest.append({'time':round(seconds-.02,3),'sound':'original two-note brand close'})
    fade_start = round((seconds-.25)*SR)
    music[fade_start:] *= np.linspace(1,0,length-fade_start)[:,None]
    voice_base = subprocess.run(
        ['ffmpeg', '-v', 'error', '-i', str(HERE/'voice-dry.wav'),
         '-af', 'highpass=f=82,acompressor=threshold=0.105:ratio=2.1:attack=6:release=90:makeup=1.6',
         '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'],
        check=True, stdout=subprocess.PIPE)
    speech = np.frombuffer(voice_base.stdout, dtype=np.float32)
    voice = np.zeros(length)
    voice[:len(speech)] = speech
    step = SR//100
    rms = np.sqrt(np.mean(np.pad(voice, (0, (-len(voice))%step)).reshape(-1,step)**2, axis=1))
    activity = np.clip(rms/.09,0,1)
    activity = np.convolve(activity, np.ones(17)/17, mode='same')
    trigger = np.interp(np.arange(length)/step, np.arange(len(activity)), activity)
    music *= (.58 - .41*trigger)[:,None]
    programme = voice[:,None]*.72 + music + effects*(.84-.24*trigger[:,None])
    sf.write(HERE/'audio/music-ducked.wav', music, SR, subtype='PCM_24')
    sf.write(HERE/'audio/sfx.wav', effects, SR, subtype='PCM_24')
    sf.write(HERE/'audio/mix-pre.wav', programme, SR, subtype='PCM_24')
    (HERE/'audio/cues.json').write_text(json.dumps(
        {'provenance':'Original procedural instruments, crowd-like filtered noise, and percussion. No sampled recordings.',
         'bpm':128, 'ducking':'speech-driven envelope with momentary drops at the three contact points',
         'cues':cue_manifest},indent=2)+'\n')

if __name__ == '__main__':
    build()
