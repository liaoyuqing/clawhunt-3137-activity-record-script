import sys
t=open(sys.argv[1],encoding='utf-8').read().splitlines()
S={};e=[];n=0
for l in t:
 if not l.startswith('|'):continue
 c=[x.strip() for x in l.split('|')[1:-1]]
 if len(c)!=6 or '-' not in c[0]:continue
 a,b=c[0].split('-',1)
 if len(a)!=1 or a not in '1234567' or not b.isdigit():continue
 n+=1;S.setdefault(a,[]).append(c)
if n!=49:e.append('shots %d!=49'%n)
for k in sorted(S):
 s=sum(int(c[5]) for c in S[k])
 if not 120<=s<=240:e.append('AC1 seg%s %ds out of range'%(k,s))
 for c in S[k]:
  if any(x=='' for x in c[1:5]):e.append('AC2 seg%s shot%s empty'%(k,c[0]))
s7='\n'.join(l for l in t if l.startswith('| 7-'))
for w in ['逐条复核','提交','不得直接对外发送','不计算金额']:
 if w not in s7:e.append('AC3 seg7 missing '+w)
G=[l for l in t if l.startswith('- P-')];x={}
for l in G:
 c=[y.strip() for y in l[2:].split('｜')]
 x[c[1]]=x.get(c[1],0)+1
if len([l for l in t if l.startswith('- ACT-')])!=2:e.append('AC4 acts!=2')
if len(G)!=12:e.append('AC4 regs %d!=12'%len(G))
if sorted(x.values())!=[4,8]:e.append('AC4 dist %s!=8+4'%sorted(x.values()))
print('\n'.join(e) if e else 'SCRIPT_CHECK_OK');sys.exit(1 if e else 0)
