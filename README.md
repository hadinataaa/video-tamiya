# Video Tamiya — Jalur Pembuatan di GitHub

Pipeline otomatis untuk membuat video Tamiya Mini 4WD dari klip-klip
pendek menjadi 1 video utuh yang seamless.

## Jalurnya (4 tahap)

1. **Buat klip** — Generate 4 klip x 10 detik di aplikasi video AI lain
   (generate langsung di Muse terblokir region/akun).
   Prompt siap pakai ada di `prompts/video-tamiya-prompt-package.md`:
   Klip 1 Start, Klip 2 Balapan, Klip 3 Lompatan, Klip 4 Finish.
2. **Upload klip ke repo ini** — Taruh di folder `clips/` dengan nama urut:
   `clip1.mp4`, `clip2.mp4`, `clip3.mp4`, `clip4.mp4`
3. **GitHub Actions jalan otomatis** — Workflow
   `.github/workflows/build-video.yml` terpicu setiap push ke `clips/`,
   atau jalankan manual: tab **Actions > Build Video Tamiya > Run workflow**.
   Ia menginstall ffmpeg lalu menjalankan `scripts/build_video.py`.
4. **Unduh hasil** — Di halaman run Actions, unduh artifact
   `video-tamiya-balapan` -> isinya `video-tamiya-balapan.mp4`.

## Spesifikasi hasil
- 1920x1080 (16:9), 30fps, H.264 + AAC
- Crossfade 1 detik antar klip (video + audio)
- Durasi akhir: 4 x 10 - 3 x 1 = **sekitar 37 detik**

## Jalan lokal (tanpa GitHub)
```bash
# butuh ffmpeg + python3
cp klip-kamu clips/clip1.mp4  # dst, urut
python3 scripts/build_video.py clips output/video-tamiya-balapan.mp4
```

## Cara push repo ini ke GitHub
```bash
gh auth login          # login sekali
gh repo create video-tamiya --public --source=. --push
# atau buat repo kosong di github.com, lalu:
# git remote add origin https://github.com/<username>/video-tamiya.git
# git push -u origin main
```

## Struktur
```
.github/workflows/build-video.yml   # jalur otomatis di GitHub Actions
prompts/                            # paket prompt 4 klip
scripts/build_video.py              # penggabung seamless (ffmpeg)
clips/                              # taruh clip1.mp4 ... clip4.mp4 di sini
output/                             # hasil akhir (tidak di-commit)
```
