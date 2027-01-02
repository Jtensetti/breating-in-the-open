"""Film the previous and current GLB at matched scale, plus an eye close-up."""
from screen import *
import shutil

CAST=['V115','113','212','411','111','641','721','V108']
def pairs(state,folder,base,code):
    take=Take(state,folder/'rigged'/(code+'.glb'))
    old=Actor(state,base/'rigged'/(code+'.glb'))
    record=json.loads((folder/'build.json').read_text())['models'][code]
    require(old.sha==record['prior'] and take.actor.sha==record['sha256'],code+' revisions')
    return old,take,record

def composition(old,take,phase):
    data=take.actor.view(phase)
    front=old.view(phase)
    f=take.full(data,0,480/720)
    centre=f[3].copy();centre[0]=0
    extents=front[0][:,:3]
    scale=max(f[4],np.abs(extents[:,0]).max()*1.60,np.abs(extents[:,1]-centre[1]).max()*1.04)
    return [(v,0.,1.,centre,scale) for v in (front,data)]+[take.face(data,1.,1.22)]

def record_clip(args):
    folder,base,work,code,fontdir=args
    state=init(1440,720)
    old,take,model=pairs(state,folder,base,code)
    dest=work/(code+'.mp4')
    reg=fontdir/'inter/Inter_400Regular.ttf';bold=fontdir/'inter/Inter_700Bold.ttf'
    serif=fontdir/'playfair-display/PlayfairDisplay_400Regular.ttf'
    for font in (reg,serif,bold):require(font.is_file(),'Font missing '+str(font))
    def overlay(font,size,line,x,y,colour):
        require(not any(c in str(line) for c in ":',[]%"),'Use a title without filter punctuation')
        return f"drawtext=fontfile={font}:text='{line}':fontcolor={colour}:fontsize={size}:x={x}:y={y}"
    title=model['direction']['title']
    cue=model['direction']['cue']
    fonts=[overlay(bold,21,'V E Y R   /   '+code,36,39,'0xf5c294'),
           overlay(serif,34,title,276,26,'0xfff8ef'),
           overlay(reg,21,cue,'w-text_w-36',38,'0xe5f0e9')]
    for i,header in enumerate(['PREVIOUS IDLE','CHARACTER IDLE','EXPRESSION']):
        fonts.append(overlay(bold,18,header,str(240+480*i)+'-text_w/2',847,'0x263e35'))
    layers=['pad=1440:900:0:96:0xfaeedd','drawbox=x=0:y=0:w=1440:h=96:color=0x1e3934:t=fill',
            'drawbox=x=0:y=816:w=1440:h=2:color=0xdccebc:t=fill']
    layers.extend(f'drawbox=x={i}:y=96:w=2:h=804:color=0xdccebc:t=fill' for i in [479,959])
    frames=round(30*take.actor.period)
    cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1440x720','-r','30','-i','-',
        '-vf',','.join(layers+fonts),'-an','-vcodec','libx264','-threads','2','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(dest)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(frames):
            phase=(take.blink+.5+i/frames)%1.
            proc.stdin.write(frame(state,composition(old,take,phase)).tobytes())
    finally:
        proc.stdin.close()
        require(proc.wait()==0,code+' movie')
    old.release(); take.release()
    return frames

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('previous',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--fontdir',type=Path,default=Path('/usr/share/fonts/truetype/artifacts'))
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)
        with concurrent.futures.ProcessPoolExecutor(max_workers=2,max_tasks_per_child=1) as ex:
            frames=list(ex.map(record_clip,[(args.folder,args.previous,path,c,args.fontdir) for c in CAST]))
        (path/'list').write_text(''.join(f"file '{code}.mp4'\n" for code in CAST))
        subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-f','concat','-safe','1','-i',str(path/'list'),'-c','copy',
                        '-movflags','+faststart',str(args.output)],check=True)
        print(sum(frames),'frames')
if __name__=='__main__':main()
