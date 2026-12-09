import re,sys
t=open(sys.argv[1],encoding='utf-8').read().splitlines();E={'-','—','TBD','待补'};e=[]
R=[l for l in t if re.match(r'^\|\s*[1-7]-\d+\s*\|',l)]
if len(R)!=49:e.append('镜头总数 %d != 49'%len(R))
S={}
for r in R:
 c=[x.strip() for x in r.split('|')[1:-1]];S.setdefault(c[0].split('-')[0],[]).append((r,c))
if sorted(S)!=list('1234567'):e.append('段号 %s 期望 1-7'%sorted(S))
for k in sorted(S):
 t1=sum(int(c[-1]) for _,c in S[k])
 if not 120<=t1<=240:e.append('AC1 段 %s 时长 %d 超出 120-240'%(k,t1))
 for _,c in S[k]:
  if any(not c[i] or c[i] in E for i in (1,2,3,4)):e.append('AC2 段 %s 镜 %s 空列'%(k,c[0]))
s7='\n'.join(r for r,_ in S.get('7',[]))
if not('逐条复核' in s7 and '提交' in s7 and '不得直接对外发送' in s7 and '不计算金额' in s7):e.append('AC3 段 7 缺复核提交或 AI 边界')
A=[l for l in t if re.match(r'^- ACT-\d{3}',l)];G=[l for l in t if re.match(r'^- P-\d{2} ',l)]
if len(A)!=2:e.append('AC4 活动 %d != 2'%len(A))
if len(G)!=12:e.append('AC4 报名者 %d != 12'%len(G))
x={}
for r in G:
 c=[y.strip() for y in r.split('｜')]
 if 'demo=true' not in r:e.append('AC4 %s 未标虚构'%c[0])
 x[c[1]]=x.get(c[1],0)+1
if sorted(x.values())!=[4,8]:e.append('AC4 分布 %s 期望 8+4'%sorted(x.values()))
print('\n'.join(e) if e else 'SCRIPT_CHECK_OK');sys.exit(1 if e else 0)