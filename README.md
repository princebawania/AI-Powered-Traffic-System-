# AI-Powered Traffic Signal System

An adaptive traffic-signal controller that "watches" real intersection video, detects and
tracks vehicles with **YOLOv8**, and decides which direction gets a green light using a
**Max-Pressure control** policy — instead of a fixed timer. It renders a live dashboard showing
per-approach queues, computed pressures, and the signal's decisions in real time.

---

## What it does

Given a CCTV/drone clip of a 4-way intersection, the system:

1. **Detects vehicles** (cars, buses, trucks, motorbikes, bicycles) frame-by-frame with YOLOv8.
2. **Tracks** each vehicle with a lightweight multi-object tracker (IDs, velocity, motion trails).
3. **Counts queues** on each of the four approaches (N / S / E / W) using region-of-interest (ROI) polygons, plus a **center box** to catch intersection spillback.
4. **Chooses the signal phase** (NS-green or EW-green) every decision epoch by the **Max-Pressure** rule — serve whichever axis has the higher traffic "pressure".
5. **Renders an annotated video** with a side dashboard (phase badge, queue counts, pressure bars, and a live queue sparkline).

---

## How it works — Max-Pressure control

Instead of fixed green times, the controller picks the phase that relieves the most congestion:

```
Pressure(NS) = (queue_N + queue_S) - alpha * spillback
Pressure(EW) = (queue_E + queue_W) - alpha * spillback
phase = argmax( Pressure(NS), Pressure(EW) )
```

with real-world safety constraints layered on top:

- **Min / max green** — a phase must hold green for `min_green` seconds and flips by `max_green` to prevent starvation.
- **Clearance (all-red) interval** — inserted between phase switches for safety.
- **Spillback guard** — if the intersection center is jammed (`center_load >= spill_limit`), pressure is discounted so the controller doesn't feed a blocked box.
- **Emergency preemption** (optional) — force a chosen axis green for an emergency vehicle window.

The tracker is a greedy nearest-neighbour matcher (with a velocity filter and motion trails) — light enough to run alongside detection on a demo clip.

---

## Tech stack

Python · Ultralytics **YOLOv8** · **OpenCV** · NumPy

## Project structure

```
AI-Powered-Traffic-System/
├── main.py          # full system: detection + tracking + Max-Pressure controller + dashboard video
├── difference.py    # minimal YOLOv8 vehicle-detection & counting demo (baseline)
└── README.md
```

## Setup

```bash
pip install ultralytics opencv-python numpy
# YOLOv8 nano weights (yolov8n.pt) download automatically on first run
```

## Usage

```bash
# full adaptive controller -> writes an annotated output video
python main.py --video "intersection.mp4" --out out_decision.mp4

# quick detection/counting demo
python difference.py
```

Useful `main.py` flags:

| Flag | Meaning | Default |
|------|---------|---------|
| `--video` | input intersection clip | — |
| `--out` | annotated output video | out_1decision.mp4 |
| `--roi` | optional JSON of N/S/E/W (+CENTER) ROIs; auto-generated if omitted | auto |
| `--model` | YOLO weights | yolov8n.pt |
| `--min_green` / `--max_green` | green-time bounds (s) | 4 / 18 |
| `--clearance` | all-red interval (s) | 2 |
| `--spill_limit` | center load that triggers spillback guard | 14 |
| `--emergency_at` / `--emergency_for` / `--emergency_dir` | emergency preemption window | off |

By default the four approaches are auto-generated as triangular ROIs from the frame; pass a
`--roi` JSON to hand-tune them for a specific camera angle.

## Limitations & future work

- This is a **working prototype/demo**, not a validated deployment. It has not yet been benchmarked against a fixed-time controller.
- **Next step:** run the same clips through a fixed-timing baseline and quantify the improvement (average queue length / wait time / throughput) — the natural way to prove the adaptive policy's value.
- The tracker is a simple greedy matcher; a stronger tracker (e.g. ByteTrack/DeepSORT) would improve ID stability in dense traffic.
- Queue counts use per-frame centroids inside ROIs; camera calibration would make counts more robust to perspective.
