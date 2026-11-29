#!/usr/bin/env python3
"""보유 주택(동탄린스트라우스더레이크) 시세 추이 차트를 생성한다.

데이터 출처는 content/02-invest/realestate/records/*.md 의 frontmatter가 아니라
아래 TRADES/HISTORY 상수다. 네이버 부동산(단지 114565)에서 확인한 실거래와
한국부동산원 시세를 옮겨 적은 값이며, 갱신 시 이 파일을 수정한다.
"""
import os
import json

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'assets', 'img', 'invest')
DATA = os.path.join(ROOT, 'content', '02-invest', 'realestate', 'data.json')


def load_data():
    """data.json에서 실거래 시계열과 시세 범위를 읽는다. 주간 자동화가 이 파일을 갱신한다."""
    with open(DATA, encoding='utf-8') as f:
        d = json.load(f)
    trades = [(t['month'], float(t['avg']), int(t.get('count', 1))) for t in d['trades']]
    band = {'low': float(d['band']['low']), 'high': float(d['band']['high'])}
    return trades, band, d


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def mx(v):
    """억 단위 값을 '17.2억' 형태로."""
    return f'{v:.1f}억'


def line_chart(title, series, width=760, height=270, color='#0f766e',
               band=None, unit='억', note=''):
    pad_l, pad_r, pad_t, pad_b = 54, 20, 40, 42
    iw = width - pad_l - pad_r
    ih = height - pad_t - pad_b

    vals = [v for _, v in series]
    if band:
        vals += [band['low'], band['high']]
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * 0.15 or 0.5
    lo -= pad
    hi += pad

    def X(i):
        return pad_l + (iw / 2 if len(series) == 1 else iw * i / (len(series) - 1))

    def Y(v):
        return pad_t + ih * (1 - (v - lo) / (hi - lo))

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
         f'width="100%" role="img" aria-label="{esc(title)}" '
         f'style="max-width:100%;height:auto;font-family:-apple-system,BlinkMacSystemFont,'
         f'\'Apple SD Gothic Neo\',sans-serif">',
         f'<rect width="{width}" height="{height}" rx="10" fill="#fff" stroke="#e5e7eb"/>',
         f'<text x="{pad_l}" y="24" font-size="14" font-weight="700" fill="#111827">{esc(title)}</text>']
    if note:
        o.append(f'<text x="{width-pad_r}" y="24" font-size="10" fill="#9ca3af" '
                 f'text-anchor="end">{esc(note)}</text>')

    for k in range(5):
        v = lo + (hi - lo) * k / 4
        y = Y(v)
        o.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{width-pad_r}" y2="{y:.1f}" stroke="#f1f3f5"/>')
        o.append(f'<text x="{pad_l-8}" y="{y+4:.1f}" font-size="10" fill="#9ca3af" '
                 f'text-anchor="end">{v:.1f}</text>')

    if band:
        y1, y2 = Y(band['high']), Y(band['low'])
        o.append(f'<rect x="{pad_l}" y="{y1:.1f}" width="{iw}" height="{y2-y1:.1f}" '
                 f'fill="#fbbf24" opacity="0.13"/>')
        o.append(f'<line x1="{pad_l}" y1="{y1:.1f}" x2="{width-pad_r}" y2="{y1:.1f}" '
                 f'stroke="#f59e0b" stroke-width="1.2" stroke-dasharray="5 4"/>')
        o.append(f'<line x1="{pad_l}" y1="{y2:.1f}" x2="{width-pad_r}" y2="{y2:.1f}" '
                 f'stroke="#f59e0b" stroke-width="1.2" stroke-dasharray="5 4"/>')
        o.append(f'<text x="{width-pad_r}" y="{y1-6:.1f}" font-size="10" fill="#b45309" '
                 f'text-anchor="end">부동산원 시세 상한 {mx(band["high"])}</text>')
        o.append(f'<text x="{width-pad_r}" y="{y2+12:.1f}" font-size="10" fill="#b45309" '
                 f'text-anchor="end">하한 {mx(band["low"])}</text>')

    coords = [(X(i), Y(v)) for i, (_, v) in enumerate(series)]
    if len(coords) > 1:
        d = f'M {coords[0][0]:.1f} {pad_t+ih:.1f} '
        for x, y in coords:
            d += f'L {x:.1f} {y:.1f} '
        d += f'L {coords[-1][0]:.1f} {pad_t+ih:.1f} Z'
        o.append(f'<path d="{d}" fill="{color}" opacity="0.10"/>')
    pts = ' '.join(f'{x:.1f},{y:.1f}' for x, y in coords)
    o.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.4" '
             f'stroke-linejoin="round" stroke-linecap="round"/>')
    for (lab, v), (x, y) in zip(series, coords):
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#fff" stroke="{color}" stroke-width="2">'
                 f'<title>{esc(lab)}: {v:.2f}{esc(unit)}</title></circle>')

    lx, ly = coords[-1]
    o.append(f'<text x="{lx:.1f}" y="{ly-12:.1f}" font-size="12" font-weight="700" '
             f'fill="{color}" text-anchor="end">{series[-1][1]:.1f}{esc(unit)}</text>')

    step = max(1, len(series) // 7)
    for i, (lab, _) in enumerate(series):
        if i % step and i != len(series) - 1:
            continue
        o.append(f'<text x="{X(i):.1f}" y="{height-14}" font-size="9.5" fill="#6b7280" '
                 f'text-anchor="middle">{esc(lab)}</text>')
    o.append('</svg>')
    return ''.join(o)


def bar_chart(title, series, width=760, height=230, color='#2563eb'):
    """거래 건수 막대."""
    pad_l, pad_r, pad_t, pad_b = 54, 20, 38, 42
    iw = width - pad_l - pad_r
    ih = height - pad_t - pad_b
    hi = max(v for _, v in series) or 1

    def X(i):
        return pad_l + iw * (i + 0.5) / len(series)

    def Y(v):
        return pad_t + ih * (1 - v / hi)

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
         f'width="100%" role="img" aria-label="{esc(title)}" '
         f'style="max-width:100%;height:auto;font-family:-apple-system,BlinkMacSystemFont,'
         f'\'Apple SD Gothic Neo\',sans-serif">',
         f'<rect width="{width}" height="{height}" rx="10" fill="#fff" stroke="#e5e7eb"/>',
         f'<text x="{pad_l}" y="24" font-size="14" font-weight="700" fill="#111827">{esc(title)}</text>']
    for k in range(4):
        v = hi * k / 3
        y = Y(v)
        o.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{width-pad_r}" y2="{y:.1f}" stroke="#f1f3f5"/>')
        o.append(f'<text x="{pad_l-8}" y="{y+4:.1f}" font-size="10" fill="#9ca3af" '
                 f'text-anchor="end">{v:.0f}</text>')
    bw = iw / len(series) * 0.55
    for i, (lab, v) in enumerate(series):
        x = X(i) - bw / 2
        y = Y(v)
        o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{pad_t+ih-y:.1f}" '
                 f'rx="3" fill="{color}" opacity="0.8"><title>{esc(lab)}: {v}건</title></rect>')
        o.append(f'<text x="{X(i):.1f}" y="{y-5:.1f}" font-size="9" fill="{color}" '
                 f'text-anchor="middle">{v}</text>')
        o.append(f'<text x="{X(i):.1f}" y="{height-14}" font-size="9" fill="#6b7280" '
                 f'text-anchor="middle">{esc(lab[2:])}</text>')
    o.append('</svg>')
    return ''.join(o)


def main():
    os.makedirs(OUT, exist_ok=True)
    trades, band, meta = load_data()

    price = [(m, v) for m, v, _ in trades]
    vol = [(m, n) for m, _, n in trades]
    name = meta['complex']['name'].replace('(주상복합)', '')
    area = meta['complex']['area'].split(' ')[0]

    charts = {
        'realestate.svg': line_chart(
            f'보유 주택 시세 추이 · {name} {area}',
            price, band=band, note=f"실거래 월평균 · {meta['updated']} 기준"),
        'realestate_volume.svg': bar_chart('월별 실거래 건수', vol),
    }
    for name_, svg in charts.items():
        open(os.path.join(OUT, name_), 'w', encoding='utf-8').write(svg)
    print(f'realestate charts: {len(charts)}개 · 실거래 {len(trades)}개월 '
          f'({trades[0][0]} ~ {trades[-1][0]})')


if __name__ == '__main__':
    main()
