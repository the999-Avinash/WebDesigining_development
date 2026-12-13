from pathlib import Path
import struct
import zlib

root = Path(__file__).resolve().parents[1]
for name in ('Screenshot (6).png', 'Screenshot (8).png'):
    data = (root / name).read_bytes()
    assert data[:8] == b'\x89PNG\r\n\x1a\n', name
    pos = 8
    seen = []
    while pos < len(data):
        length, = struct.unpack_from('>I', data, pos)
        end = pos + 12 + length
        assert end <= len(data), name
        kind = data[pos+4:pos+8]
        payload = data[pos+8:pos+8+length]
        crc, = struct.unpack_from('>I', data, pos+8+length)
        assert zlib.crc32(kind + payload) == crc, name
        seen.append(kind)
        if kind == b'IHDR':
            width, height = struct.unpack_from('>II', payload)
            assert width > 0 and height > 0, name
        pos = end
        if kind == b'IEND':
            break
    assert seen[0] == b'IHDR' and b'IDAT' in seen and seen[-1] == b'IEND' and pos == len(data), name
    print(f'Valid PNG: {name} ({width}x{height})')
