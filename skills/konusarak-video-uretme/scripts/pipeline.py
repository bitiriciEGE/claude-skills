"""Offline contract gates for voice-first production. Python 3.10+ and Pydantic 2."""
import argparse, hashlib, json
from pathlib import Path
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, create_model

Text = Annotated[str, Field(min_length=1, pattern=r"\S")]
Nat = Annotated[int, Field(ge=0)]
Pos = Annotated[int, Field(gt=0)]
Hash = Annotated[str, Field(pattern="^[a-f0-9]{64}$")]
class Base(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)
def record(name, **fields):
    return create_model(name, __base__=Base, **{k:(t if isinstance(t,tuple) else (t,...)) for k,t in fields.items()})
def many(t):
    return Annotated[list[t],Field(min_length=1)]

Span=record("Span",start=Nat,end=Pos)
Cut=record("Cut",start=Nat,end=Pos,zorla=(bool,False))
Word=record("Word",span=Span,text=Text)
Beat=record("Beat",span=Span,cue=Text,tone=Text,wpm=Nat,pause_ms=Nat)
Fix=record("Fix",at=Nat,heard=str,asr=Text)  # heard="" -> added by the ASR, removed from the captions
PATTERNS=Literal["birebir","sayi","karsilastirma","mekanizma","surec","risk","metafor","kapanis"]
Owner=Literal["Claude","DeepSeek","AnaKare"]
Claim=record("Claim",id=Text,scope=Text,source=Text,date=Text,value=Text)
Lock=record("Lock",first=Nat,count=Pos,sha256=Hash)
Scene=record("Scene",id=Text,source=many(Span),edit=Span,voice=Text,goal=Text,action=Text,
             camera=Text,sound=Text,focus=Text,transition=Text,claims=list[Text],lock=Lock|None,
             cue_word=Text,pattern=PATTERNS,prop=Text,
             tasinan=(str,""),ekran_yazisi=(str,""))  # tasinan: object carried over from the previous scene; ekran_yazisi: large on-screen text (no caption)
Board=record("Board",mode=Literal["review","auto"],format=Literal["dikey","yatay"],source=Text,fps=Pos,thesis=Text,
             claims=list[Claim],scenes=many(Scene))
Spec=record("Spec",id=Text,owner=Owner,frames=Pos,
            xy_in=tuple[int,int],xy_out=tuple[int,int],component=Text)
Unit=record("Unit",id=Text,attempts=Literal[0,1],owner=Owner,artifact=Text)
Issue=record("Issue",id=Text,scene_id=Text,at=Nat,problem=Text,level=Literal["minor","major","blocker"],
             patch=Text,owner=Owner)
Watch=record("Watch",sha256=Hash,model=Text,watched_av=Literal[True],issues=list[Issue])
models=dict(word_timestamps=record("Alignment",engine=Text,words=many(Word)),
 prosody=record("Prosody",model=Text,listened=Literal[True],beats=many(Beat),fixes=(list[Fix],[]),
   cut_candidates=(list[Cut],[]),keep_breaths=(list[Span],[])),
 storyboard_draft=Board,storyboard_final=Board,
 critique=record("Review",round=Literal[1],gemini=Text,claude=Text,decision=Text),
 approval=record("Approval",by=Literal["user","auto"],sha256=Hash,evidence=Text),
 architecture=record("Architecture",theme=Text,safe_area=tuple[Nat,Nat,Nat,Nat],specs=list[Spec]),
 production=record("Production",units=list[Unit],captions=Text,mix=Text),
 render=record("Render",file=Text,sha256=Hash,frames=Pos,decoded=Literal[True],locks_checked=Literal[True],lufs=float),
 qa=record("QA",rounds=Annotated[list[Watch],Field(min_length=1,max_length=2)]))
def require(ok,why):
    if not ok: raise ValueError(why)
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1048576),b''): h.update(chunk)
    return h.hexdigest()
def check(root,gate):
    def read(key):
        return models[key].model_validate_json((root/(key+'.json')).read_bytes())
    b=read('storyboard_draft')
    if gate!='draft':
        read('critique')
        final=read('storyboard_final')
        require(final.mode==b.mode and final.format==b.format and final.source==b.source and final.fps==b.fps,'scope')
        require([(x.source,x.lock) for x in b.scenes if x.lock]==[(x.source,x.lock) for x in final.scenes if x.lock],'lock change')
        b=final
    ids=set(); claims={c.id for c in b.claims}; last=0; specs={}
    require(len(claims)==len(b.claims),'duplicate claim')
    frame=lambda ms:round(ms*b.fps/1000)
    source_hash=digest(root/b.source) if any(x.lock for x in b.scenes) else None
    for x in b.scenes:
        require(x.id not in ids and set(x.claims)<=claims,x.id)
        ids.add(x.id)
        require(x.edit.start==last and all(y.start<y.end for y in x.source),x.id)
        last=x.edit.end
        length=frame(last)-frame(x.edit.start)
        require(length>0 and sum(y.end-y.start for y in x.source)==last-x.edit.start,x.id)
        if x.lock:
            require(x.lock.sha256==source_hash,'source hash '+x.id)
            require(len(x.source)==1 and frame(x.source[0].start)==x.lock.first and length==x.lock.count,x.id)
            require(frame(x.source[0].end)==x.lock.first+x.lock.count,'lock end '+x.id)
        else: specs[x.id]=length
    for x,y in zip(b.scenes,b.scenes[1:]):
        require(x.pattern!=y.pattern or x.pattern=='birebir','same pattern twice in a row: '+y.id)
    print(len(ids),'scenes',last,'ms',frame(last),'frames',b.format)
    if gate in ('draft','lock'):return
    a=read('approval')
    require(a.sha256==digest(root/'storyboard_final.json') and (a.by=='user' or b.mode=='auto'),'approval')
    for group in (read('word_timestamps').words,read('prosody').beats):
        require(all(x.span.start<x.span.end for x in group) and all(x.span.start<=y.span.start for x,y in zip(group,group[1:])),'timing')
    if gate=='build':return
    arch=read('architecture'); units=read('production').units
    require(len(arch.specs)==len(specs)==len(units) and {x.id:x.frames for x in arch.specs}==specs and {u.id for u in units}==set(specs),'coverage')
    require(all(u.owner!='DeepSeek' or u.attempts==1 for u in units),'worker')
    if gate=='render':return
    r=read('render')
    # the render may be up to 3 s longer because of the held ending (kur.py --son-tutma)
    require(frame(last)<=r.frames<=frame(last)+3*b.fps and digest(root/r.file)==r.sha256,'media')
    if gate=='qa':return
    runs=read('qa').rounds
    for run in runs:
        for i in run.issues:
            require(any(x.id==i.scene_id and x.edit.start<=i.at<x.edit.end for x in b.scenes),'issue '+i.id)
    require(runs[-1].sha256==r.sha256,'the last viewing is not of the last render')
    open_=[i.id for i in runs[-1].issues if i.level in ('blocker','major')]
    require(not open_,'open blocker/major: '+','.join(open_))
GATES=['draft','lock','build','render','qa','finish']
HINT={'storyboard_draft':'3. Plan: storyboard draft','critique':'3. Plan: record of the single critique round',
 'storyboard_final':'3. Plan: final storyboard','approval':'3. Plan: approval receipt (approval by the user in review mode)',
 'word_timestamps':'2. Listen: scripts/hizala.py','prosody':'2. Listen: Gemini listens (listened=true)',
 'architecture':'4. Design: architecture.json','production':'4. Produce: production.json',
 'render':'5. Render: render.json','qa':'6. Watch: qa.json'}
def status(root):
    """Says in plain words which gate has passed and why the next one has not."""
    import contextlib, io
    passed=None
    for g in GATES:
        try:
            with contextlib.redirect_stdout(io.StringIO()): check(root,g)
            passed=g
        except FileNotFoundError as e:
            key=Path(e.filename or '').stem
            print(f'passed gate: {passed or "none"} · next: {g}')
            print(f'missing file: {key}.json -> {HINT.get(key,"?")}'); return 1
        except Exception as e:
            print(f'passed gate: {passed or "none"} · next: {g}')
            msg=str(e).splitlines()[0] if str(e) else type(e).__name__
            print(f'rule violated: {msg}'); return 1
    print('all gates passed: finish'); return 0
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['check','schema','status'])
    p.add_argument('folder',type=Path)
    p.add_argument('--gate',choices=['draft','lock','build','render','qa','finish'],default='draft')
    a=p.parse_args()
    if a.action=='schema':
        a.folder.mkdir(parents=True,exist_ok=True)
        for k,m in models.items():
            with (a.folder/(k+'.schema.json')).open('x',encoding='utf8') as f:
                json.dump(m.model_json_schema(),f,indent=2,ensure_ascii=False)
    elif a.action=='status':
        import sys; sys.stdout.reconfigure(encoding='utf-8'); raise SystemExit(status(a.folder))
    else:check(a.folder,a.gate)
