"""Tao giong doc va moc thoi gian tung tieng (can mang, gui cau thoai den may chu Microsoft).
python scripts/giong.py <thu muc ra> "<cau thoai>" [giong] [toc do] [cao do]"""
import sys, json, asyncio, edge_tts
out, text = sys.argv[1:3]; giong, toc, cao = (sys.argv[3:] + ['vi-VN-NamMinhNeural', '+8%', '+18Hz'][len(sys.argv) - 3:])[:3]
async def main():
    w = []
    with open(out + '/giong.mp3', 'wb') as f:
        async for c in edge_tts.Communicate(text, giong, rate=toc, pitch=cao, boundary='WordBoundary').stream():
            if c['type'] == 'audio': f.write(c['data'])
            elif c['type'] == 'WordBoundary': w.append([c['text'], c['offset'] / 1e7, c['duration'] / 1e7])
    json.dump(w, open(out + '/moc.json', 'w', encoding='utf8'), ensure_ascii=False); [sys.stdout.buffer.write(f'{a:12s} {b:.2f} {d:.2f}\n'.encode()) for a, b, d in w]
asyncio.run(main())
