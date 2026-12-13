"""Silent, interactive OpenGL viewer. The entire scene is rendered live.

Space         pause / resume animation
Left, Right   previous / next shot (reset the flying camera to the new shot)
Home          rewind
F or Tab      enter / leave free flight
Mouse         look around while flying, scroll to adjust field of view
W A S D       fly forward, left, backward, right
Q E           descend / ascend
Shift, Ctrl   faster / slower
Escape        release the camera, then exit
"""

import argparse
from bisect import bisect_right
from math import atan2, cos, hypot, radians, sin
from pathlib import Path
from time import monotonic

import numpy as np
from engine import Renderer, gl
import world


class Player:
    """Timeline and camera control, independent of the windowing backend."""

    def __init__(self, start=0.0, paused=False, fly=False):
        self.cuts = tuple(world.cuts)
        self.duration = self.cuts[-1]
        self.t = start % self.duration
        self.paused = paused
        self.free = False
        self.reset = True
        if fly:
            self.toggle()

    @property
    def shot(self):
        return bisect_right(self.cuts, self.t) - 1

    def snap(self):
        eye, target, self.fov, *_ = world.camera(self.t)
        self.eye = np.array(eye, dtype=float)
        x, y, z = np.asarray(target) - self.eye
        self.yaw = atan2(y, x)
        self.pitch = atan2(z, hypot(x, y))
        self.turn(0, 0)
        self.reset = True

    def toggle(self):
        self.free = not self.free
        if self.free:
            self.snap()
        self.reset = True

    def jump(self, offset=None):
        index = 0 if offset is None else (self.shot + offset) % (len(self.cuts) - 1)
        self.t = float(self.cuts[index])
        if self.free:
            self.snap()
        self.reset = True

    def turn(self, dx, dy):
        sensitivity = radians(self.fov) / 390.0
        self.yaw -= dx * sensitivity
        limit = radians(89.5)
        self.pitch = max(-limit, min(limit, self.pitch - dy * sensitivity))

    def zoom(self, ticks):
        self.fov = max(18.0, min(90.0, self.fov - 2 * ticks))

    def axes(self):
        c, s = cos(self.yaw), sin(self.yaw)
        cp = cos(self.pitch)
        return np.array((cp * c, cp * s, sin(self.pitch))), np.array((s, -c, 0.0))

    def advance(self, elapsed, motion=(0, 0, 0), speed=28.0):
        dt = elapsed if not self.paused else 0.0
        # Never integrate motion blur across a jump, a loop or a long stall.
        if self.t + dt >= self.duration or dt > 0.2:
            self.reset = True
        self.t = (self.t + dt) % self.duration
        if self.free:
            fwd, right = self.axes()
            a, b, c = motion
            delta = a * fwd + b * right + (0.0, 0.0, c)
            self.eye += min(0.1, elapsed) * speed * delta / max(1.0, np.linalg.norm(delta))
        return dt

    def pose(self):
        if not self.free:
            return None
        night = world.camera(self.t)[5]
        # Keep the free view sharp and visible through the movie's fades.
        return self.eye, self.eye + self.axes()[0], self.fov, 30.0, 0.0, night, 1.0, -1


class Display:
    """Present the engine's final texture, without copying pixels to the CPU."""

    def __init__(self, ctx, width):
        self.ctx = ctx
        self.width = width
        self.height = round(width * 9 / 32) * 2
        self.engine = Renderer(world, width, self.height, ctx)
        program = ctx.program(
            vertex_shader=Path(__file__).with_name("frame.vert").read_text(),
            fragment_shader="""#version 330
                in vec2 v;
                out vec4 color;
                uniform sampler2D image;
                void main() { color = texture(image, v); }
            """,
        )
        program["image"].value = 0
        self.quad = ctx.vertex_array(program, [])

    def show(self, player, dt, target, size):
        if player.reset:
            self.engine.last = None
            player.reset = False
        self.engine.frame(player.t, dt=dt, pose=player.pose(), read=False)
        # The render size is fixed. Fit it to the current window in physical pixels.
        w, h = size
        scale = min(w / self.width, h / self.height)
        rw, rh = round(scale * self.width), round(scale * self.height)
        target.use()
        self.ctx.viewport = (0, 0, w, h)
        target.clear(0, 0, 0, 1)
        self.ctx.viewport = ((w - rw) // 2, (h - rh) // 2, rw, rh)
        self.engine.final.color_attachments[0].use(0)
        self.quad.render(vertices=3)


def test():
    """Three small frames, no desktop, audio, image files or GLFW required."""
    ctx = gl.create_standalone_context(backend="egl", require=330)
    screen = ctx.simple_framebuffer((320, 180))
    display = Display(ctx, 320)
    player = Player(2.0)
    display.show(player, player.advance(0.04), screen, screen.size)
    player.paused = True
    player.jump(1)
    assert player.t == player.cuts[1] and player.advance(0.04) == 0
    display.show(player, 0, screen, screen.size)
    player.toggle()
    start = player.eye.copy()
    player.turn(72, -31)
    player.zoom(2)
    display.show(player, player.advance(0.06, (1, -1, 1)), screen, screen.size)
    assert np.linalg.norm(player.eye - start) > 0 and player.t == player.cuts[1]
    assert np.isfinite(player.pose()[1]).all()
    player.jump(-1)
    player.toggle()
    assert not player.free and player.t == 0 and player.pose() is None
    assert np.ptp(np.frombuffer(screen.read(), np.uint8)) > 0
    if ctx.error != "GL_NO_ERROR":
        raise RuntimeError("OpenGL reported an error during the test.")
    ctx.release()
    print("EGL test passed. Played, paused, changed shots and flew the camera.")


def interactive(args):
    try:
        import glfw as g
    except ImportError as err:
        raise SystemExit(
            "The window needs GLFW. Install it with python -m pip install glfw"
        ) from err
    if not g.init():
        raise SystemExit("GLFW could not open the display. Use --test for headless EGL.")
    window = None
    try:
        for key, val in (
            (g.CONTEXT_VERSION_MAJOR, 3),
            (g.CONTEXT_VERSION_MINOR, 3),
            (g.OPENGL_PROFILE, g.OPENGL_CORE_PROFILE),
            (g.OPENGL_FORWARD_COMPAT, g.TRUE),
        ):
            g.window_hint(key, val)
        window = g.create_window(
            args.width, round(args.width * 9 / 16), "Building scene…", None, None
        )
        if not window:
            raise SystemExit("An OpenGL 3.3 core context is required.")
        g.make_context_current(window)
        g.swap_interval(1)
        ctx = gl.create_context(require=330)
        display = Display(ctx, args.width)
        player = Player(args.start, args.paused, args.fly)
        last_pointer = None

        def capture():
            nonlocal last_pointer
            last_pointer = None
            g.set_input_mode(
                window, g.CURSOR, g.CURSOR_DISABLED if player.free else g.CURSOR_NORMAL
            )

        def keyboard(win, key, scancode, action, mods):
            if action != g.PRESS:
                return
            if key == g.KEY_SPACE:
                player.paused = not player.paused
                player.reset = True
            elif key == g.KEY_HOME:
                player.jump()
            elif key in (g.KEY_LEFT, g.KEY_RIGHT):
                player.jump(-1 if key == g.KEY_LEFT else 1)
            elif key == g.KEY_ESCAPE and not player.free:
                g.set_window_should_close(win, True)
            elif key in (g.KEY_F, g.KEY_TAB, g.KEY_ESCAPE):
                player.toggle()
                capture()

        def look(win, x, y):
            nonlocal last_pointer
            if player.free and last_pointer is not None:
                player.turn(x - last_pointer[0], y - last_pointer[1])
            last_pointer = (x, y)

        def scroll(win, dx, dy):
            if player.free:
                player.zoom(dy)

        def pressed(k):
            return int(g.get_key(window, k) == g.PRESS)

        g.set_key_callback(window, keyboard)
        g.set_cursor_pos_callback(window, look)
        g.set_scroll_callback(window, scroll)
        capture()
        print(__doc__)
        previous, title_at = monotonic(), 0.0
        while not g.window_should_close(window):
            if player.paused and not player.free:
                g.wait_events_timeout(0.08)
            else:
                g.poll_events()
            size = g.get_framebuffer_size(window)
            if min(size) < 1 or g.get_window_attrib(window, g.ICONIFIED):
                g.wait_events_timeout(0.12)
                previous = monotonic()
                continue
            now = monotonic()
            elapsed = 0.0 if player.reset else now - previous
            previous = now
            motion = (
                pressed(g.KEY_W) - pressed(g.KEY_S),
                pressed(g.KEY_D) - pressed(g.KEY_A),
                pressed(g.KEY_E) - pressed(g.KEY_Q),
            )
            speed = (
                100.0 if pressed(g.KEY_LEFT_SHIFT) else 6.0 if pressed(g.KEY_LEFT_CONTROL) else 28.0
            )
            dt = player.advance(elapsed, motion, speed)
            display.show(player, dt, ctx.screen, size)
            g.swap_buffers(window)
            if now >= title_at:
                title_at = now + 0.2
                mode = (
                    "Fly  WASD QE  Mouse  Esc" if player.free else "Play  Space  Left/Right  F fly"
                )
                state = "Paused  " if player.paused else ""
                g.set_window_title(
                    window,
                    f"{state}{int(player.t // 60):02d}:{int(player.t % 60):02d}"
                    f"   Shot {player.shot + 1}/{len(player.cuts) - 1}   {mode}",
                )
    finally:
        if window:
            g.destroy_window(window)
        g.terminate()


def main():
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--test", action="store_true", help="Run a three-frame EGL smoke test")
    p.add_argument("--width", type=int, default=960, help="Fixed internal render width in pixels")
    p.add_argument("--start", type=float, default=0.0, help="Start at a time in seconds")
    p.add_argument("--paused", action="store_true")
    p.add_argument("--fly", action="store_true")
    args = p.parse_args()
    if args.width < 160 or not np.isfinite(args.start):
        p.error("Width must be at least 160. Start must be a finite number.")
    if args.test:
        test()
    else:
        interactive(args)


if __name__ == "__main__":
    main()
