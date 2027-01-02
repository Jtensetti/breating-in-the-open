"""Probe the unmodified fragment function with actual paint textures on a Mesa pbuffer."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import sys
import numpy as np
from PIL import Image


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('roster', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--root', type=Path, default=Path.cwd())
    p.add_argument('--motion', type=Path)
    args = p.parse_args()
    root = args.root
    motion = args.motion or root / 'portrait/motion'
    sys.path[:0] = [str(root / 'materials'), str(root / 'portrait/hero')]
    from build_library import load_glb
    from test_egl import init, compile_glsl, bind, setu, draw, reaction
    renderer, version = init()
    shader = Path(__file__).with_name('painted.gdshader').read_text()
    uniforms = ''.join('uniform ' + val + ';\n' for val in
                       re.findall(r'^(?:instance )?uniform (\w+ \w+)', shader, re.M))
    header = '#version 300 es\nprecision highp float;\nprecision highp sampler2D;\n'
    vertex = header + """
    out vec2 coords;
    void main() {
        coords=vec2(gl_VertexID & 1,gl_VertexID >> 1);
        gl_Position=vec4(coords*2.0-1.0,0.,1.);
    }"""
    fragment = header + uniforms + """
    in vec2 coords;
    uniform int output_plane;
    uniform float fur;
    out vec4 result;
    vec4 COLOR;
    vec2 UV;
    vec3 ALBEDO,NORMAL_MAP;
    float ROUGHNESS,METALLIC,NORMAL_MAP_DEPTH;
    """ + shader[shader.index('void fragment()'):] + """
    void main() {
        UV=coords; COLOR=vec4(.8,.7,.6,1.);
        fragment();
        result=output_plane==0 ? vec4(ALBEDO,1.) : output_plane==1 ?
               vec4(ROUGHNESS,METALLIC,NORMAL_MAP_DEPTH,1.) : vec4(NORMAL_MAP,1.);
    }"""
    program = compile_glsl(vertex, fragment)
    roster = json.loads(args.roster.read_text())
    tested = {}
    for code, record in roster['actors'].items():
        doc = None
        for slots in record['meshes'].values():
            for row in slots:
                if not row:
                    continue
                label, family, roughness, metallic, cutoff = row
                key = label + '/' + family
                if key in tested:
                    continue
                if doc is None:
                    doc, buf, digest = load_glb(motion / 'rigged' / (code + '.glb'))
                    assert digest == record['sha256']
                material, = [v for v in doc['materials'] if v['name'] == label]
                pbr = material['pbrMetallicRoughness']

                def image(index):
                    tex = doc['textures'][index]
                    view = doc['bufferViews'][doc['images'][tex['source']]['bufferView']]
                    start = view.get('byteOffset', 0)
                    data = buf[start:start + view['byteLength']]
                    return Image.open(BytesIO(data)).convert('RGBA')

                paint = image(pbr['baseColorTexture']['index'])
                atlas = 'normalTexture' in material
                bind(program, 'pigment', paint, 0, True)
                bind(program, 'surface_orm', image(pbr['metallicRoughnessTexture']['index']) if atlas else paint, 1)
                bind(program, 'surface_normal', image(material['normalTexture']['index']) if atlas else paint, 2)
                profile = roster['profiles'][family]
                setu(program, 'response', *reaction(profile))
                setu(program, 'dry', roughness, metallic, cutoff, material.get('normalTexture', {}).get('scale', 0.))
                setu(program, 'rust', float(profile['corrosion_affinity']))
                setu(program, 'fur', 1.)

                def sample(wet=0., frozen=0., snow=0., char=0., dirt=0., rust=0.):
                    setu(program, 'paint_weather', wet, frozen, snow, char)
                    setu(program, 'paint_wear', dirt, rust)
                    return np.stack([draw(program, k) for k in range(3)])

                dry = sample()
                wet = sample(1.)
                snow = sample(1., 1., .8)
                wear = sample(0., 0., 0., .7, .35, .9)
                visible = dry[0, :, :, 3] > 0
                assert visible.any() and all(np.array_equal(dry[..., 3], img[..., 3]) for img in (wet, snow, wear))
                assert np.array_equal(dry, sample())
                assert np.array_equal(dry[2], wet[2])
                assert wet[0, :, :, :3].sum() <= dry[0, :, :, :3].sum()
                assert np.any(wet[:2] != dry[:2]) and np.any(snow != wet) and np.any(wear != dry)
                if atlas:
                    assert np.ptp(dry[1, :, :, 0]) > 50 and np.ptp(dry[2, :, :, 0]) > 5
                    setu(program, 'fur', 0.)
                    assert np.array_equal(dry, sample(1., 1., 1., 1., 1., 1.))
                else:
                    assert abs(float(dry[1, :, :, 0][visible].mean()) - 255*roughness) <= 1
                    assert abs(float(dry[1, :, :, 1][visible].mean()) - 255*metallic) <= 1
                tested[key] = dict(sample=code, covered_pixels=int(visible.sum()), cutout=cutoff,
                                   dry_rgb=int(dry[0, :, :, :3].sum()), wet_rgb=int(wet[0, :, :, :3].sum()))
    assert len(tested) == 25
    report = dict(renderer=renderer, version=version, shader_sha256=hashlib.sha256(shader.encode()).hexdigest(),
                  scope='96x96 texture swatches, GLES fixture declarations and neutral test color. No Godot rendering, lighting, mesh UV or hardware timing.',
                  cases=tested)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(renderer, len(tested), 'paint families and atlas combinations passed')


if __name__ == '__main__':
    main()
