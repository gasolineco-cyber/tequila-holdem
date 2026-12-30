import numpy as np
from PIL import Image,ImageFilter
rng=np.random.default_rng(4)
def blur(a,sx,sy):  # 端がつながるぼかし
    H,W=a.shape;fy=np.fft.fftfreq(H)[:,None];fx=np.fft.fftfreq(W)[None];return np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*np.pi**2*((fx*sx)**2+(fy*sy)**2))).real
n=lambda a:(a-a.mean())/a.std()
# ラシャ: 細かい毛羽 + 短い繊維 + ゆるいムラ
S=384;f=n(blur(rng.normal(size=(S,S)),.8,.8))*.55+n(blur(rng.normal(size=(S,S)),3.2,.7))*.4+n(blur(rng.normal(size=(S,S)),.7,3.2))*.4+n(blur(rng.normal(size=(S,S)),22,22))*.3
fib=np.zeros((S,S))
for _ in range(1500):
    x,y=rng.random(2)*S;a=rng.random()*np.pi;c=(rng.random()-.5)*.12;v=rng.choice([-1,1])*rng.uniform(.5,1.6)
    for t in range(int(rng.uniform(6,20))):
        fib[int(y)%S,int(x)%S]+=v;x+=np.cos(a);y+=np.sin(a);a+=c
f=f+blur(fib,.6,.6)*1.6
Image.fromarray(np.clip(128+n(f)*21,0,255).astype('uint8')).save('cantina/felt.jpg',quality=72)
# 木: 横に流れる木目 + 導管
W,H=1024,96;y=np.arange(H)[:,None]/H;warp=n(blur(rng.normal(size=(H,W)),120,14))*.05+n(blur(rng.normal(size=(H,W)),40,8))*.012
g=np.sin(2*np.pi*(y*5+warp*9))*.5+np.sin(2*np.pi*(y*13+warp*22))*.28+n(blur(rng.normal(size=(H,W)),46,.6))*.36+n(blur(rng.normal(size=(H,W)),150,5))*.25
p=blur((rng.random((H,W))>.9965).astype(float),9,.45);g=n(g)-n(p).clip(0)*.4;t=np.clip(.5+n(g)*.19,0,1)[...,None]
c=np.array([52,20,9])*(1-t)+np.array([158,82,36])*t
Image.fromarray(c.clip(0,255).astype('uint8')).save('cantina/wood.jpg',quality=78)
