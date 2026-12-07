#!/usr/bin/env python3
"""Gabung klip Tamiya jadi 1 video seamless (crossfade 1 detik).

Urutan: clips/clip1.mp4, clip2.mp4, clip3.mp4, clip4.mp4, ...
Semua klip dinormalkan ke 1920x1080, 30fps, audio stereo 48kHz
(audio senyap ditambahkan kalau klip tidak punya audio).
Output: output/video-tamiya-balapan.mp4
Rumus durasi akhir: total durasi klip - 1 detik x (jumlah klip - 1)
"""
import glob, json, subprocess, sys, os

CLIP_DIR = sys.argv[1] if len(sys.argv) > 1 else "clips"
OUT = sys.argv[2] if len(sys.argv) > 2 else "output/video-tamiya-balapan.mp4"
XFADE = 1.0

files = sorted(glob.glob(os.path.join(CLIP_DIR, "clip*.mp4")))
if len(files) < 2:
    sys.exit(f"Butuh minimal 2 klip clip*.mp4 di {CLIP_DIR}/, ketemu {len(files)}")

def duration(f):
    out = subprocess.check_output(["ffprobe","-v","quiet","-print_format","json","-show_format",f])
    return float(json.loads(out)["format"]["duration"])

durs = [duration(f) for f in files]
print("Klip:", list(zip(files, durs)))

# Normalisasi tiap klip
norm = []
tmp_dir = os.path.join(os.path.dirname(os.path.abspath(OUT)), "_tmp")
os.makedirs(tmp_dir, exist_ok=True)
for i, f in enumerate(files):
    o = os.path.join(tmp_dir, f"n{i}.mp4")
    subprocess.run(["ffmpeg","-y","-v","error","-i",f,
        "-f","lavfi","-i","anullsrc=cl=stereo:r=48000",
        "-filter_complex","[0:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p[v];[0:a][1:a]amerge=inputs=2,pan=stereo|c0<c0+c2|c1<c1+c3[a]",
        "-map","[v]","-map","[a]","-shortest","-c:v","libx264","-c:a","aac",o], check=True)
    norm.append(o)

# Rantai xfade + acrossfade
inputs = []
for f in norm: inputs += ["-i", f]
filters, vlabel, alabel, offset, total = [], "0:v", "0:a", 0.0, durs[0]
for i in range(1, len(norm)):
    offset = total - XFADE
    nv, na = f"v{i}", f"a{i}"
    filters.append(f"[{vlabel}][{i}:v]xfade=transition=fade:duration={XFADE}:offset={offset:.3f}[{nv}]")
    filters.append(f"[{alabel}][{i}:a]acrossfade=d={XFADE}[{na}]")
    vlabel, alabel, total = nv, na, total + durs[i] - XFADE

os.makedirs(os.path.dirname(OUT), exist_ok=True)
cmd = ["ffmpeg","-y","-v","error",*inputs,"-filter_complex",";".join(filters),
       "-map",f"[{vlabel}]","-map",f"[{alabel}]","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac",OUT]
subprocess.run(cmd, check=True)
print(f"SELESAI: {OUT} | durasi perkiraan {total:.1f} detik")
