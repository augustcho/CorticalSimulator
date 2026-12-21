function generate(whichSim)
old=rng; restore=onCleanup(@()rng(old));
if ~isfolder('inputs'),mkdir('inputs');end
for sim=[3 7 11 4 5 6 10 13 9 1 2]
 if nargin && ~ismember(sim,whichSim),continue;end
 nr=100;if sim==10,nr=30;elseif sim==13,nr=10;elseif sim==9,nr=30;rng(74109,'twister');elseif sim<3,nr=30;end
 for r=1:nr
  if sim<3
   seed=41000+1000*sim+r;if r==1,seed=2026;end; rng(seed,'twister');
   on=zeros(398,1);noise=zeros(800,398);
   for j=1:398
    on(j)=800*j+round(400*(100+300*rand)/1000);noise(:,j)=10*abs(randn(800,1));
   end
   hz=zeros(31,1);phi=hz;
   for k=1:31
    rand(1); % constructor ID
    hz(k)=8+4*rand;phi(k)=(-pi+2*pi*rand)/hz(k);
    randperm(320000); % draws for signs, discarded for absolute output
   end
  elseif sim==9
   on=zeros(100,1);noise=zeros(800,100);
   for j=1:100
    on(j)=800*j+round(400*(.2+.2*rand));noise(:,j)=30*abs(randn(800,1));
   end
   hz=8+4*rand(1,13);phi=2*pi^2;
   % Advance through 7 networks of 13 random IDs and output sign permutations.
   for j=1:7, rand(1,13); for l=1:13,randperm(81600);end;end
  else
   fresh=ismember(sim,[3 7 11]);rng(74100+564900*fresh+1000*sim+r,'twister');
   N=100+100*(sim==10);on=800*(1:N)'+round(80+80*rand(N,1));noise=10*abs(randn(400,N));
   L=[0 0 31 6 21 11 21 0 6 96 4 0 2];m=L(sim);phi=ones(m,13)*2*pi^2;
   if fresh
    hz=8+4*rand(m,13);
    if sim==11,hz=repmat(hz(1,:),4,1);phi=repmat(2*pi*(-pi+2*pi*rand(1,13)),4,1);end
   else
    hz=zeros(m,13);
    for k=1:m
     hz(k,:)=8+4*rand(1,13);
     if sim==4,hz(k,:)=6.5+k+rand(1,13);end
     if sim==13
      phi(k,:)=2*pi*(-pi+2*pi*rand(1,13));phi(k,1:6)=2*pi*hz(k,1:6).*rand(1,6);
     end
     if r==1 && k==1,rand(1,13);for l=1:13,randperm(800*(N+2));end;end
    end
   end
  end
  save(sprintf('inputs/s%d_%d.mat',sim,r),'hz','phi','noise','on','-v6');
 end
 fprintf('generated %d\n',sim);
end
end
