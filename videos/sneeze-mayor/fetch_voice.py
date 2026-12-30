# fetch_voice.py: run in the work dir; saves p2/<i>.mp3 + <i>.json (exact word times) from the free Edge voices, resumes finished lines
import certifi,asyncio,sys,json,os,re;certifi.where=lambda:'/root/.ccr/ca-bundle.crt'
import edge_tts
src=open(os.path.dirname(os.path.abspath(__file__))+'/voice.py').read();L=eval(src[src.index('L=[')+2:src.index('def load')])
async def g(i,s,t,sem):
    v,r,p=('en-US-AndrewMultilingualNeural','+8%','-2Hz') if s=='N' else ('en-US-AnaNeural','+6%' if '!' in t else '-12%','+25Hz')
    f=f'p2/{i}'
    if os.path.exists(f+'.json'):return
    for k in range(60):
        try:
            async def run():
                c=edge_tts.Communicate(t,v,rate=r,pitch=p,boundary='WordBoundary');w=[];b=b''
                async for ch in c.stream():
                    if ch['type']=='audio':b+=ch['data']
                    elif ch['type']=='WordBoundary':w.append((ch['text'],ch['offset']/1e7,(ch['offset']+ch['duration'])/1e7))
                return b,w
            async with sem:b,w=await asyncio.wait_for(run(),12)
            open(f+'.mp3','wb').write(b);json.dump(w,open(f+'.json','w'));return
        except Exception:await asyncio.sleep(1)
async def main():
    sem=asyncio.Semaphore(4);await asyncio.gather(*[g(i,s,t,sem) for i,(s,t,_) in enumerate(L)]);print('ALL')
asyncio.run(main())
