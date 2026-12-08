import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from faster_whisper import WhisperModel

name, source_in, duration = sys.argv[1:]
source_in = float(source_in)
model = WhisperModel('small', local_files_only=True, device='cpu', compute_type='int8', cpu_threads=4)
result = subprocess.run(['ffmpeg','-v','error','-ss',str(source_in),'-i',f'media/whitehouse-2021-03-24-{name}.webm','-t',duration,'-f','f32le','-ar','16000','-ac','1','-'],capture_output=True,check=True)
segments, _ = model.transcribe(np.frombuffer(result.stdout,dtype=np.float32).copy(),language='en',word_timestamps=True,beam_size=5)
out=[]
for segment in segments:
    words=[{'s':round(source_in+w.start,3),'e':round(source_in+w.end,3),'w':w.word} for w in segment.words or []]
    out.extend(words)
    print(f'{source_in+segment.start:0.2f}–{source_in+segment.end:0.2f}: {segment.text}',flush=True)
Path(f'qa/{name}-{int(source_in)}-asr.json').write_text(json.dumps(out,indent=2)+'\n')
