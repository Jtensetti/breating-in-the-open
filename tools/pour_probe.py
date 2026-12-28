"""Check the cold metal on the Old Kettle road, without starting a game.

Run with Python 3, NumPy and Mesa EGL/GLES on Linux. Only a pbuffer is
created. The strip uses a test light, constant soil and an overhead view.
For the road camera use tools/desktop/survey_camera.py --pour. Neither
test can replace a walk in the graphical client.
"""
import ctypes as c
from pathlib import Path
import re

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
EGL = c.CDLL("libEGL.so.1")
gl = c.CDLL("libGLESv2.so.2")


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def handle(fn, *args):
    fn.restype = c.c_void_p
    value = fn(*args)
    require(value, f"{fn.__name__} failed")
    return c.c_void_p(value)


def attrs(*values):
    return (c.c_int * (len(values) + 1))(*values, 0x3038)  # EGL_NONE


def init(w, h):
    # EGL_PLATFORM_SURFACELESS_MESA, ES3 pbuffer, RGBA8 without dithering.
    display = handle(EGL.eglGetPlatformDisplay, 0x31DD, None, None)
    require(EGL.eglInitialize(display, None, None), "Surfaceless EGL unavailable")
    config, count = c.c_void_p(), c.c_int()
    settings = attrs(0x3033, 1, 0x3040, 64, 0x3024, 8, 0x3023, 8, 0x3022, 8, 0x3021, 8)
    EGL.eglChooseConfig(display, settings, c.byref(config), 1, c.byref(count))
    require(count.value, "No matching EGL pbuffer configuration")
    surface = handle(EGL.eglCreatePbufferSurface, display, config, attrs(0x3057, w, 0x3056, h))
    context = handle(EGL.eglCreateContext, display, config, None, attrs(0x3098, 3))
    require(EGL.eglMakeCurrent(display, surface, surface, context), "No GLES context")
    gl.glGetString.restype = c.c_char_p
    print(gl.glGetString(0x1F01).decode(), gl.glGetString(0x1F02).decode())
    gl.glDisable(0x0BD0)
    gl.glViewport(0, 0, w, h)


def compile_shader(kind, source):
    obj = gl.glCreateShader(kind)
    code = source.encode()
    gl.glShaderSource(obj, 1, c.byref(c.c_char_p(code)), None)
    gl.glCompileShader(obj)
    ok = c.c_int()
    gl.glGetShaderiv(obj, 0x8B81, c.byref(ok))
    if not ok.value:
        msg = c.create_string_buffer(8192)
        gl.glGetShaderInfoLog(obj, 8192, None, msg)
        raise ValueError(msg.value)
    return obj


def link():
    # Keep the actual terrain equations. Provide the inputs normally
    # supplied by Godot, including its world transform and shader builtins.
    root = ROOT / "spel/skuggor"
    shader = (root / "mark.gdshader").read_text().replace("shader_type spatial;", "")
    shader = shader.replace('#include "ljus.gdshaderinc"', (root / "ljus.gdshaderinc").read_text())
    shader = re.sub(r'(uniform \w+ \w+) = .*?;', r'\1;', shader)
    prefix, vertex = shader.split("void vertex()")
    vertex, rest = vertex.split("float cold_pour", 1)
    common = """#version 300 es
precision highp float;
const float PI = 3.14159265359;
uniform vec4 strip;
uniform float height;
"""
    vs = common + prefix.replace("varying ", "out ") + """
const mat4 MODEL_MATRIX=mat4(1.);
vec3 VERTEX;
void vertex()""" + vertex + """
void main(){
    vec2 uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);
    vec2 xz=strip.xy+uv.x*strip.zw+uv.y*vec2(-strip.w,strip.z)*0.16;
    VERTEX=vec3(xz.x,height,xz.y);
    vertex();
    gl_Position=vec4(uv*2.-1.,0.,1.);
}
"""
    fs = common + prefix.replace("varying ", "in ") + """
const mat4 INV_VIEW_MATRIX=mat4(1.);
uniform vec3 CAMERA_POSITION_WORLD;
const vec4 COLOR=vec4(0.115,0.085,0.097,0.);
const float TIME=0.;
const float ATTENUATION=1.;
const vec3 NORMAL=vec3(0.,1.,0.);
const vec3 LIGHT_COLOR=vec3(1.);
const vec3 LIGHT=vec3(0.,1.,0.);
const vec3 VIEW=vec3(0.,1.,0.);
vec3 ALBEDO, EMISSION=vec3(0.), DIFFUSE_LIGHT=vec3(0.), SPECULAR_LIGHT=vec3(0.);
float SPECULAR, ROUGHNESS;
out vec4 result;
uniform int mode;
float cold_pour""" + rest + """
void main(){
    fragment();light();
    result=vec4(ALBEDO,1.-ROUGHNESS);
    if(mode==1)result=vec4(SPECULAR_LIGHT,SPECULAR);
    if(mode==2)result=vec4(EMISSION,1.);
}
"""
    obj = gl.glCreateProgram()
    gl.glAttachShader(obj, compile_shader(0x8B31, vs))
    gl.glAttachShader(obj, compile_shader(0x8B30, fs))
    gl.glLinkProgram(obj)
    ok = c.c_int()
    gl.glGetProgramiv(obj, 0x8B82, c.byref(ok))
    if not ok.value:
        msg = c.create_string_buffer(8192)
        gl.glGetProgramInfoLog(obj, 8192, None, msg)
        raise ValueError(msg.value)
    gl.glUseProgram(obj)
    return obj


def width(t):
    # Independent reference for foundry::slag, in metres.
    return 2.28 + 0.38 * np.sin(t * 31) + 0.48 * np.cos(t * 16)


def render(a, b, perp):
    w, h = 1600, 256
    init(w, h)
    obj = link()

    def uniform(name, *args):
        loc = gl.glGetUniformLocation(obj, name.encode())
        require(loc >= 0, f"Missing uniform {name}")
        getattr(gl, f"glUniform{len(args)}f")(loc, *map(c.c_float, args))

    length = np.linalg.norm(b - a)
    axis = (b - a) / length
    # Include two metres before the mould and beyond the broken bell.
    start = a - axis * 2 - perp * (length + 4) * 0.08
    uniform("strip", *start, *((length + 4) * axis))
    uniform("pour_frame", *a, *axis)

    def draw(alt=7.5, distance=0., mode=0, enabled=True):
        uniform("height", alt)
        uniform("pour_length", length if enabled else 0.)
        x, z = (a + b) / 2
        uniform("CAMERA_POSITION_WORLD", x, alt + 3 + distance, z)
        gl.glUniform1i(gl.glGetUniformLocation(obj, b"mode"), mode)
        gl.glDrawArrays(4, 0, 3)
        rgba = np.empty((h, w, 4), dtype=np.uint8)
        gl.glReadPixels(0, 0, w, h, 0x1908, 0x1401, rgba.ctypes.data_as(c.c_void_p))
        require(not gl.glGetError(), "GLES failed")
        return rgba

    x = (np.arange(w) + 0.5) * (length + 4) / w - 2
    y = (np.arange(h) + 0.5 - h / 2) * (length + 4) / w
    limit = width(x / length)
    inside = (x >= 0) & (x <= length) & (abs(y[:, None]) < limit)
    core = (x >= 0.5) & (x <= length - 0.5) & (abs(y[:, None]) < limit - 0.5)
    frame, control = draw(), draw(enabled=False)
    require(np.array_equal(frame[~inside], control[~inside]), "Spill on combustible ground")
    require(np.all(frame[:, :, 3][core] > 0), "Missing surface response inside the pour")
    require(np.array_equal(draw(mode=2), draw(mode=2, enabled=False)), "Cold metal emits light")
    require(np.any(draw(mode=1)[core, :3]), "No reflection under the test light")
    for alt, distance in ((330, 0), (-100, 0), (7.5, 120)):
        require(np.array_equal(draw(alt, distance), draw(alt, distance, enabled=False)),
                f"Unexpected response at height {alt}, offset {distance}")
    require(np.ptp(frame[:, :, 3][core]) > 0, "Uniform finish, no glass or broken edges")
    print("Unchanged outside", (~inside).sum(), "responsive interior", core.sum())


if __name__ == "__main__":
    source = (ROOT / "karna/src/varld/foundry.rs").read_text()
    sites = source.split("pub const SPILL:", 1)[1].split(" = ", 1)[1].split(";", 1)[0]
    _, mould, bell = np.array(re.findall(r"vec2\(([-.\d]+),\s*([-.\d]+)\)", sites), dtype=float)
    dx, dz = (bell - mould) / np.linalg.norm(bell - mould)
    lateral = np.array([-dz, dx])
    render(mould, bell, lateral)
