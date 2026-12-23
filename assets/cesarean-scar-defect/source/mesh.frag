#version 330
uniform sampler2D tex;
uniform float lit;
uniform vec3 camF,camU,camR;
uniform vec4 burn;
in vec3 P,N,U;
flat in int M;
out vec4 col;
float sat(float v){return clamp(v,0.,1.);}
float bell(float v,float d){return exp(-v*v/(d*d));}
float stripe(float v,float c,float d,float e){return 1.-smoothstep(d,d+e,abs(v-c));}
vec3 steel(vec3 n,float rough){
    vec3 rr=reflect(-camF,n);
    vec3 r=vec3(dot(rr,camR),dot(rr,camU),dot(rr,camF));
    float h=r.y-.23*r.x;
    vec3 env=mix(vec3(.10,.17,.25),vec3(.64,.74,.83),.5+.46*h);
    env+=vec3(.84,.89,.92)*stripe(h,.72,.07,.075+rough);
    env+=vec3(.55,.60,.68)*stripe(h,-.59,.13,.07+rough);
    env+=vec3(.48,.46,.39)*stripe(r.z,.92,.025,.03+rough);
    env*=1.-.79*stripe(h,.18,.06,.1+rough);
    env+=vec3(.40,.24,.18)*stripe(r.x,.84,.12,.15)*sat(-r.y+.2);
    return env*.90+.055;
}
void main(){
    vec3 n=normalize(N);
    if(dot(n,camF)<0.)n=-n;
    vec3 L=normalize(vec3(-.52,.78,.65)), H=normalize(L+camF);
    float facing=sat(dot(n,camF));
    vec3 base=vec3(1.,.62,.56);
    float shade=1.,spec=.13,gloss=46.,rim=.16;
    float t=U.x,y=U.y,z=U.z;
    vec2 pos=P.xy+vec2(.66,-.26)*P.z;
    vec4 a=texture(tex,pos*.52);
    vec4 b=texture(tex,pos*.96+vec2(.21,.02));
    vec4 c=texture(tex,pos*.24);
    float grain=(a.r-.5)*.55+(b.r-.5)*.36+(b.a-.5)*.33;
    vec3 texcolor=vec3(.19,.27,.26)*grain;
    float stria=0.;
    if(M==1||M==2||M==3||M==4){
        // Dissected myometrium, endometrium and external serosa.
        float bend=(c.b-.5)*.11+(a.r-.5)*.014;
        vec2 v=vec2(t*.9+bend+.014*sin(y*6.+t*11.),y*.22);
        vec4 f=texture(tex,v);vec4 g=texture(tex,v*1.73+vec2(.36,.12));
        stria=(f.g-.5)+.48*(g.g-.5);
        float m=t+bend*.23+.006*(b.r-.5);
        float lining=smoothstep(.802,.823,m);
        float skin=1.-smoothstep(.016,.045,m);
        base=mix(vec3(.89,.385,.40),vec3(1.,.64,.59),.35+.28*c.b+.13*f.b);
        base+=vec3(.084,.148,.138)*stria;
        base-=vec3(.13,.165,.143)*bell(m-.34,.15)*(.48+.43*c.b);
        base-=vec3(.13,.19,.19)*bell(m-.79,.023);
        base-=vec3(.065,.12,.115)*bell(m-.08,.018);
        base=mix(base,vec3(1.,.762,.654)+vec3(.09,.18,.16)*stria,lining);
        base=mix(base,vec3(1.,.79,.719),skin);
        base=mix(base,vec3(.74,.26,.30),smoothstep(.943,.993,m)*.86);
        base*=1.-.13*bell(m-.114,.024)*smoothstep(.65,.71,f.b);
        float vessels=pow(sat(1.-abs(f.b-.43)*24.),2.)*smoothstep(.53,.72,c.r);
        base-=vec3(.11,.19,.13)*vessels;
        if(M==2){
            base=vec3(.94,.50,.48)+vec3(.12,.19,.16)*(a.b-.5);
            base+=vec3(.065,.125,.111)*stria;
            float vv=bell(c.b-.49,.017)*smoothstep(.35,.68,a.b);
            base-=vec3(.07,.19,.13)*vv;
            spec=.24;gloss=59.;rim=.25;
            shade*=1.-.11*smoothstep(.68,1.,abs(z));
        }else if(M==3){
            base=mix(vec3(.6,.162,.19),vec3(.91,.46,.43),.44+.20*cos(36.*y+3.*a.b)+.22*stria);
            shade*=.98-.48*smoothstep(.00,.61,-P.z);
            spec=.14;gloss=63.;
        }else if(M==4){
            base=vec3(.88,.395,.37)+.17*stria;
            shade*=.91-.35*smoothstep(0.,.85,-P.z);
        }else{
            shade*=1.-.07*lining;
            spec=.083;gloss=29.;
        }
        if(z>1.5){
            vec3 scar=vec3(.61,.126,.185)+vec3(.16,.128,.12)*stria+vec3(.10,.08,.073)*grain;
            scar=mix(scar,vec3(.34,.046,.093),smoothstep(.76,.99,t));
            scar+=vec3(.21,.132,.102)*bell(t-.05,.038);
            base=mix(base,scar,smoothstep(1.5,2.,z)*(1.-.86*smoothstep(.257,.473,abs(y)+.033*grain)));
        }
    }else if(M==5){
        base=mix(vec3(.9,.466,.32),vec3(.99,.813,.548),.6+.4*a.b);
        base+=.11*(texture(tex,vec2(t*.42+grain*.043,y*.3)).g-.5);
        base+=vec3(.06,.073,.121)*(1.-smoothstep(.05,.29,t));
        base-=vec3(.15,.19,.21)*bell(t-.78,.079);
        spec=.14;
    }else if(M==6){
        base=vec3(.98,.813,.529)+.075*(a.b-.5);
        spec=.21;
    }else if(M==7){
        base=mix(vec3(.99,.797,.418),vec3(1.,.942,.66),t);
        texcolor*=.08;shade=.975+.05*sin(3.*P.x);
        spec=.36;gloss=93.;rim=.39;
    }else if(M==8){
        base=vec3(1.,.687,.663)+vec3(.08,.21,.18)*(a.b-.5);
        base+=.12*(texture(tex,vec2(t*.61+grain*.013,y*.4)).g-.5);
        spec=.26;gloss=79.;
    }else if(M==9){
        base=mix(vec3(.55,.218,.249),vec3(.944,.532,.502),t);
        spec=.09;
    }else if(M>=10&&M<=14){
        vec3 r=steel(n,M==10?.034:.1);
        if(M==11)r=r*vec3(.25,.30,.36)+.025;
        if(M==12)r=r*vec3(.27,.73,.86);
        if(M==13)r=r*vec3(1.,.732,.35);
        if(M==14)r=r*vec3(.045,.12,.2)+vec3(.01,.06,.1);
        r+=.032*grain;
        r+=vec3(.8,.42,.11)*burn.w*exp(-14.*distance(P,burn.xyz));
        col=vec4(r*(1.-lit*.38),1.);return;
    }else if(M==15){
        base=vec3(.057,.19,.385);
        spec=.42;gloss=38.;rim=.18;texcolor*=.23;
    }else if(M==16){
        base=vec3(.06,.44,.44);
        spec=.33;gloss=38.;texcolor*=.21;
    }else if(M==17){
        base=vec3(.54,.835,.923)+.21*(a.b-.5);
        spec=.64;gloss=70.;texcolor*=.21;
    }else if(M==18){
        base=mix(vec3(.99,.703,.605),vec3(.59,.873,.923),.60+.17*c.b);
        spec=.44;rim=.38;gloss=35.;
        texcolor*=.32;
    }else if(M==19){
        col=vec4(1.,.992,.86,1.);return;
    }else if(M==20){
        base=vec3(.87,.318,.35);spec=.28;
    }else if(M==21){
        base=vec3(.41,.197,.238);spec=.08;
    }else if(M==22){
        base=vec3(.89,.41,.34);spec=.18;
    }
    base+=texcolor;
    n=normalize(n+vec3(a.a-.5,b.a-.5,0)*.093+vec3(.055*stria,-.035*grain,0));
    float ndl=dot(n,L);
    vec3 diff=vec3(.715,.606,.62)+vec3(.34,.43,.42)*ndl;
    diff+=vec3(.075,.084,.1)*dot(n,vec3(.89,.19,.36));
    diff+=vec3(.075,.073,.045);
    vec3 color=base*diff*shade;
    color+=vec3(1.,.937,.878)*spec*(.67+grain)*pow(sat(dot(n,H)),gloss);
    color+=vec3(.662,.80,1.)*rim*pow(1.-facing,2.5);
    color+=vec3(.78,.87,.99)*.44*pow(sat(dot(n,normalize(vec3(.9,.53,-.6)))),6.);
    color+=vec3(.21,.17,.13)*pow(sat(dot(n,normalize(vec3(.38,.05,1.)))),23.)*spec;
    float d=length((P-vec3(.54,0.,-.03))*vec3(.61,1.13,1.));
    color=mix(color,color*.48+vec3(1.37,.56,.185)*exp(-2.3*d*d)+vec3(.63,.74,.62)*exp(-8.5*d*d),lit);
    color+=vec3(1.2,.7,.16)*burn.w*exp(-5.*distance(P,burn.xyz));
    col=vec4(color,1.);
}
