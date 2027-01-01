"""Prepare the two licensed examples and their time-aligned spectrograms."""

from array import array
import cmath
from hashlib import sha256
from io import BytesIO
import math
from pathlib import Path
import struct
import sys
import urllib.request
import wave
import zlib

# Audio S1 and S3, Secora et al. (2012). See SOURCES.md for terms and provenance.
CLIPS = {
    1: ("896cd732f2cfd98a62b2263d9c62e0420626bfbfdef33c87d61ad0f9a0e3671b", (99, 255, 179)),
    3: ("72464a0533884e912653b7640929e991ac267d935526bde32b93c7abdf80c323", (255, 159, 87)),
}
SOURCE = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0034135.s00"
CACHE = Path(__file__).resolve().parents[1] / "data" / "site"
TOP_HZ = 10000


def recording(number, cache, download):
    path = cache / f"s{number}.wav"
    if path.exists():
        data = path.read_bytes()
    elif download:
        with urllib.request.urlopen(SOURCE + str(number), timeout=45) as response:
            data = response.read(1_000_000)
    else:
        raise ValueError(f"{path.name} missing. Run python3 -m website.build --download first.")
    if sha256(data).hexdigest() != CLIPS[number][0]:
        raise ValueError(f"Unexpected data for {path.name}. No audio written.")
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as file:
            file.write(data)
    return data


def fft(samples, roots):
    """Radix-2 Fourier transform of one window, using precomputed roots."""
    if len(samples) == 1:
        return samples
    even = fft(samples[::2], roots[::2])
    odd = fft(samples[1::2], roots[::2])
    terms = [z * w for z, w in zip(odd, roots)]
    return ([a + b for a, b in zip(even, terms)] +
            [a - b for a, b in zip(even, terms)])


def spectrogram(samples, rate, width):
    """Center each time bin on the corresponding fraction of the playback duration."""
    # The original sample rates differ by 2x. Keep the same ~23 ms Hann window.
    size = 2 ** round(math.log2(rate * .023))
    bins = 1 + round(TOP_HZ * size / rate)
    roots = [cmath.exp(-2j * math.pi * k / size) for k in range(size // 2)]
    window = [0.5 - 0.5 * math.cos(2 * math.pi * k / (size - 1)) for k in range(size)]
    pad = [0] * (size // 2)
    padded = pad + list(samples) + pad
    columns = []
    for x in range(width):
        start = int((x + 0.5) * len(samples) / width)
        frame = [padded[start + k] * weight for k, weight in enumerate(window)]
        columns.append([abs(v) for v in fft(frame, roots)[:bins]])
    peak = max(map(max, columns))
    if not peak:
        raise ValueError("Silent recording")
    # Map the top 60 dB of each recording to ink. Low frequencies sit at the bottom.
    def ink(value):
        relative = 1 + 20 * math.log10(max(1e-6, value / peak)) / 60
        return round(255 * max(0, relative) ** 0.56)

    return [bytes(ink(c[k]) for c in columns) for k in reversed(range(bins))]


def png(rows, color):
    """Indexed PNG with a single ink color and 256 levels of opacity."""
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    header = struct.pack(">IIBBBBB", len(rows[0]), len(rows), 8, 3, 0, 0, 0)
    pixels = b"".join(b"\0" + row for row in rows)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"PLTE", bytes(color) * 256)
            + chunk(b"tRNS", bytes(range(256))) + chunk(b"IDAT", zlib.compress(pixels))
            + chunk(b"IEND", b""))


def prepare(output, download=False):
    lengths = []
    for number, (_, color) in CLIPS.items():
        data = recording(number, CACHE, download)
        with wave.open(BytesIO(data), "rb") as wav:
            if wav.getnchannels() != 1 or wav.getsampwidth() != 2:
                raise ValueError("Expected 16-bit mono PCM")
            rate = wav.getframerate()
            samples = array("h", wav.readframes(wav.getnframes()))
        if sys.byteorder == "big":
            samples.byteswap()
        seconds = len(samples) / rate
        rows = spectrogram(samples, rate, width=round(seconds * 160))
        (output / f"s{number}.png").write_bytes(png(rows, color))
        (output / f"s{number}.wav").write_bytes(data)
        lengths.append(seconds)
    return lengths
