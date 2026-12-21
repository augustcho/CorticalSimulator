function phasecheck
% Independent reconstruction. No original model functions or saved phase labels.
[b,a]=butter(4,[.04 .06]); edges=linspace(-pi,pi,21);
ref=load('../single.mat'); errors=nan(30,2); amp=nan(30,31); ph=nan(30,20);
for sim=[1 2 5 6]
 if sim<3,n=320000;first=1;last=30;else,n=81600;first=1;last=100;end
 t=linspace(0,n/400,n);
 if sim>2,deg=zeros(100,21-10*(sim==6),100);end
 for r=first:last
  d=load(sprintf('inputs/s%d_%d.mat',sim,r));
  if sim<3
   idx=d.on+(0:40);ix=idx(:)'; x=100*ones(size(ix));
   if sim==2
    u=[zeros(800,1) d.noise zeros(800,1)];x=x+u(ix);
   end
   sums=zeros(20,1);cnt=sums; sq=sums;
   for k=1:31
    inhib=(45+5*k)*(1+cos(2*pi*d.hz(k)*(t+d.phi(k))))/2;
    diff=x-inhib(ix); y=x.*(diff>0)./(1+exp(-diff));
    if sim==1,amp(r,k)=mean(y);if r==1,asd(k)=std(y);end;else
     phase=angle(hilbert(filtfilt(b,a,inhib-1)));
     id=discretize(phase(ix),edges);
     sq=sq+accumarray(id(:),y(:).^2,[20 1]);sums=sums+accumarray(id(:),y(:),[20 1]);cnt=cnt+accumarray(id(:),1,[20 1]);
    end
   end
   if sim==1,errors(r,1)=max(abs(amp(r,:)-ref.amplitude(r,:)));
   else,if r==1,psd=sqrt((sq-sums.^2./cnt)./(cnt-1));pnum=cnt;end;ph(r,:)=(sums./cnt)';errors(r,2)=max(abs(ph(r,:)-ref.phase(r,:)));end
  else
   for k=1:size(d.hz,1)
    q=(95-50*(sim==6)+5*k)*(1+cos(2*pi*d.hz(k,1)*t+d.phi(k,1)))/2;
    phase=angle(hilbert(filtfilt(b,a,q-1)));deg(r,k,:)=phase(d.on)*180/pi;
   end
  end
  if r==first || mod(r,10)==0,fprintf('completed %d run %d\n',sim,r);end
 end
 if sim>2,save(sprintf('deg%d.mat',sim),'deg');elseif sim==2,save('singlecheck.mat','amp','ph','errors','asd','psd','pnum');end
end
end
