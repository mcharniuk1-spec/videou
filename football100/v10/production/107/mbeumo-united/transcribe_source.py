"""Read exact French interview wording with local word timings and original upload offset."""
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from faster_whisper import WhisperModel

source, locale, start, duration = sys.argv[1:]
start=float(start)
model=WhisperModel('small', local_files_only=True, device='cpu', compute_type='int8', cpu_threads=4)
result=subprocess.run(['ffmpeg','-v','error','-ss',str(start),'-i',source,'-t',duration,'-f','f32le','-ar','16000','-ac','1','-'],capture_output=True,check=True)
segments,_=model.transcribe(np.frombuffer(result.stdout,dtype=np.float32).copy(),language=locale,word_timestamps=True,beam_size=5)
out=[]
for segment in segments:
    words=[{'s':round(start+w.start,3),'e':round(start+w.end,3),'w':w.word} for w in segment.words or []]
    out.extend(words)
    print(f'{start+segment.start:0.2f}–{start+segment.end:0.2f}: {segment.text}',flush=True)
Path(f'qa/interview-{int(start)}-asr.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
