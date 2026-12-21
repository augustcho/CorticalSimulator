function repeat_check
base='../outputs/wc_behavior/matlab_native/';
for sim=[3 4 5 6 7 9 10 11 13]
 n=30;if ismember(sim,[4 5 6]),n=100;elseif sim==13,n=10;end
 minmargin=Inf;
 for rep=1:n
  if sim==9
   d=load(sprintf('%sduration_same_patches/native_repeat_%02d.mat',base,rep));
   levels=d.durationSamples;ix=d.onsets(:)+(1:399);
   controls=repmat(mean(any(d.motorControl(ix)>0,2)),1,6);
   for k=1:6
    y=d.motorStim(k,:);r(k,:)=det(y(ix));
   end
  else
   seed=74100+1000*sim+rep;
   if sim==7,seed=74107+rep-1;end
   rng default; rng(seed,'twister');
   levels={[],[],50:5:200,8:13,100:5:200,50:5:100,0:5:100,[],[],5:100,0:2,[],0:1};levels=levels{sim};
   N=100+100*(sim==10);t=linspace(0,2*(N+2),800*(N+2));r=nan(numel(levels),N);controls=zeros(size(levels));
   if rep==1||ismember(sim,[4 5 6 13])
    if sim~=7,d=load(sprintf('%sall_same_patches/inputs/sim%02d_rep%03d.mat',base,sim,rep));end
   end
   bg=zeros(800,N+2);
   if sim~=7
    on=(1:N)'*800+round(80+80*rand(N,1));bg(1:400,2:end-1)=10*abs(randn(400,N));bg=bg(:)';
   end
   for k=1:numel(levels)
    z=levels(k);
    if sim==7
     bg=zeros(800,N+2);on=zeros(N,1);
     for j=1:N
      on(j)=800*j+round(400*((200+200*rand)/1000));bg(1:400,j+1)=10*abs(randn(1,400));
     end
     bg=bg(:)';
    end
    if (rep==1&&sim~=7)||ismember(sim,[4 5 6 13])
      bg=d.background;on=d.onsets(:);hz=d.hz(k,:);phase=d.phase(k,:);amp=d.amplitude(k,:);
    else
      hz=8+4*rand(1,13);phase=ones(1,13)*2*pi^2;amp=100*ones(1,13);
      if sim==11,phase=2*pi*(-pi+2*pi*rand(1,13));end
      if sim==3,amp(:)=z;end
    end
    q=amp'.*(1+cos(2*pi*hz'.*t+phase'))/2;
    ix=on+(1:399);stim=bg;idx=on+(0:40-(sim==7));pulse=100;
    if sim==7||sim==10,pulse=z;elseif sim==11,pulse=80;end
    if ismember(sim,[5 6 7]),stim(idx)=stim(idx)+pulse;else,stim(idx)=pulse;end
    if sim==6,minmargin=min(minmargin,min(stim(idx),[],'all')-amp(1));end
    [v,a]=route(stim,sim,z);y=relay(v,a,q);r(k,:)=det(y(ix));
    [v,a]=route(bg,sim,z);y=relay(v,a,q);controls(k)=mean(any(y(ix)>0,2));
   end
   if sim==7&&rep==1
    save first7.mat r;ref=load([base 'simulation_7_8_native.mat']);assert(max(abs(mean(r,2,'omitnan')'/1000-ref.results.m_rts))<1e-8);assert(max(abs(mean(isfinite(r),2)'*100-ref.results.response_rate))<1e-8);
   elseif sim~=7&&(rep==1||ismember(sim,[4 5 6 13]))
    if ~isequaln(r,d.rt(:,:,1)),save debug.mat sim rep r d;error("failed");end
   end
  end
  if rep==1,rt=nan([n size(r)]);fa=zeros(n,numel(levels));end
  rt(rep,:,:)=r;fa(rep,:)=controls;clear r
 end
 fprintf('sim %d FA %g margin %g\n',sim,mean(fa,'all'),minmargin);save(sprintf('sim%d.mat',sim),'rt','fa','levels','minmargin');
end
end
function r=det(x)
[h,w]=max(x>0,[],2);r=w'*2.5;r(~h')=nan;
end
function [v,a]=route(x,sim,level)
v=zeros(size(x)); a=v;
if sim==11 && level==2
    v=shift(x,7); a=v;
elseif (sim==11 || sim==13) && level==1
    if sim==13, a=shift(x,24); else, a=shift(x,7); end
else
    v=shift(x,24);
end
end

function y=shift(x,n)
y=[zeros(1,n) x(1:end-n)];
end

function y=local(x,q)
d=x-q;
y=x./(1+exp(-d));
y(d<=0)=0;
end

function y=relay(v,a,q)
v=local(v,q(1,:));
v=local(shift(v,4),q(2,:));
v=local(shift(v,4),q(3,:));
a=local(a,q(4,:));
a=local(shift(a,4),q(5,:));
a=local(shift(a,4),q(6,:));
y=local(shift(v+a,4),q(7,:));
for n=8:12, y=local(shift(y,4),q(n,:)); end
y=local(shift(y,10),q(13,:));
end

