#version 330
in vec3 p,n,uv;
in float mode;
out vec3 P,N,U;
flat out int M;
uniform vec3 camR,camU,camF,center;
uniform float span;
void main(){
    P=p;N=n;U=uv;M=int(mode+.1);
    vec3 d=p-center;
    gl_Position=vec4(dot(d,camR)*1.125/span,dot(d,camU)*2./span,-dot(d,camF)/14.,1.);
}
