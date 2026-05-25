"""
Erstellt icon-192.png, icon-512.png und apple-touch-icon.png (180x180).
Keine externen Bibliotheken nötig – nur stdlib.
Traktorsymbol: weißes 🚜 auf dunkelgrünem/rotem Hintergrund (Mischfarbe, da beide Marken).
Hintergrund: #2c2c2e (App-Surface-Farbe)
"""
import struct, zlib, math

def png(w, h, pixels):
    def chunk(tag, data):
        c = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', c)
    raw = b''
    for row in pixels:
        raw += b'\x00' + bytes([v for px in row for v in px])
    compressed = zlib.compress(raw, 9)
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', compressed)
            + chunk(b'IEND', b''))

def make_icon(size, outfile):
    bg = (44, 44, 46)
    fg = (242, 242, 247)

    pixels = [[bg] * size for _ in range(size)]

    cx, cy = size // 2, size // 2
    r = size * 0.42

    # Kreis (Hintergrund-Akzent)
    for y in range(size):
        for x in range(size):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r ** 2:
                # radiales Gefälle: dunkelrot links, dunkelgrün rechts
                t = x / size
                red   = (int(140 * (1 - t)), int(35 * (1 - t)), int(19 * (1 - t)))
                green = (int(14 * t), int(83 * t), int(14 * t))
                pixels[y][x] = (red[0] + green[0], red[1] + green[1], red[2] + green[2])

    # Traktor-Silhouette (skaliert auf Icon-Größe)
    # Großes Hinterrad
    def circle_ring(px_arr, cx2, cy2, r_out, r_in, color, alpha=1.0):
        for y2 in range(max(0, int(cy2 - r_out) - 1), min(size, int(cy2 + r_out) + 2)):
            for x2 in range(max(0, int(cx2 - r_out) - 1), min(size, int(cx2 + r_out) + 2)):
                d = math.sqrt((x2 - cx2) ** 2 + (y2 - cy2) ** 2)
                if r_in <= d <= r_out:
                    bg2 = px_arr[y2][x2]
                    px_arr[y2][x2] = tuple(int(bg2[i] * (1 - alpha) + color[i] * alpha) for i in range(3))

    def filled_rect(px_arr, x1, y1, x2, y2, color, alpha=1.0):
        for y2 in range(max(0, y1), min(size, y2)):
            for x2r in range(max(0, x1), min(size, x2)):
                bg2 = px_arr[y2][x2r]
                px_arr[y2][x2r] = tuple(int(bg2[i] * (1 - alpha) + color[i] * alpha) for i in range(3))

    s = size / 100  # Skale

    # Großes Hinterrad
    hrx, hry, hrr = cx + 25 * s, cy + 12 * s, 26 * s
    circle_ring(pixels, hrx, hry, hrr, hrr - 6 * s, fg, 0.9)
    # Kreuz-Speichen
    for dx2, dy2 in [(0, 1), (1, 0), (0.7, 0.7), (-0.7, 0.7)]:
        for t in range(int(hrr)):
            for dt in [-1, 0, 1]:
                nx = int(hrx + dx2 * t + dy2 * dt * s)
                ny = int(hry + dy2 * t - dx2 * dt * s)
                nx2 = int(hrx - dx2 * t + dy2 * dt * s)
                ny2 = int(hry - dy2 * t - dx2 * dt * s)
                for px2, py2 in [(nx, ny), (nx2, ny2)]:
                    if 0 <= px2 < size and 0 <= py2 < size:
                        bg2 = pixels[py2][px2]
                        pixels[py2][px2] = tuple(int(bg2[i] * 0.25 + fg[i] * 0.75) for i in range(3))

    # Kleines Vorderrad
    vrx, vry, vrr = cx - 28 * s, cy + 16 * s, 14 * s
    circle_ring(pixels, vrx, vry, vrr, vrr - 4 * s, fg, 0.85)

    # Motorhaube
    filled_rect(pixels, int(cx - 40 * s), int(cy - 6 * s), int(cx - 8 * s), int(cy + 18 * s), fg, 0.30)
    # Körper
    filled_rect(pixels, int(cx - 8 * s), int(cy - 12 * s), int(cx + 20 * s), int(cy + 18 * s), fg, 0.25)
    # Kabine
    filled_rect(pixels, int(cx + 8 * s), int(cy - 32 * s), int(cx + 30 * s), int(cy + 18 * s), fg, 0.35)
    # Auspuff
    filled_rect(pixels, int(cx - 20 * s), int(cy - 50 * s), int(cx - 14 * s), int(cy - 10 * s), fg, 0.85)

    return png(size, size, pixels)

for size, name in [(512, 'icon-512.png'), (192, 'icon-192.png'), (180, 'apple-touch-icon.png')]:
    data = make_icon(size, name)
    with open(name, 'wb') as f:
        f.write(data)
    print(f'✅ {name} ({size}x{size})')

print('Fertig.')
