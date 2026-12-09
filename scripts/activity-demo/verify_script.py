#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""活动模块录屏脚本结构验收（对应 4 条 AC）。

用法: python verify_script.py [目录]
通过: 打印 SCRIPT_CHECK_OK 并以 0 退出
失败: 打印逐条违规明细并以 1 退出
"""
import io
import os
import re
import sys

PLACEHOLDERS = {'', '-', '—', '--', 'TBD', 'tbd', '待补', '待填', 'xxx', 'X', '占位'}
COLS = ['画面', '操作', '旁白全文', '字幕要点', '时长（秒）']


def read(path):
    with io.open(path, encoding='utf-8') as f:
        return f.read()


def parse_tables(text):
    tables, cur = [], []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith('|') and s.endswith('|'):
            cells = [c.strip() for c in s.strip('|').split('|')]
            cur.append(cells)
        else:
            if cur:
                tables.append(cur)
                cur = []
    if cur:
        tables.append(cur)
    return tables


def is_sep(cells):
    return all(re.fullmatch(r':?-{2,}:?', c) for c in cells)


def data_rows(table):
    """返回 (表头, 数据行)，跳过 Markdown 分隔行。"""
    head = table[0]
    rows = [r for r in table[1:] if not is_sep(r)]
    return head, rows


def parse_duration(s):
    """支持 140 与 2:20 两种写法，返回秒数；无法解析返回 None。"""
    s = s.strip()
    if re.fullmatch(r'[0-9]+', s):
        return int(s)
    m = re.fullmatch(r'([0-9]+):([0-9]{2})', s)
    if m:
        return int(m.group(1)) * 60 + int(m.group(2))
    return None


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    errors = []
    info = {}

    seg_files = ['segment-%02d.md' % i for i in range(1, 8)]
    present = [f for f in seg_files if os.path.isfile(os.path.join(root, f))]
    extra = [f for f in os.listdir(root) if re.fullmatch(r'segment-[0-9]{2}\.md', f) and f not in seg_files]
    if len(present) != 7 or extra:
        errors.append('AC1 段数 != 7（找到 %d 个：%s；多余：%s）' % (len(present), ','.join(present) or '无', ','.join(extra) or '无'))

    total_shots, total_cells = 0, 0
    seg_sum = {}
    all_shots = []
    for f in present:
        k = int(f[8:10])
        text = read(os.path.join(root, f))
        tables = parse_tables(text)
        shot_tables = []
        for t in tables:
            head, rows = data_rows(t)
            if head[:1] == ['镜头'] and len(head) == 6:
                shot_tables.append((head, rows))
        if len(shot_tables) != 1:
            errors.append('AC2 %s 镜头表数量 = %d（应为 1）' % (f, len(shot_tables)))
            continue
        head, rows = shot_tables[0]
        if head[1:] != COLS:
            errors.append('AC2 %s 表头不符：%s' % (f, ' | '.join(head)))
        if not rows:
            errors.append('AC2 %s 镜头表为空' % f)
            continue
        s_sum = 0
        for r in rows:
            if len(r) != 6:
                errors.append('AC2 %s 行 %s 列数 %d != 6' % (f, r[0], len(r)))
                continue
            shot = r[0]
            total_shots += 1
            filled = 0
            for idx, name in zip(range(1, 5), COLS[:4]):
                v = r[idx]
                if v.strip() in PLACEHOLDERS:
                    errors.append('AC2 %s 镜 %s 列「%s」为空或占位（%r）' % (f, shot, name, v))
                else:
                    filled += 1
            sec = parse_duration(r[5])
            if sec is None:
                errors.append('AC1 %s 镜 %s 时长无法解析：%r' % (f, shot, r[5]))
            else:
                filled += 1
                s_sum += sec
            if filled == 5:
                total_cells += 1
            all_shots.append((shot, r))
        seg_sum[k] = (s_sum, len(rows))
        if s_sum < 120 or s_sum > 240:
            errors.append('AC1 %s 时长合计 %d 秒，超出 120–240' % (f, s_sum))

    if len(seg_sum) == 7:
        info['段数'] = 7
        info['镜头总数'] = total_shots
        info['五列非空计数'] = total_cells
        info['时长合计（秒）'] = sum(v[0] for v in seg_sum.values())
        if total_shots != total_cells:
            errors.append('AC2 镜头总数 %d != 五列非空计数 %d' % (total_shots, total_cells))

    seg7 = os.path.join(root, 'segment-07.md')
    if not os.path.isfile(seg7):
        errors.append('AC3 缺少 segment-07.md')
    else:
        t7 = read(seg7)
        hit = None
        for shot, r in all_shots:
            if not shot.startswith('7-'):
                continue
            body = r[1] + r[2]
            if '逐条复核' in body and '提交' in body:
                vo = r[3]
                if re.search('复核|核对', vo) and '提交' in vo:
                    hit = shot
                    break
        if not hit:
            errors.append('AC3 第 7 段缺少同时含「逐条复核」与「提交」且旁白具备复核/提交语义的镜头')
        else:
            info['AC3 命中镜头'] = hit
        if not re.search(r'不得直接对外发送|不会自动对外发送|不会自动发给任何人', t7):
            errors.append('AC3 第 7 段未明确「不得直接对外发送」的等价表述')
        if not re.search('AI 不(计算金额|计算金额)|不计算金额', t7):
            errors.append('AC3 第 7 段未写明「AI 不计算金额」')

    demo = os.path.join(root, 'demo-data.md')
    if not os.path.isfile(demo):
        errors.append('AC4 缺少 demo-data.md')
    else:
        text = read(demo)
        acts, regs = [], []
        for t in parse_tables(text):
            head, rows = data_rows(t)
            if not head or head[0] != 'demo':
                continue
            if head[1] == '类型':
                kinds = set(r[1] for r in rows if len(r) > 1)
                if kinds == {'活动'}:
                    acts.extend(rows)
                elif kinds == {'报名者'}:
                    regs.extend(rows)
        if len(acts) != 2:
            errors.append('AC4 活动行数 %d != 2' % len(acts))
        if len(regs) != 12:
            errors.append('AC4 报名者行数 %d != 12' % len(regs))
        bad = [r[2] for r in acts + regs if len(r) < 3 or r[0] != 'demo=true']
        if bad:
            errors.append('AC4 未标记虚构的记录：%s' % ','.join(bad))
        act_ids = set(r[2] for r in acts)
        dist = {}
        for r in regs:
            if len(r) < 7:
                continue
            aid = r[6]
            dist[aid] = dist.get(aid, 0) + 1
            if aid not in act_ids:
                errors.append('AC4 报名者 %s 所属活动 %s 不在活动表' % (r[2], aid))
        info['活动数'] = len(acts)
        info['报名者数'] = len(regs)
        info['报名者分布'] = ', '.join('%s=%d' % (k, v) for k, v in sorted(dist.items()))
        if sorted(dist.values()) != [4, 8]:
            errors.append('AC4 报名者分布 %s，期望 8 + 4' % sorted(dist.values()))

    print('== 活动模块录屏脚本结构验收 ==')
    for k in sorted(info):
        print('%-16s %s' % (k, info[k]))
    for k in sorted(seg_sum):
        print('段 %d  镜头 %2d  时长合计 %3d 秒' % (k, seg_sum[k][1], seg_sum[k][0]))
    if errors:
        print('')
        print('FAIL %d 项：' % len(errors))
        for e in errors:
            print(' - ' + e)
        return 1
    print('')
    print('SCRIPT_CHECK_OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())