#version 330
uniform sampler2D rgb,dep,txt;
uniform vec2 spot;
uniform float span,lit;
in vec2 st;
out vec4 frag;
void main(){
    vec2 f=vec2(st.x,1.-st.y);
    vec4 art=texture(rgb,f);
    vec2 v=(st-vec2(.56,.46))*vec2(1.58,1.);
    vec3 bg=mix(vec3(.025,.079,.134),vec3(.123,.253,.317),exp(-2.84*dot(v,v)));
    bg+=vec3(.033,.051,.05)*exp(-5.*distance(st,vec2(.1,.0)));
    bg*=1.-.47*lit;
    float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;
    bg+=.007*grain;
    vec3 col=bg*(1.-art.a)+art.rgb;
    if(art.a>.01){
        float d=texture(dep,f).r;
        float ao=0.;
        vec2 s=1./vec2(textureSize(dep,0));
        vec2 a=vec2(.841,.541);
        for(int j=0;j<18;j++){
            float l=(float(j)+1.)*(.30/18.);
            float dz=28.*(d-texture(dep,f+a*vec2(.5625,1.)*l/span).r);
            ao+=smoothstep(.15,1.8,dz/l)*(1.-smoothstep(.28,.91,dz));
            a=mat2(-.737,.676,-.676,-.737)*a;
        }
        col*=1.-vec3(.53,.73,.79)*ao/18.;
    }
    float d=length((st-spot)*vec2(1.777,1.))*span;
    col+=lit*vec3(.71,.316,.097)*(exp(-2.9*d*d)+.22*exp(-.7*d*d));
    vec4 label=texture(txt,st);
    frag=vec4(mix(col,label.rgb,label.a),1.);
}
