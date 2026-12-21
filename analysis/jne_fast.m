function jne_fast
old=path;clean=onCleanup(@()path(old));
src=getenv('CS_MODEL_ROOT');
addpath(fullfile(src,'classes'),fullfile(src,'functions'));
cfg=config_bimodal();p=cfg.parameters;
base='../wc_behavior/matlab_native/';
for sim=[3 7 9 13 4 6 5 10]
 if exist(sprintf('task%d.mat',sim),'file'),continue;end
 n=100;if sim==9,n=30;elseif sim==13,n=10;elseif sim==10,n=1;end
 for r=1:n
  seed=639000+sim*1000+r;rng(seed,'twister');
  if sim==9
    d=load(sprintf('%sduration_same_patches/native_repeat_%02d.mat',base,r));
    levels=d.durationSamples*2.5;
    d.hz=repmat(d.hz(:)',6,1);d.phase=d.phi*ones(6,13);d.amplitude=100*ones(6,13);
  elseif ismember(sim,[3 7 11])
    N=100;on=(1:N)'*800+round(80+80*rand(N,1));bg=zeros(800,N+2);bg(1:400,2:end-1)=10*abs(randn(400,N));
    if sim==3,levels=50:5:200;elseif sim==7,levels=0:5:100;else,levels=0:3;end
    L=numel(levels);d=struct('onsets',on,'background',bg(:)','hz',8+4*rand(L,13),'phase',2*pi^2*ones(L,13),'amplitude',100*ones(L,13));
    if sim==3,d.amplitude=repmat(levels(:),1,13);end
    if sim==11
     d.hz=repmat(d.hz(1,:),4,1);d.phase=repmat(2*pi*(-pi+2*pi*rand(1,13)),4,1);
    end
  else
    d=load(sprintf('%sall_same_patches/inputs/sim%02d_rep%03d.mat',base,sim,r));levels=d.levels;
  end
  on=d.onsets(:);bg=d.background(:)';t=linspace(0,numel(bg)/400,numel(bg));idx=on+(1:399);
  if r==1,rt=nan(n,numel(levels),numel(on));control=rt;end
  X=[];Q=[];IX=[];
  for k=1:numel(levels)
    q=d.amplitude(k,:)'.*(1+cos(2*pi*d.hz(k,:)'.*t+d.phase(k,:)'))/2;
    pulse=100;len=41;
    if sim==7||sim==10,pulse=levels(k);end
    if sim==7,len=40;end
    if sim==9,len=d.durationSamples(k);end
    if sim==11,pulse=80;end
    stim=bg;ii=on+(0:len-1);
    if ismember(sim,[5 6 7]),stim(ii)=stim(ii)+pulse;else,stim(ii)=pulse;end
    a=0;v=24;
    if sim==11
      if k==2,v=0;end
      if k>=2,a=7;end
      if k==3,v=7;end
    elseif sim==13&&k==2,v=0;a=24;end
    % Only unisensory routes here. No temporal memory. A gate can only reduce magnitude.
    % Eliminate events provably blocked at some gate, pack remaining events
    % with exactly their original inhibition per node and restore time after compute.
    nodes=[1:3 7:13];if a,nodes(1:3)=4:6;end
    delay=max(v,a)+[0:4:32 42];ix=unique(idx(:))';source=ix-delay(end);
    xx=bg(source);if ismember(sim,[3 7]),xx=[xx;stim(source)];end
    qual=max(xx,[],1);
    for u=1:10
     keep=qual>q(nodes(u),source+delay(u));
     qual=qual(keep);source=source(keep);xx=xx(:,keep);ix=ix(keep);
    end
    [row,col]=find(xx>0);col=col(:)';row=row(:)';
    X=[X reshape(xx(sub2ind(size(xx),row,col)),1,[])];
    IX=[IX reshape(ix(col),1,[])+numel(bg)*(2*(k-1)+row-1)];
    qq=zeros(10,numel(col));
    for u=1:10,if ~isempty(col),qq(u,:)=q(nodes(u),source(col)+delay(u));end;end
    Q=[Q qq];
    if r==1 && k==1
      fullCtrl=net(bg,q,v,a,p);
      if ismember(sim,[3 7]),fullTest=net(stim,q,v,a,p);
      elseif sim~=9,assert(isequaln(first(net(stim,q,v,a,p),idx),d.rt(k,:,1)));end
    end
  end
  K=numel(X);M=2*ceil((K+70)/2);xx=zeros(1,M);xx(1:K)=X;qq=zeros(13,M);

  nodes=[1:3 7:13];
  for u=1:10,qq(nodes(u),(1:K)+delay(u))=Q(u,:);end
  yy=net(xx,qq,24,0,p);
  allout=zeros(numel(bg),2*numel(levels));allout(IX)=yy((1:K)+66);
  for k=1:numel(levels)
    z=allout(:,2*k-1)';
    if r==1 && k==1,assert(max(abs(z(idx)-fullCtrl(idx)),[],'all')<1e-7);end
    if sim==9
     y=d.motorStim(k,:);assert(max(abs(z(idx)-d.motorControl(idx)),[],'all')<1e-7);
    elseif ismember(sim,[4 5 6 10 13])
     rt(r,k,:)=d.rt(k,:,1);
    else
     y=allout(:,2*k)';
     if r==1 && k==1,assert(max(abs(y(idx)-fullTest(idx)),[],'all')<1e-7);end
    end
    if ismember(sim,[3 7 9]),rt(r,k,:)=first(y,idx);end
    control(r,k,:)=first(z,idx);
  end
  if mod(r,2)==0||r==n,fprintf('sim %d %d/%d\n',sim,r,n);writelines(sprintf('%d %d/%d',sim,r,n),'progress.txt');end
 end
 save(sprintf('task%d.mat',sim),'rt','control','levels','sim','n');
end
end
function y=first(x,idx)
[h,w]=max(x(idx)>0,[],2);y=w'*2.5;y(~h')=nan;
end
function y=net(x,q,v,a,p)
for j=1:13,c{j}=cortex();c{j}.osc=q(j,:);p.IDs(j)=c{j}.ID;end
for j=[1 2 4 5 7:11],c{j}.insertAfter(c{j+1},10);end
c{3}.insertAfter(c{7},10);c{6}.insertAfter(c{7},10);c{12}.insertAfter(c{13},25);
c{1}.excitatory_input=zeros(size(x));c{4}.excitatory_input=zeros(size(x));
if v,c{1}.excitatory_input=[zeros(1,v) x(1:end-v)];end
if a,c{4}.excitatory_input=[zeros(1,a) x(1:end-a)];end
c{13}.compute(p);y=abs(c{13}.bba);
for j=1:13
 c{j}.Next=cortex.empty;c{j}.Prev=cortex.empty;
 c{j}.Next_edge=axonal_edge.empty;c{j}.Prev_edge=axonal_edge.empty;
 delete(c{j});
end
end
