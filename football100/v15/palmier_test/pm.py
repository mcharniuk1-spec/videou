# tiny wrapper: logs every Palmier MCP call to mcp_log.jsonl
import json, time, mcp_client as m
_s=None
def call(name, args):
    global _s
    if _s is None: _s=m.session()
    r=m.call(_s,name,args)
    res=r.get('result',r)
    txt=res['content'][0]['text'] if isinstance(res,dict) and 'content' in res else json.dumps(r)
    err=isinstance(res,dict) and res.get('isError')
    with open('mcp_log.jsonl','a') as f: f.write(json.dumps({'t':time.strftime('%H:%M:%S'),'tool':name,'args':args,'isError':bool(err),'result':txt[:4000]})+'\n')
    try: out=json.loads(txt)
    except Exception: out=txt
    if err: print('ERROR',name,txt[:800])
    return out
