"""OpenGL rasterizer with geometry, lighting, planar reflection and film passes."""

import os

os.environ.setdefault("LP_NUM_THREADS", "2")
os.environ.setdefault("MESA_SHADER_CACHE_DISABLE", "true")
import moderngl as gl
from pathlib import Path
from geometry import *
from light import transfer
from scipy.ndimage import gaussian_filter
from PIL import Image
import time as tm


def source(p):
    return Path(__file__).with_name(p).read_text()


def uniforms(pr, **kw):
    for key, item in kw.items():
        if key not in pr:
            continue
        u = pr[key]
        if isinstance(item, np.ndarray) and item.ndim > 1:
            u.write(np.ascontiguousarray(item.T, dtype="f4").tobytes())
        elif isinstance(item, np.ndarray):
            u.value = tuple(item)
        else:
            u.value = item


def noise():
    r = np.random.default_rng(78)

    def layer(n):
        z = 0
        for j in range(n):
            p = gaussian_filter(r.normal(size=(256, 256)), 0.53 * (2**j), mode="wrap")
            z += p / p.std() * 1.21**j
        return 0.5 + 0.183 * z / z.std()

    return np.clip(
        np.stack([r.uniform(size=(256, 256)), layer(6), layer(4)], axis=2) * 255, 0, 255
    ).astype("u1")


class Clusters:
    """Draw visible regions front to back. Both passes have different frusta."""

    def __init__(self, owner, vertices, indices, ir):
        tri = indices.reshape(-1, 3)
        points = vertices[tri, :3]
        # One contiguous index range per spatial bucket.
        cells = np.floor(points.mean(axis=1) / np.array((13.0, 13.0, 10.0)))
        cells = np.clip(cells, [-4, -7, -1], [4, 7, 3])
        label = cells @ np.array([128, 6, 1])
        order = label.argsort(kind="stable")
        _, first, count = np.unique(label[order], return_index=True, return_counts=True)
        self.ranges = list(zip((3 * first).tolist(), (3 * count).tolist()))
        lo = np.minimum.reduceat(points[order].min(axis=1), first, axis=0)
        hi = np.maximum.reduceat(points[order].max(axis=1), first, axis=0)
        self.center = (lo + hi) / 2
        self.half = (hi - lo) / 2
        self.vao = owner.upload(vertices, tri[order].ravel(), ir)

    def draw(self, vp, mirror):
        planes = np.vstack((vp[3] + vp[:3], vp[3] - vp[:3]))
        dist = self.center @ planes[:, :3].T + planes[:, 3]
        select = (dist + self.half @ np.abs(planes[:, :3]).T >= -0.003).all(axis=1)
        if mirror:
            select &= self.center[:, 2] + self.half[:, 2] >= -0.02
        depth = self.center @ vp[3, :3]
        for i in np.argsort(depth):
            if select[i]:
                a, n = self.ranges[i]
                self.vao.render(first=a, vertices=n)


class Renderer:
    def __init__(self, scene, w=960, h=540, context=None):
        self.scene = scene
        self.w = w
        self.h = h
        ctx = self.ctx = context or gl.create_standalone_context(backend="egl", require=330)
        print(ctx.info["GL_RENDERER"], w, h, flush=True)
        common = "#version 330\n" + source("common.glsl")
        self.surf = ctx.program(
            vertex_shader=source("surface.vert"), fragment_shader=common + source("surface.frag")
        )
        self.quads = {}
        for name in ["liquid", "sky", "bloom", "grade"]:
            p = ctx.program(
                vertex_shader=source("frame.vert"),
                fragment_shader=(common if name in ["liquid", "sky"] else "")
                + source(name + ".frag"),
            )
            self.quads[name] = ctx.vertex_array(p, [])

        def target(size, n=1, depth=False, f="f2"):
            tt = [ctx.texture(size, 4, dtype=f) for j in range(n)]
            for t in tt:
                t.repeat_x = t.repeat_y = False
                t.filter = (gl.LINEAR, gl.LINEAR)
            return ctx.framebuffer(tt, ctx.depth_renderbuffer(size) if depth else None)

        self.main = target((w, h), 2, True)
        self.mirror = target((w // 2, h // 2), 1, True)
        self.a = target((w // 5, h // 5))
        self.b = target((w // 5, h // 5))
        self.final = target((w, h), f="f1")
        self.n = ctx.texture((256, 256), 3, noise().tobytes(), alignment=1)
        self.n.filter = gl.LINEAR, gl.LINEAR
        self.light = sun = unit(scene.sun)
        self.phases = {}
        for after in (True, False):
            v, i = scene.fixed(after)
            print(len(i) // 3, "static triangles", flush=True)
            sp = scene.span
            irradiance = transfer(v, i, sp, sun)
            self.world = Clusters(self, v, i, irradiance)
            # directional occluder depth, fixed for this solar bearing
            sh = ctx.program(
                vertex_shader="#version 330\nin vec3 xyz;uniform mat4 M;void main(){gl_Position=M*vec4(xyz,1);}",
                fragment_shader="#version 330\nvoid main(){}",
            )
            self.depth = ctx.depth_texture((3072, 3072))
            self.depth.repeat_x = self.depth.repeat_y = False
            self.depth.filter = gl.LINEAR, gl.LINEAR
            target = ctx.framebuffer(depth_attachment=self.depth)
            target.use()
            ctx.enable_only(gl.DEPTH_TEST)
            target.clear()
            smat = np.diag([1 / sp, 1 / sp, -1 / (2 * sp), 1.0]) @ view(sun * sp * 1.6, (0, 0, 0))
            smat[2, 3] -= 0.8
            self.shadow = smat
            uniforms(sh, M=smat)
            tris = i.reshape(-1, 3)
            i = tris[v[tris[:, 0], 11] != 5].ravel()
            va = ctx.vertex_array(
                sh, [(ctx.buffer(v[:, :3].copy().tobytes()), "3f", "xyz")], ctx.buffer(i.tobytes())
            )
            va.render()
            self.phases[after] = (self.world, self.depth)
        self.last = None

    def upload(self, v, i, ir):
        data = np.ascontiguousarray(np.column_stack((v, ir)), dtype="f4")
        return self.ctx.vertex_array(
            self.surf,
            [
                (
                    self.ctx.buffer(data.tobytes()),
                    "3f 3f 3f 2f 1f 4f",
                    "pos",
                    "normal",
                    "albedo",
                    "tc",
                    "material",
                    "bounce",
                )
            ],
            self.ctx.buffer(i.tobytes()),
        )

    def quad(self, name, **kwargs):
        v = self.quads[name]
        uniforms(v.program, **kwargs)
        v.render(vertices=3)

    def frame(self, t, dt=1 / 24, read=True, pose=None):
        sc = self.scene
        ctx = self.ctx
        eye, at, fov, focus, aperture, night, fade, shot = (
            pose if pose is not None else sc.camera(t)
        )
        eye = np.array(eye, dtype=float)
        V = view(eye, at)
        proj = perspective(fov, self.w / self.h)
        cam = V[:3, :3].T @ np.diag([1 / proj[0, 0], 1 / proj[1, 1], -1.0])
        pv = proj @ V
        if self.last is None or self.last[1] != shot:
            last = pv
        else:
            last = self.last[0]
        self.last = pv, shot
        after = t >= sc.change
        self.world, self.depth = self.phases[after]
        self.n.use(2)
        self.depth.use(3)
        args = dict(
            SUN=self.light,
            night=float(night),
            time=float(t),
            pixels=(self.w, self.h),
            pattern=2,
            historic=1 + int(after),
        )
        ctx.enable_only(gl.DEPTH_TEST)
        ctx.depth_func = "<="
        for mirror in (1, 0):
            fbo = self.mirror if mirror else self.main
            fbo.use()
            fbo.clear(0, 0, 0, 0)
            sign = 1 - 2 * mirror
            scale = np.diag([1.0, 1.0, float(sign), 1.0])
            data = dict(**args, eye=eye * (1, 1, sign), invCam=scale[:3, :3] @ cam)
            uniforms(self.surf, **data, VP=pv @ scale, shadowVP=self.shadow, mir=mirror, shadows=3)
            uniforms(self.surf, model=np.eye(4), lastMVP=last)
            self.world.draw(pv @ scale, mirror)
            if mirror == 0:
                self.mirror.color_attachments[0].use(4)
                self.quad("liquid", **data, mirror=4, lastVP=last)
            self.quad("sky", **data)
        ctx.enable_only(0)
        self.main.color_attachments[0].use(0)
        self.a.use()
        self.quad("bloom", source=0, extract=1, offset=(4 / self.w, 0))
        self.b.use()
        self.a.color_attachments[0].use(1)
        self.quad("bloom", source=1, extract=0, offset=(0, 4 / self.h))
        self.final.use()
        self.main.color_attachments[1].use(1)
        self.b.color_attachments[0].use(4)
        self.quad(
            "grade",
            **args,
            hdr=0,
            flow=1,
            bloom=4,
            exposure=sc.exposure(night),
            fade=float(fade),
            focus=float(focus),
            aperture=float(aperture),
            shutter=0.47,
        )
        if read:
            return Image.frombytes(
                "RGB",
                (self.w, self.h),
                self.final.read(components=3, alignment=1),
                "raw",
                "RGB",
                0,
                -1,
            )
