"""Check the master, source mix and renderer on a short, deterministic sample."""

from pathlib import Path
import subprocess as sp
import json
import wave
import numpy as np
from engine import Renderer
import world


def verify(name):
    p = Path("media") / name
    with wave.open(str(p.with_suffix(".wav")), "rb") as wav:
        assert (wav.getnframes(), wav.getframerate(), wav.getnchannels()) == (8640000, 48000, 2)
    data = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(p.with_suffix(".mp4"))]
        )
    )
    v, a = data["streams"]
    assert (v["codec_name"], v["width"], v["height"], v["r_frame_rate"], int(v["nb_frames"])) == (
        "h264",
        1280,
        720,
        "24/1",
        4320,
    )
    assert (a["codec_name"], int(a["sample_rate"]), a["channels"]) == ("aac", 48000, 2)
    for s in (v, a):
        assert abs(float(s["duration"]) - 180) < 0.001
    print("Verified master and mix:", name, flush=True)
    render = Renderer(world, 384, 216)
    for a, b in zip(world.cuts, world.cuts[1:]):
        frame = np.asarray(render.frame((a + b) / 2))
        assert np.ptp(frame) > 32 and np.std(frame) > 3, a
    assert render.ctx.error == "GL_NO_ERROR"
    print("Checked a fresh frame from each of", len(world.cuts) - 1, "shots.")


if __name__ == "__main__":
    verify("Sutro-Baths")
