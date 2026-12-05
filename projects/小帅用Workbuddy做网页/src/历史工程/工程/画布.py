"""纸面动画使用的仿射画布与文字缓存。"""
from functools import lru_cache
from math import cos,sin,pi
from pathlib import Path
import cv2
import numpy as np
from PIL import Image,ImageFont,ImageDraw

W,H=1280,720
INK=(97,72,64); LINE=(142,112,91); PAPER=(255,248,223); WHITE=(255,250,237)
PEACH=(239,158,112); CREAM=(255,226,175); SAGE=(150,194,162); GREEN=(78,145,124)
DEEP=(58,103,95); TEAL=(112,178,165); AQUA=(177,211,203); ROSE=(226,131,126)
HONEY=(243,191,113); LILAC=(183,170,196); BLUE=(144,180,196); CORAL=(200,114,88)
WOOD=(209,166,126); LIGHTWOOD=(235,199,153); BLUSH=(241,165,148)
FACE=(255,235,202); BLACK=(66,55,53)
def clamp(x):return max(0,min(1,x))
def smooth(x):
    u=clamp(x);return u*u*(3-2*u)
def ramp(t,a,b):return smooth((t-a)/(b-a))
def mix(a,b,v):return a+(b-a)*v
def color(a,b,k):return tuple(round(mix(x,y,k)) for x,y in zip(a,b))

@lru_cache(1024)
def glyph(s,sz,bold):
    font=ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc",sz,index=1 if bold else 0)
    bb=font.getbbox(s);im=Image.new("L",(bb[2]-bb[0]+4,bb[3]-bb[1]+4))
    ImageDraw.Draw(im).text((2-bb[0],2-bb[1]),s,font=font,fill=255)
    return np.asarray(im)

def paste(im,m,x,y,col):
    h,w=m.shape;x=int(x);y=int(y);hh,ww=im.shape[:2]
    x1=max(x,0);y1=max(y,0);x2=min(x+w,ww);y2=min(y+h,hh)
    if x1>=x2 or y1>=y2:return
    roi=im[y1:y2,x1:x2];a=m[y1-y:y2-y,x1-x:x2-x].astype(np.float32)/255
    ink=np.empty_like(roi);ink[:]=col;cv2.blendLinear(roi,ink,1-a,a,dst=roi)

class Canvas:
    def __init__(self,im,z=1,dx=0,dy=0):self.im,self.z,self.dx,self.dy=im,z,dx,dy
    def P(self,x,y):return round(x*self.z+self.dx),round(y*self.z+self.dy)
    def local(self,x,y,k=1):return Canvas(self.im,k*self.z,x*self.z+self.dx,y*self.z+self.dy)
    def poly(self,points,fill,edge=INK,pen=2.1):
        a=np.asarray([self.P(*p) for p in points],np.int32)
        if fill is not None:cv2.fillPoly(self.im,[a],fill,cv2.LINE_AA)
        if edge is not None:cv2.polylines(self.im,[a],True,edge,max(1,round(pen*self.z)),cv2.LINE_AA)
    def line(self,pts,col=INK,w=2):
        cv2.polylines(self.im,[np.asarray([self.P(*p) for p in pts],np.int32)],False,col,max(1,round(w*self.z)),cv2.LINE_AA)
    def oval(self,x,y,rx,ry,fill,edge=None,w=2.1,angle=0):
        pos=self.P(x,y);r=max(1,round(rx*self.z)),max(1,round(ry*self.z))
        if fill is not None:cv2.ellipse(self.im,pos,r,angle,0,360,fill,-1,cv2.LINE_AA)
        if edge is not None:cv2.ellipse(self.im,pos,r,angle,0,360,edge,max(1,round(w*self.z)),cv2.LINE_AA)
    def arc(self,x,y,rx,ry,a,b,col=INK,w=2):
        cv2.ellipse(self.im,self.P(x,y),(max(1,round(rx*self.z)),max(1,round(ry*self.z))),0,a,b,col,max(1,round(w*self.z)),cv2.LINE_AA)
    def rect(self,x,y,w,h,r,fill,edge=None,pen=2):
        if w<=0 or h<=0:return
        r=min(r,w/2,h/2)
        pts=[]
        for cx,cy,start in [(x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)]:
            for j in range(7):
                a=(start+j*15)*pi/180;pts.append((cx+r*cos(a),cy+r*sin(a)))
        self.poly(pts,fill,edge,pen)
    def txt(self,x,y,s,sz=20,col=INK,bold=False,left=False):
        if not s:return
        # Quantize to two-pixel steps while the virtual camera moves.
        font=max(10,min(112,round(sz*self.z/2)*2));m=glyph(s,font,bold)
        x,y=self.P(x,y);paste(self.im,m,x if left else x-m.shape[1]/2,y-m.shape[0]/2,col)

