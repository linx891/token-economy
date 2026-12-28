#!/usr/bin/env python3
"""Local, reversible text capsules and explicit usage receipts; no model calls."""
import argparse,hashlib,json,math,sys
from pathlib import Path
MAX=8_000_000
def digest(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def token_counter(encoding):
 import tiktoken
 enc=tiktoken.get_encoding(encoding)
 return lambda s:len(enc.encode_ordinary(s))
def runs(seq):
 out=[]
 for item in seq:
  if out and out[-1][1]==item:out[-1][0]+=1
  else:out.append([1,item])
 return out
def pack(text,count,metric):
 if len(text.encode('utf-8'))>MAX:raise ValueError('input exceeds local limit')
 ls=text.splitlines(keepends=True)
 unique=list(dict.fromkeys(ls)); ids={line:i for i,line in enumerate(unique)}
 candidates=[('raw',text),('rle',dump({'r':runs(ls)})),('dict',dump({'d':unique,'r':runs(ids[line] for line in ls)}))]
 before=count(text)
 # Include format label and receipt overhead conservatively when deciding whether to use compression.
 fmt,payload=min(candidates,key=lambda v:count(v[1]))
 sha=digest(text)
 if fmt!='raw':
  overhead=count(dump({'format':fmt,'sha256':sha,'metric':metric,'before':before,'after':count(payload)}))
  if count(payload)+overhead>=before:fmt,payload='raw',text
 return {'format':fmt,'payload':payload,'sha256':sha,'metric':metric,'before':before,'after':count(payload)}
def unpack(payload,fmt,expected):
 if fmt=='raw':result=payload
 elif fmt in ('rle','dict'):
  try:
   p=json.loads(payload); d=p.get('d'); entries=p['r']
   if not isinstance(entries,list):raise ValueError()
   if fmt=='dict' and (not isinstance(d,list) or not all(isinstance(x,str) for x in d)):raise ValueError()
   pieces=[];total=0
   for r in entries:
    if not isinstance(r,list) or len(r)!=2 or type(r[0]) is not int or r[0]<1:raise ValueError()
    n,v=r
    if fmt=='dict':
     if type(v) is not int or not 0<=v<len(d):raise ValueError()
     v=d[v]
    if not isinstance(v,str):raise ValueError()
    total+=n*len(v.encode('utf-8'))
    if total>MAX or n>MAX:raise ValueError()
    pieces.append(v*n)
   result=''.join(pieces)
  except (TypeError,ValueError,KeyError,IndexError,AttributeError):raise ValueError('invalid or oversized capsule') from None
 else:raise ValueError('unknown format')
 if digest(result)!=expected:raise ValueError('source hash mismatch')
 return result
def usage_receipt(input_tokens,cached,output,rates):
 for v in (input_tokens,cached,output):
  if v is not None and (type(v) is not int or v<0):raise ValueError('invalid usage count')
 if input_tokens is not None and cached is not None and cached>input_tokens:raise ValueError('cache exceeds input')
 uncached=None if input_tokens is None or cached is None else input_tokens-cached
 if rates is not None and (len(rates)!=3 or any(not isinstance(x,(int,float)) or not math.isfinite(x) or x<0 for x in rates)):raise ValueError('invalid rate')
 usd=None if rates is None or uncached is None or output is None else (uncached*rates[0]+cached*rates[1]+output*rates[2])/1e6
 return {'input':input_tokens,'cached_input':cached,'uncached_input':uncached,'output':output,'usd':usd,'basis':'caller supplied provider counts and rates; excludes separate charges and taxes'}
def main():
 p=argparse.ArgumentParser(description=__doc__);sp=p.add_subparsers(dest='cmd',required=True)
 a=sp.add_parser('pack');a.add_argument('source');a.add_argument('destination');a.add_argument('--encoding',default='o200k_base');a.add_argument('--bytes-only',action='store_true')
 a=sp.add_parser('unpack');a.add_argument('source');a.add_argument('receipt');a.add_argument('destination')
 a=sp.add_parser('usage');a.add_argument('--input',type=int);a.add_argument('--cached',type=int);a.add_argument('--output',type=int);a.add_argument('--rates',nargs=3,type=float)
 args=p.parse_args()
 if args.cmd=='usage':print(dump(usage_receipt(args.input,args.cached,args.output,args.rates)));return
 source=Path(args.source);dst=Path(args.destination)
 if source.stat().st_size>MAX:raise ValueError('input exceeds local limit')
 if dst.exists():raise ValueError('destination exists; choose a new path')
 text=source.read_bytes().decode('utf-8')
 if args.cmd=='pack':
  receipt=Path(str(dst)+'.receipt.json')
  if receipt.exists():raise ValueError('receipt exists; choose a new path')
  metric='bytes' if args.bytes_only else 'tokens:'+args.encoding
  count=(lambda s:len(s.encode('utf-8'))) if args.bytes_only else token_counter(args.encoding)
  result=pack(text,count,metric);data=result.pop('payload')
  assert unpack(data,result['format'],result['sha256'])==text
  dst.write_bytes(data.encode('utf-8'));receipt.write_text(dump(result)+'\n',encoding='utf-8')
  print(dump(result))
 else:
  info=json.loads(Path(args.receipt).read_text(encoding='utf-8'))
  dst.write_bytes(unpack(text,info['format'],info['sha256']).encode('utf-8'))
  print('Verified SHA-256; recovered exact text.')
if __name__=='__main__':
 try:main()
 except (OSError,UnicodeError,ValueError,ImportError) as e:
  print('Error: '+str(e),file=sys.stderr);sys.exit(2)
