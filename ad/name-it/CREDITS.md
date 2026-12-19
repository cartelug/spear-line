# Credits: "Name It" (vertical ad)

Almost every picture in the film is one of the Spear Line site's own photographs, turned into a moving shot. The rest comes from [Mixkit](https://mixkit.co) under its Free licences: two clips and the music. Mixkit asks for no attribution but appreciates it, so everything is credited here. The clips and the music are not in this repository, because the licences forbid passing them on as standalone files. The finished films are in it. The sound effects are synthesised in code (`film.js` lists each one), so none of them are licensed.

All footage and stills are **illustrative**. They are not records of Spear Line staff, stock, vehicles, premises or projects, and the end card says so.

## The site's photographs, as moving shots

These are AI-generated, illustrative images from `ad/img/`. Each is upscaled ×2, given a depth map, then moved with a 2.5-D camera, so nearer things move more than distant ones. All are graded with the same look as the other films (`src/mklut.py`). In the 6–12 s section they sit behind the caller, softened like a background out of focus.

| File (`ad/img/`) | Used at (seconds) |
| --- | --- |
| `39-city-dusk.webp` | 0–6 (behind the caller), 55–60 (end) |
| `02-vehicles-suv.webp` | 6–7 ("A vehicle.") |
| `24-site-materials.webp` | 7–8 ("Materials."), 14–16 (division 01) |
| `18-market-produce.webp` | 8–9 ("Food supply.") |
| `04-logistics-truck.webp` | 9–10 ("Cargo moved.") |
| `27-property-visit.webp` | 10–11 ("A property."), 30–32 (division 05) |
| `25-track-sunrise.webp` | 11–12 ("A workout."), 26–30 (division 04) |
| `13-mobile-hero-1024.webp` | 12–14 ("One call. One line.") |
| `30-forklift-bay.webp` | 16–18 (division 01) |
| `43-dust-pickup.webp`, `44-ignition.webp` | 18–22 (division 02) |
| `37-crates-loading.webp`, `05-foodstuffs.webp` | 22–26 (division 03) |
| `14-keys-handover.webp` | 32–34 (division 05) |
| `26-rooftop-social.webp` | 34–38 (division 06) |
| `62-records-desk.webp`, `36-market-vendor.webp` | 38–42 (division 07) |
| `60-market-laugh.webp` | 45–48 (the human moment) |
| `41-dusk-loading.webp`, `40-night-haul.webp`, `46-river-crossing.webp`, `16-aerial-road.webp`, `49-port-sunset.webp`, `32-cargo-strapping.webp`, `33-road-freight.webp`, `31-van-loading.webp` | 48–52 (the drop, one beat each) |
| `63-river-sunset.webp` | 52–55 (the wordmark) |

## Footage: Mixkit Stock Video Free License

| Mixkit ID | Title | Used at (seconds) |
| --- | --- | --- |
| [28286](https://mixkit.co/free-stock-video/man-on-a-green-screen-on-a-phone-call-28286/) | Man on a green screen on a phone call | 0–12 and 55–60: keyed off the green screen, graded and placed in front of the city and the other scenes |
| [39808](https://mixkit.co/free-stock-video/man-on-a-phone-call-at-night-39808/) | Man on a phone call at night | 42–45 ("More than the next transaction.") |

Both are used at the download quality Mixkit offers for them (1920 × 1080).

## Music: Mixkit Stock Music Free License

"Savana" by Andrew Ev (Mixkit track 186, listed under [house](https://mixkit.co/free-stock-music/house/)), 120 BPM. The edit is the same as "The Call" (`src/score.py`): three passages of the track joined on bar lines (1:26–2:12, 3:10–3:18 and the last six seconds). For the first six seconds it's low-passed, as if heard down the line.

## What the licences allow

| Item | Social, web and online ads | TV and radio | Notes |
| --- | --- | --- | --- |
| Video ([Free licence](https://mixkit.co/license/#videoFree)) | Yes | Yes | Any commercial use, including broadcast. |
| Music ([Free licence](https://mixkit.co/license/#musicFree)) | Yes | **No** | Web, social media, YouTube, podcasts and online ads only. Not for TV or radio broadcast, CDs, DVDs or video games. Never register it with Content ID or any other rights-management service. |

The film can run anywhere online, including paid TikTok, Meta and YouTube ads, but **not on TV or radio** as it stands. For broadcast, re-cut it to music licensed for broadcast. If a platform raises a copyright claim on the music, Mixkit's licence says to forward the details to team@mixkit.co.

## Models used to make the moving shots

They run offline at build time. Nothing from them ships in the film except the pictures they helped make.

- [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) x2plus (Xintao Wang et al., BSD 3-Clause), as an ONNX export: upscaling.
- [Depth Anything V2 Small](https://huggingface.co/depth-anything/Depth-Anything-V2-Small) (Lihe Yang et al., Apache 2.0), as the `onnx-community/depth-anything-v2-small` export: depth maps.

## Type, brand and copy

- Wordmark: `ad/img/logo-wordmark-gold.png`, used as supplied.
- Fonts: Work Sans Bold (headlines, numbers) and Mukta Light and Regular (labels, contact lines, fine print), both under the SIL Open Font License 1.1, with their licences in `fonts/`.
- Copy comes from the site (`content/site.mjs`, `site-config.js`). The navy sheet that holds the number is drawn for the film and imitates no app.
