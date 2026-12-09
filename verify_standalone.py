import re,sys,pathlib
d=pathlib.Path('scripts/activity-demo');E={'-','—','TBD','待补'};e=[]
for f in sorted(d.glob('segment-*.md')):
 R=[l for l in f.read_text(encoding='utf-8').splitlines() if re.match(r'^\|\s*[1-7]-\d+\s*\|',l)]
 t=sum(int(r.split('|')[-2]) for r in R)
 if not 120<=t<=240:e.append('AC1 %s %d 秒超出 120-240'%(f.name,t))
 for r in R:
  c=[x.strip() for x in r.split('|')[1:-1]]
  if any(not c[i] or c[i] in E for i in (1,2,3,4)):e.append('AC2 %s 镜 %s 空列'%(f.name,c[0]))
s7=(d/'segment-07.md').read_text(encoding='utf-8')
if not('逐条复核' in s7 and '提交' in s7 and '不得直接对外发送' in s7 and '不计算金额' in s7):e.append('AC3 段 7 缺复核提交或 AI 边界')
dd=(d/'demo-data.md').read_text(encoding='utf-8')
A=[l for l in dd.splitlines() if '| 活动 |' in l];G=[l for l in dd.splitlines() if '| 报名者 |' in l];x={}
for r in G:
 c=[y.strip() for y in r.split('|')[1:-1]];x[c[6]]=x.get(c[6],0)+1
 if c[0]!='demo=true':e.append('AC4 %s 未标虚构'%c[2])
if len(A)!=2 or len(G)!=12:e.append('AC4 行数 %d/%d 期望 2/12'%(len(A),len(G)))
if sorted(x.values())!=[4,8]:e.append('AC4 分布 %s 期望 8+4'%sorted(x.values()))
print('\n'.join(e) if e else 'SCRIPT_CHECK_OK');sys.exit(1 if e else 0)