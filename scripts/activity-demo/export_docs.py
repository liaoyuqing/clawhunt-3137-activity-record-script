#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 Markdown 源（同源，不维护第二份）导出为 DOCX，再调 LibreOffice 转 PDF。

用法: python export_docs.py
输出: docs/exports/activity-demo.docx 与 docs/exports/activity-demo.pdf
"""
import io
import os
import re
import subprocess
import sys

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(os.path.dirname(ROOT))
OUT_DIR = os.path.join(WORK, 'docs', 'exports')
DOCX = os.path.join(OUT_DIR, 'activity-demo.docx')
PDF = os.path.join(OUT_DIR, 'activity-demo.pdf')
SOURCES = ['index.md'] + ['segment-%02d.md' % i for i in range(1, 8)] + ['demo-data.md']
FONT_CN = '微软雅黑'
WIDE_COLS = 9            # 列数达到该值即转横向页
PORTRAIT_W = 17.4        # A4 纵向可用宽度（cm）
LANDSCAPE_W = 25.8       # A4 横向可用宽度（cm）


def rel(path):
    return os.path.relpath(path, WORK).replace(os.sep, '/')


def read(p):
    with io.open(p, encoding='utf-8') as f:
        return f.read()


def set_cn_font(run, size=None, bold=None):
    run.font.name = FONT_CN
    run._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_CN)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def add_rich(par, text, size=None, bold_all=False):
    for seg in re.split(r'(\*\*[^*]+\*\*)', text):
        if not seg:
            continue
        bold = bold_all
        if seg.startswith('**') and seg.endswith('**') and len(seg) > 4:
            seg, bold = seg[2:-2], True
        set_cn_font(par.add_run(seg), size=size, bold=bold)


def disp(s):
    """按显示宽度计：中日韩字符记 2，其余记 1。"""
    return sum(2 if ord(ch) > 127 else 1 for ch in s)


def widths(head, body, usable):
    weights = []
    for i, h in enumerate(head):
        longest = max([disp(h)] + [disp(r[i]) for r in body if i < len(r)])
        weights.append(min(max(longest, 8), 48))
    total = float(sum(weights))
    return [usable * w / total for w in weights]


def add_table(doc, rows, usable, font_size):
    head = [c.strip() for c in rows[0].strip('|').split('|')]
    body = []
    for line in rows[1:]:
        cells = [c.strip() for c in line.strip('|').split('|')]
        if all(re.fullmatch(r':?-{2,}:?', c) for c in cells):
            continue
        body.append(cells)
    table = doc.add_table(rows=1, cols=len(head))
    table.style = 'Table Grid'
    table.autofit = False
    tblPr = table._tbl.tblPr
    layout = OxmlElement('w:tblLayout')
    layout.set(qn('w:type'), 'fixed')
    tblPr.append(layout)
    tblW = OxmlElement('w:tblW')
    tblW.set(qn('w:type'), 'dxa')
    tblW.set(qn('w:w'), str(int(usable * 567)))
    tblPr.append(tblW)
    ws = widths(head, body, usable)
    for i, h in enumerate(head):
        cell = table.rows[0].cells[i]
        cell.width = Cm(ws[i])
        cell.text = ''
        add_rich(cell.paragraphs[0], h, size=font_size, bold_all=True)
    for r in body:
        cells = table.add_row().cells
        for i in range(len(head)):
            cells[i].width = Cm(ws[i])
            cells[i].text = ''
            add_rich(cells[i].paragraphs[0], r[i] if i < len(r) else '', size=font_size)


class Builder(object):
    def __init__(self):
        self.doc = Document()
        style = self.doc.styles['Normal']
        style.font.name = FONT_CN
        style.element.rPr.rFonts.set(qn('w:eastAsia'), FONT_CN)
        style.font.size = Pt(10)
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        for m in ('top_margin', 'bottom_margin', 'left_margin', 'right_margin'):
            setattr(sec, m, Cm(1.8))
        self.landscape = False
        self.pending_portrait = False

    def _portrait(self):
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        sec.orientation = WD_ORIENT.PORTRAIT
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        for m in ('top_margin', 'bottom_margin', 'left_margin', 'right_margin'):
            setattr(sec, m, Cm(1.8))
        self.landscape = False
        self.pending_portrait = False

    def _landscape(self):
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
        for m in ('top_margin', 'bottom_margin', 'left_margin', 'right_margin'):
            setattr(sec, m, Cm(1.6))
        self.landscape = True
        self.pending_portrait = False

    def content(self, ncols):
        if ncols >= WIDE_COLS and not self.landscape:
            self._landscape()
            return LANDSCAPE_W
        if ncols < WIDE_COLS and self.landscape:
            self._portrait()
        elif self.pending_portrait:
            self._portrait()
        return LANDSCAPE_W if self.landscape else PORTRAIT_W

    def table(self, rows):
        ncols = len(rows[0].strip('|').split('|'))
        usable = self.content(ncols)
        add_table(self.doc, rows, usable, 8.0 if ncols >= WIDE_COLS else 8.5)
        if self.landscape:
            self.pending_portrait = True
        self.doc.add_paragraph()

    def heading(self, level, text):
        if self.landscape:
            self._portrait()
        elif self.pending_portrait:
            self._portrait()
        sizes = {1: 18, 2: 14, 3: 12}
        p = self.doc.add_heading(level=level)
        add_rich(p, text, size=sizes[level], bold_all=True)

    def bullet(self, text):
        if self.landscape:
            self._portrait()
        p = self.doc.add_paragraph(style='List Bullet')
        add_rich(p, text, size=10)

    def quote(self, text):
        if self.landscape:
            self._portrait()
        p = self.doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.8)
        r = p.add_run(text)
        set_cn_font(r, size=9, bold=False)
        r.font.color.rgb = RGBColor(0x60, 0x60, 0x60)

    def para(self, text):
        if self.landscape:
            self._portrait()
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_rich(p, text, size=10)

    def page_break(self):
        if self.landscape:
            self._portrait()
        self.doc.add_page_break()


def convert(b, md_path, first):
    lines = read(md_path).splitlines()
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith('|') and i + 1 < len(lines) and lines[i + 1].strip().startswith('|'):
            tbl = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                tbl.append(lines[i].strip())
                i += 1
            b.table(tbl)
            continue
        i += 1
        if not s:
            continue
        if s.startswith('### '):
            b.heading(3, s[4:].strip())
        elif s.startswith('## '):
            b.heading(2, s[3:].strip())
        elif s.startswith('# '):
            b.heading(1, s[2:].strip())
        elif s.startswith('- '):
            b.bullet(s[2:].strip())
        elif s.startswith('> '):
            b.quote(s[2:].strip())
        else:
            b.para(s)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    b = Builder()
    for i, name in enumerate(SOURCES):
        path = os.path.join(ROOT, name)
        if not os.path.isfile(path):
            print('缺少源文件：%s' % path)
            return 1
        convert(b, path, i == 0)
        if i != len(SOURCES) - 1:
            b.page_break()
    b.doc.save(DOCX)
    print('docx %s %d' % (rel(DOCX), os.path.getsize(DOCX)))
    soffice = r'C:\Program Files\LibreOffice\program\soffice.exe'
    if not os.path.isfile(soffice):
        print('缺少 LibreOffice：%s' % soffice)
        return 1
    # 独立用户配置目录，避免与已打开的 LibreOffice 实例抢锁导致 rc=1
    import tempfile
    profile = 'file:///' + os.path.join(tempfile.gettempdir(), 'lo-profile-activity-demo').replace('\\', '/')
    last = None
    for attempt in (1, 2):
        cmd = [soffice, '--headless', '-env:UserInstallation=' + profile,
               '--convert-to', 'pdf', '--outdir', OUT_DIR, DOCX]
        last = subprocess.run(cmd, capture_output=True)
        ok = last.returncode == 0 and os.path.isfile(PDF)
        msg = last.stdout.decode('utf-8', 'ignore').replace(DOCX, rel(DOCX)).replace(OUT_DIR, '.')
        print('soffice try%d rc=%d %s' % (attempt, last.returncode, msg.strip()))
        if ok:
            break
    if last is None or last.returncode != 0 or not os.path.isfile(PDF):
        print((last.stderr if last else b'').decode('utf-8', 'ignore')[:800])
        return 1
    print('pdf %s %d' % (rel(PDF), os.path.getsize(PDF)))
    return 0


if __name__ == '__main__':
    sys.exit(main())