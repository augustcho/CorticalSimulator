function inputs_jne
old=rng;clean=onCleanup(@()rng(old));
for sim=[3 7 11]
 for r=1:100
  seed=639000+sim*1000+r;rng(seed,'twister');
    N=100;on=(1:N)'*800+round(80+80*rand(N,1));bg=zeros(800,N+2);bg(1:400,2:end-1)=10*abs(randn(400,N));
    if sim==3,levels=50:5:200;elseif sim==7,levels=0:5:100;else,levels=0:3;end
    L=numel(levels);d=struct('onsets',on,'background',bg(:)','hz',8+4*rand(L,13),'phase',2*pi^2*ones(L,13),'amplitude',100*ones(L,13));
    if sim==3,d.amplitude=repmat(levels(:),1,13);end
    if sim==11
     d.hz=repmat(d.hz(1,:),4,1);d.phase=repmat(2*pi*(-pi+2*pi*rand(1,13)),4,1);
    end
  noise(r,:,:)=bg(1:400,2:101);onsets(r,:)=on;freq(r,:,:)=d.hz;phase(r,:,:)=d.phase;
 end
 save(sprintf('inputs%d.mat',sim),'noise','onsets','freq','phase','levels');clear noise onsets freq phase
end
end
