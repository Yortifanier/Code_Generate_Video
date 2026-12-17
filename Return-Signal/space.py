from surfaces import *
def galaxy():
    seed(21); rng=np.random.default_rng(17)
    w,h=3456,1944
    y,x=np.mgrid[-h//2:h//2,-w//2:w//2].astype('f')/w
    f=fb(w,h,440,10,.73,2)
    b=fb(w,h,650,10,.77,3)
    az=y+.32*x+.024*f-.045
    d=np.exp(-abs(az)*12)
    fog=ramp(.5+.22*b)
    lum=(d*(.5+.4*fog)*np.exp(.35*f)*ramp(1-b*.55)+.08)
    c=np.dstack([(3+lum*q+fog*p) for q,p in ((28,3),(46,5),(64,8))])
    c+=np.dstack([np.exp(-abs(az-.014)*67)*ramp(f+.18)*p for p in (60,23,6)])
    stars=np.zeros_like(c)
    for size,count in [(1,72000),(2,3500),(3,150)]:
        ij=(rng.integers(0,h,count),rng.integers(0,w,count))
        stars[ij]=rng.random((count,1))**3*np.array([157,181,215])*size**3
        if size>1: stars=blur(stars,(size*.32,size*.32,0))
    save('sky',c+stars+blur(stars,(3,3,0))*.5)
def planet():
    seed(342)
    w=h=2432
    y,x=np.mgrid[-h//2:h//2,-w//2:w//2].astype('f')/(w*.46)
    r=np.hypot(x,y)
    z=np.sqrt(ramp(1-r*r))
    f=fb(w,h,190,9,.74,2.3);g=fb(w,h,220,9,.71,1.5)
    b=fb(w,h,650,10,.78,2)
    contour=y+.18*x+.017*f-.012*g+.39*z
    m=ramp(.45+.33*g+.045*f)
    temp=36*np.sin(contour*14)+7*f+15*b
    dif=ramp(.43*x-.83*y-.414*z)**.65
    surf=np.dstack([ramp(1.22*abs(.59+b*.22))*(k+temp*coeff) for k,coeff in [(57,.9),(97,.5),(144,.3)]])
    clouds=ramp(.65*(f+.64*g+.43*b-.71))
    surf=surf*(1-.6*clouds[...,None])+np.array([185,183,177])*clouds[...,None]
    atm=np.exp(-np.abs(r-1)*85)*ramp(.72-.8*y)
    city=ramp((noise(w,h,1)+.6*g-2.9)*.92)*ramp(1-np.abs(.49+b)*2)*(1-clouds)*(1-dif)
    c=surf*dif[...,None]+np.array([5,9,16])+np.array([300,128,48])*city[...,None]+np.array([88,165,260])*(atm+.4*np.exp(-z*5)*dif)[...,None]
    save('planet',np.dstack([c,ramp(1-(r-1)*91)*255]))
def sheet():
    seed(4)
    w=h=768
    y,x=np.mgrid[-h//2:h//2,-w//2:w//2].astype('f')/(w*.5)
    for i in range(4):
        f=fb(w,h,90,8,.70);g=fb(w,h,130,9,.68)
        a=np.arctan2(y,x)
        r=np.hypot(x,y)
        t=(r+f*.079+g*.037+.026*np.cos(19*a+g))*1.48
        fire=np.exp(-abs(t-.57)*2.6)*(.83+.24*g+.12*f)
        alpha=ramp((1-t)*2.8)*ramp(1.1-1.28*r)
        save('cloud%d'%i,np.dstack([fire*326,fire**2*185,abs(fire)**3*110,alpha*246]))
if __name__=='__main__':
    galaxy();planet();sheet()
