#!/usr/bin/env python3
"""Validate the Ansible tutorial media without third-party dependencies."""

from __future__ import annotations

import json
import re
import shutil
import struct
import subprocess
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / 'Ansible_教程.md'
PPTX = ROOT / 'Ansible_教程.pptx'
MANIFEST = ROOT / 'media_manifest.json'


def png_size(path: Path) -> tuple[int, int]:
    with path.open('rb') as handle:
        header = handle.read(24)
    if header[:8] != b'\x89PNG\r\n\x1a\n' or header[12:16] != b'IHDR':
        raise ValueError(f'not a PNG: {path}')
    return struct.unpack('>II', header[16:24])


def gif_info(path: Path) -> tuple[int, int, int, int]:
    """Return (width, height, frames, total_duration_ms) using Pillow if present."""
    data = path.read_bytes()
    if data[:6] not in (b'GIF87a', b'GIF89a'):
        raise ValueError(f'not a GIF: {path}')
    width, height = struct.unpack('<HH', data[6:10])
    try:
        from PIL import Image  # type: ignore
    except Exception:
        return width, height, -1, -1
    im = Image.open(path)
    frames = getattr(im, 'n_frames', 1)
    total = 0
    for i in range(frames):
        im.seek(i)
        total += int(im.info.get('duration', 0) or 0)
    return width, height, frames, total


def ffprobe(path: Path) -> tuple[str, int, int, float, float] | None:
    if not shutil.which('ffprobe'):
        return None
    raw = subprocess.check_output(
        [
            'ffprobe', '-v', 'error', '-select_streams', 'v:0',
            '-show_entries', 'stream=codec_name,width,height,r_frame_rate',
            '-show_entries', 'format=duration', '-of', 'json', str(path),
        ],
        text=True,
    )
    data = json.loads(raw)
    stream = data['streams'][0]
    num, den = stream['r_frame_rate'].split('/')
    fps = float(num) / float(den)
    return stream['codec_name'], stream['width'], stream['height'], fps, float(data['format']['duration'])


def main() -> int:
    errors: list[str] = []
    manifest = json.loads(MANIFEST.read_text())
    text = MD.read_text()

    images = set(re.findall(r'\]\((images/[^)\s]+\.(?:png|gif))\)', text))
    images.update(re.findall(r'poster="(images/[^"]+)"', text))
    videos = set(re.findall(r'\]\((videos/[^)\s]+\.mp4)\)', text))
    videos.update(re.findall(r'<source src="(videos/[^"]+)"', text))

    for rel in sorted(images | videos):
        if not (ROOT / rel).is_file():
            errors.append(f'missing reference: {rel}')
    if len(images) != 52:
        errors.append(f'image references: expected 52, found {len(images)}')
    if len(videos) != 2 or text.count('<video') != 2 or text.count('<source ') != 2:
        errors.append(f'video references/players: {len(videos)}/{text.count("<video")}/{text.count("<source ")}')
    if re.search(r'!\[[^\n]*\]\(images/[^\n]+\.gif\)', text):
        errors.append('Markdown still embeds a GIF as an image')
    if '动图' in text:
        errors.append('Markdown still contains stale 动图 wording')

    for rel in sorted(images):
        path = ROOT / rel
        if path.suffix == '.png':
            name = path.stem
            expected = manifest['specs']['diagram_png']
            if name.startswith('poster_') and not name.endswith('_4k'):
                expected = manifest['specs']['poster_png']
            elif name.startswith('poster_') and name.endswith('_4k'):
                expected = manifest['specs']['cover_4k_png']
            if png_size(path) != tuple(expected):
                errors.append(f'image size: {rel} {png_size(path)}')
        elif path.suffix == '.gif':
            try:
                w, h, _frames, total = gif_info(path)
                if (w, h) != tuple(manifest['specs']['gif']):
                    errors.append(f'gif size: {rel} {(w, h)}')
                if total > 0 and rel in ('images/gif_an_ten.gif', 'images/gif_an_rollback.gif'):
                    want = 9600 if rel.endswith('ten.gif') else 5000
                    if total != want:
                        errors.append(f'gif duration: {rel} {total}ms != {want}ms')
            except ValueError as exc:
                errors.append(str(exc))

    on_disk = sorted(p.name for p in (ROOT / 'images').iterdir() if p.is_file())
    referenced = sorted(Path(rel).name for rel in images)
    if on_disk != referenced:
        errors.append(f'images/ vs MD mismatch: disk={len(on_disk)} md={len(referenced)}')

    for item in manifest['videos']:
        for key in ('file', 'poster', 'cover', 'fallback'):
            if not (ROOT / item[key]).is_file():
                errors.append(f'missing {key}: {item[key]}')
        poster = ROOT / item['poster']
        cover = ROOT / item['cover']
        if poster.is_file() and png_size(poster) != tuple(manifest['specs']['poster_png']):
            errors.append(f'poster size: {item["poster"]} {png_size(poster)}')
        if cover.is_file() and png_size(cover) != tuple(manifest['specs']['cover_4k_png']):
            errors.append(f'cover size: {item["cover"]} {png_size(cover)}')
        probe = ffprobe(ROOT / item['file'])
        if probe:
            codec, width, height, fps, duration = probe
            spec = manifest['specs']['video']
            if codec != spec['codec'] or (width, height) != (spec['width'], spec['height']) or abs(fps - spec['fps']) > 0.01:
                errors.append(f'video stream: {item["file"]} {probe}')
            if abs(duration - item['duration']) > 0.1:
                errors.append(f'video duration: {item["file"]} {duration:.3f}s')

    with zipfile.ZipFile(PPTX) as archive:
        slides = [n for n in archive.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml', n)]
        media = [n for n in archive.namelist() if n.startswith('ppt/media/') and n.endswith('.mp4')]
        bad = archive.testzip()
    if bad:
        errors.append(f'PPTX corrupt entry: {bad}')
    if len(slides) != manifest['documents']['slides']:
        errors.append(f'PPT slides: expected {manifest["documents"]["slides"]}, found {len(slides)}')
    if len(media) != manifest['counts']['videos']:
        errors.append(f'PPT videos: expected {manifest["counts"]["videos"]}, found {len(media)}')

    if errors:
        print('FAILED')
        for error in errors:
            print(' -', error)
        return 1
    print(f"OK  images={len(images)} videos={len(videos)} slides={len(slides)} embedded_mp4={len(media)}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
