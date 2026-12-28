#!/usr/bin/env python3
"""Deterministic synthetic fixtures + actual local unit-test output. Not an LLM trial."""
import json,subprocess,sys,time
from pathlib import Path
from economy import pack,unpack,token_counter,dump
root=Path(__file__).resolve().parent
c=token_counter('o200k_base')
tests=subprocess.run([sys.executable,'-m','unittest','discover','-v'],cwd=root,capture_output=True,text=True,check=True)
actual=tests.stdout+tests.stderr
cases={
 'repeated_progress':('Build phase: checking project dependency graph\n'*400)+'ERROR: incompatible dependency; abort\n',
 'interleaved_tool_trace':('Tool completed successfully; result unchanged\nNext source read: unchanged version\n'*250)+'A new finding: mismatched SKU detected\n',
 'chinese_ui_checks':('页面状态：没有变化，按钮仍然可用。\n'*180)+'警告：登录态已失效，不得重复提交。\n',
 'many_unique_lines':''.join(f'File module_{n:04d}.py, line {n+10}: unique result {n*n}\n' for n in range(200)),
 'short_result':'All 15 tests passed.\n',
 'mixed_warning':('ok: repeated status\n'*150)+'FAIL: unexpected timeout\n'+('ok: repeated status\n'*150)+'FAIL: unresolved exception\n',
 'json_lines':('{"type":"progress","status":"running","detail":"extracting"}\n'*180)+'{"type":"error","detail":"invalid source document"}\n',
 'actual_unit_test_output':actual
}
rows=[]
for name,s in cases.items():
 p=pack(s,c,'tokens:o200k_base')
 assert unpack(p['payload'],p['format'],p['sha256'])==s
 receipt={k:v for k,v in p.items() if k!='payload'}
 rows.append({'case':name,'kind':'actual local unittest output' if name.startswith('actual') else 'synthetic','format':p['format'],'raw':p['before'],'packed':p['after'],'receipt_tokens':c(dump(receipt)) if p['format']!='raw' else 0,'exact_roundtrip':True})
raw=sum(r['raw'] for r in rows);packed=sum(r['packed'] for r in rows);receipt=sum(r['receipt_tokens'] for r in rows);skill=c((root/'SKILL.md').read_text())
report={'tokenizer':'tiktoken 0.14.0 / o200k_base','cases':rows,'total_payload_before':raw,'total_payload_after':packed,'capsule_receipts':receipt,'skill_activation_once_tokens':skill,'payload_reduction_percent':round(100*(1-packed/raw),2),'illustrative_net_after_one_skill_and_receipts':packed+receipt+skill,'illustrative_net_reduction_percent':round(100*(1-(packed+receipt+skill)/raw),2),'scope':'8 local fixtures (7 synthetic, 1 actual test output), exact UTF-8 reconstruction, no model calls. Not billing, actual task performance or quality benchmark; no conversation headers, tool schema or command overhead.'}
(root/'benchmark-results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(report,indent=2))
