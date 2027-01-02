# 옛말 편 끝 화면 아래쪽 글을 구독(팔로우) 안내로 바꾸고 안내 한마디를 얹는다. 길이는 그대로 둔다.
# 사용: python3 endfix.py 들어온.mp4 나갈.mp4 구독|팔로우 [check]
import sys, subprocess, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
NB='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; NM='/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc'
BG=(13,15,22); GO=(244,200,112)
def F(p,s): return ImageFont.truetype(p,s,index=1)
def card(kind):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    a='살다가 막힐 때 꺼내 볼 글'; b='매일 올려요, 구독해 두세요' if kind=='구독' else '꾸준히 올려요, 팔로우해 두세요'
    d.text((540,1346),a,font=F(NM,52),fill=(255,255,255,255),anchor='mm')
    f=F(NB,50); w=d.textlength(b,font=f); d.rounded_rectangle((540-w/2-46,1398,540+w/2+46,1486),44,fill=GO+(255,)); d.text((540,1441),b,font=f,fill=(30,24,16,255),anchor='mm'); return im
if __name__=='__main__':
    src,out,kind=sys.argv[1:4]; dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src],capture_output=True,text=True).stdout); E=4.8; T0=round(dur-E,3)
    cover=Image.new('RGB',(1080,1920-1306),BG); cover.save('t_cover.png'); card(kind).save(f't_card_{kind}.png')
    v='v_sub2.wav' if kind=='구독' else 'v_fol2.wav'; vd=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v],capture_output=True,text=True).stdout)
    vs=T0+max(.06,(E-vd)/2); ve=vs+vd
    fc=(f"[1:v]format=rgba[c];[2:v]format=rgba,fade=t=in:st={T0+.72}:d=0.25:alpha=1[k];[0:v][c]overlay=0:1306:enable='gte(t,{T0+.62})'[a];[a][k]overlay=0:0:enable='gte(t,{T0+.7})',format=yuv420p[v];"
        f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume='1-0.66*clip((t-{vs-.2})/0.2,0,1)*clip(({ve+.25}-t)/0.25,0,1)':eval=frame[m];[3:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(vs*1000)}:all=1[s];[m][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.79:level=false[o]")
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-loop','1','-t',str(dur),'-framerate','30','-i','t_cover.png','-loop','1','-t',str(dur),'-framerate','30','-i',f't_card_{kind}.png','-i',v,'-filter_complex',fc,'-map','[v]','-map','[o]','-c:v','libx264','-preset','medium','-crf','19','-r','30','-c:a','aac','-b:a','192k','-map_metadata','-1','-movflags','+faststart','-t',str(dur),out],check=True); print(out,round(dur,2),'말',round(vs,2),round(ve,2))
