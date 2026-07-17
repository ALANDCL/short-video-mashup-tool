"""
Preview assemble endpoint — fast ffmpeg concatenation of timeline segments
into a single preview video for the step-3 playback panel.
"""

import os
import hashlib
import logging
import subprocess
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.video_service import _ffmpeg
from config import TEMP_DIR

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/preview", tags=["preview"])


class AssembleRequest(BaseModel):
    timeline: list[dict]  # [{video_path, start_time, duration}, ...]
    width: int = 1080
    height: int = 1920


@router.post("/assemble")
async def api_assemble_preview(req: AssembleRequest):
    """Concatenate timeline segments into a single preview mp4 (video only).

    Uses cache: a hash of the timeline determines the output filename so
    identical timelines reuse the same preview file.
    """
    if not req.timeline:
        raise HTTPException(400, "No timeline segments provided")

    # Build a cache key from the timeline (include width/height so switching
    # aspect ratio / resolution invalidates the cached preview).
    key_str = "|".join(
        f"{s.get('video_path','')}:{s.get('start_time',0):.3f}:{s.get('duration',0):.3f}"
        for s in req.timeline
    ) + f"|{req.width}x{req.height}"
    cache_id = hashlib.md5(key_str.encode()).hexdigest()[:12]
    out_dir = TEMP_DIR / "previews"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"prev_{cache_id}.mp4"

    if out_path.exists():
        # Already cached
        return {"code": 0, "data": {"path": str(out_path), "cached": True}, "message": "ok"}

    # Trim each segment and write a concat list
    trimmed = []
    concat_lines = []
    for i, seg in enumerate(req.timeline):
        vp = seg.get("video_path", "")
        if not vp or not os.path.exists(vp):
            continue
        start = float(seg.get("start_time", 0))
        dur = float(seg.get("duration", 3))
        trim_path = str(out_dir / f"_trim_{cache_id}_{i:03d}.mp4")
        r = subprocess.run([
            _ffmpeg(), "-ss", str(start), "-t", str(dur),
            "-i", vp,
            "-vf", f"scale={req.width}:{req.height}:force_original_aspect_ratio=increase,"
                   f"crop={req.width}:{req.height},setsar=1",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
            "-pix_fmt", "yuv420p", "-an",
            "-y", trim_path,
        ], capture_output=True, timeout=60)
        if r.returncode != 0:
            logger.warning(f"Preview trim failed seg {i}: {r.stderr[-200:]}")
            continue
        trimmed.append(trim_path)
        concat_lines.append(f"file '{trim_path}'")

    if not trimmed:
        raise HTTPException(500, "All segment trims failed")

    concat_file = str(out_dir / f"_cl_{cache_id}.txt")
    with open(concat_file, "w") as f:
        f.write("\n".join(concat_lines) + "\n")

    subprocess.run([
        _ffmpeg(), "-f", "concat", "-safe", "0", "-i", concat_file,
        "-c:v", "libx264", "-crf", "28", "-an",
        "-y", str(out_path),
    ], capture_output=True, timeout=120, check=True)

    # Clean up temp files
    for t in trimmed:
        try:
            os.unlink(t)
        except OSError:
            pass

    return {"code": 0, "data": {"path": str(out_path), "cached": False}, "message": "ok"}
