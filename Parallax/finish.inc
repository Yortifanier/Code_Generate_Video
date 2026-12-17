void finish(){
    for(int j=0;j<BH;j++)for(int i=0;i<BW;i++){
        V x{};
        for(int dy=0;dy<4;dy++)for(int dx=0;dx<4;dx++){
           V v=pixels[(4*j+dy)*W+4*i+dx];
           x+=v*sat(max({v.x,v.y,v.z})-.4);
        }
        bloom[j*BW+i]=x*.0625;
    }
    for(int r:{3,7}){
        for(int j=0;j<BH;j++){
            V a{};
            for(int i=-r;i<=r;i++)a+=bloom[j*BW+max(i,0)];
            for(int i=0;i<BW;i++){
                temp[j*BW+i]=a/(r*2+1.f);
                a+=bloom[j*BW+min(i+r+1,BW-1)]-bloom[j*BW+max(i-r,0)];
            }
        }
        for(int i=0;i<BW;i++){
            V a{};
            for(int j=-r;j<=r;j++)a+=temp[max(j,0)*BW+i];
            for(int j=0;j<BH;j++){
                bloom[j*BW+i]=a/(r*2+1.f);
                a+=temp[min(j+r+1,BH-1)*BW+i]-temp[max(j-r,0)*BW+i];
            }
        }
    }
    float fade=sm(0,.78,tm)*sm(44,42.8,tm);
    float flash=2.8f*bell((tm-25)*13)+.72f*bell((tm-19.96)*8)+.82f*bell((tm-41.1)*15);
    seed=tm*5000;
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){
        int idx=W*j+i;
        V p=pixels[idx];
        int bi=i>>2,bj=j>>2,off=min(BW-2,bi)+min(BH-2,bj)*BW;
        float u=(i&3)*.25f,v=(j&3)*.25f;
        p+=mix(mix(bloom[off],bloom[off+1],u),mix(bloom[off+BW],bloom[off+BW+1],u),v)*.34;
        p+=white*flash;
        float att=1-.28*sq((i-640)/640.f)-.22*sq((j-270)/270.f);
        auto tone=[att](float a){
            a=max(0.f,a*att*1.015f-.009f);
            return 255*sqrtf(sat(a*(2.51f*a+.03f)/(a*(2.43f*a+.59f)+.14f)));
        };
        float grain=(R()+R()-1)*2;
        rgb[3*idx]=clamp((tone(p.x)+grain)*fade,0.f,255.f);
        rgb[3*idx+1]=clamp((tone(p.y)+grain)*fade,0.f,255.f);
        rgb[3*idx+2]=clamp((tone(p.z)+grain+1.6f)*fade,0.f,255.f);
    }
    // Subpixel contrast clipping in display space: keeps single-pixel traces bright.
    static unsigned char line[N*3];
    copy_n(rgb,N*3,line);
    for(int j=1;j<H-1;j++)for(int i=1;i<W-1;i++){
        int k=3*(j*W+i);
        float l=line[k-2],r=line[k+4],u=line[k-W*3+1],d=line[k+W*3+1];
        float a=sm(15,92,max(abs(l-r),abs(u-d)));
        if(a<=0)continue;
        float ax=(abs(l-r)>abs(u-d))?.055f:.192f,ay=.247f-ax;
        for(int c=k;c<k+3;c++){
            float v=line[c]*(1-2*a*(ax+ay))+a*(ax*(line[c-3]+line[c+3])+ay*(line[c-W*3]+line[c+W*3]));
            rgb[c]=int(v+.5f);
        }
    }
}
int main(int argc,char**argv){
    FILE *fp=fopen("cache/mesh.bin","rb");
    if(!fp)return 2;
    for(auto &m:models)m.read(fp);
    fclose(fp);
    fp=fopen("cache/atlas.raw","rb");
    if(!fp||fread(atlas,sizeof atlas,1,fp)!=1)return 3;
    fclose(fp);
    int start=argc>1?atoi(argv[1]):0,end=argc>2?atoi(argv[2]):44*24,step=argc>3?atoi(argv[3]):1;
    if(step<1||end>44*24||end<=start||start<0)return 4;
    for(int i=start;i<end;i+=step){
        tm=i/24.f;
        fill_n(depth,N,0.f);fill_n(building,N,0);
        if(tm<25)city(); else orbit();
        finish();
        if(fwrite(rgb,1,N*3,stdout)!=N*3)return 5;
        if(i%48==0)fprintf(stderr,"%d / %d\n",i,end);
    }
}
