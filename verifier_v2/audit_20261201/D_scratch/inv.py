import json,os,sys
R='/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs'
for run in sorted(os.listdir(R)):
    sh=os.path.join(R,run,'shadow')
    for ep in sorted(os.listdir(sh)):
        p=os.path.join(sh,ep)
        if not os.path.isdir(p) or '.partial' in ep: continue
        done=os.path.exists(os.path.join(p,'DONE'))
        js=os.path.join(R,run,'json',ep+'.json')
        succ=q=None
        if os.path.exists(js):
            d=json.load(open(js)); succ=d.get('success'); q=d['q_score']['final']; er=d.get('shadow',{}).get('end_reason')
        else: er='nojson'
        possteps=0; posframes=0; n=0; nfr=0; atompos={}
        sj=os.path.join(p,'steps.jsonl')
        if os.path.exists(sj):
            for line in open(sj):
                try: s=json.loads(line)
                except Exception: continue
                n+=1
                pr=s.get('pred') or {}
                fr=bool(s.get('frames'))
                nfr+=fr
                anyp=any(v==1 for v in pr.values())
                possteps+=anyp
                if fr:
                    for k,v in pr.items():
                        if v==1: atompos[k]=atompos.get(k,0)+1
                    posframes+=anyp
        print(run,ep,'DONE' if done else 'noDONE',succ,q,er,'steps',n,'frames',nfr,'possteps',possteps,'posframes_any',posframes,atompos,sep='\t')
