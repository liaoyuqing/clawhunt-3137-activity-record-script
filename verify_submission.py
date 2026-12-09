import re,sys
t=open(sys.argv[1],encoding='utf-8').read().splitlines();e=[]
R=[l for l in t if re.match(r'^\|\s*[1-7]-\d+\s*\|',l)]
if len(R)!=49:e.append('镜头总数%d != 49'%len(R))
S={}
for r in R:
 c=[x.strip() for x in r.split('|')[1:-1]];S.setdefault(c[0].split('-')[0],[]).append(c)
for k in sorted(S):
 t1=sum(int(c[-1]) for c in S[k])
 if not 120<=t1<=240:e.append('AC1 段%s 时长%d 越界'%(k,t1))
 for c in S[k]:
  if any(not c[i] for i in (1,2,3,4)):e.append('AC2 段%s 镜%s 空列'%(k,c[0]))
s7='\n'.join(l for l in t if re.match(r'^\|\s*7-\d+\s*\|',l))
if not all(w in s7 for w in('逐条复核','提交','不得直接对外发送','不计算金额')):e.append('AC3 段7 缺复核提交或 AI 边界')
G=[l for l in t if re.match(r'^- P-\d{2} ',l)];x={}
for r in G:
 c=[y.strip() for y in r.split('｜')]
 x[c[1]]=x.get(c[1],0)+1
if len([l for l in t if re.match(r'^- ACT-\d{3}',l)])!=2:e.append('AC4 活动数 != 2')
if len(G)!=12:e.append('AC4 报名者%d != 12'%len(G))
if sorted(x.values())!=[4,8]:e.append('AC4 分布%s 期望 8+4'%sorted(x.values()))
print('\n'.join(e) if e else 'SCRIPT_CHECK_OK');sys.exit(1 if e else 0)
