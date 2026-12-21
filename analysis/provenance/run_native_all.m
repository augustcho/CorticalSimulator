function run_native_all()
% MATLAB reference for the shared-input, shared-readout benchmark.
folder=fileparts(mfilename('fullpath'));
source=getenv('CS_MODEL_ROOT');
oldPath=path;
restore=onCleanup(@() path(oldPath)); %#ok<NASGU>
addpath(fullfile(source,'classes'),fullfile(source,'functions'));
families={3,50:5:200,1;4,8:13,100;5,100:5:200,100;6,50:5:100,100; ...
          7,0:5:100,1;9,[1 4 8 12 16 19],30;10,5:100,1;11,0:2,1;13,0:1,10};
threshold=100*.05/0.43493576552230395;
validate=zeros(size(families,1),1);
for family=1:size(families,1)
    sim=families{family,1};
    levels=families{family,2};
    repeats=families{family,3};
    nTrials=100+100*(sim==10);
    n=800*(nTrials+2);
    time=linspace(0,n/400,n);
    for repeat=1:repeats
        rng(74100+1000*sim+repeat,'twister');
        background=zeros(800,nTrials+2);
        onsets=(1:nTrials)'*800+round(80+80*rand(nTrials,1));
        sigma=10+20*(sim==9);
        noiseSamples=400+400*(sim==9);
        background(1:noiseSamples,2:end-1)=sigma*abs(randn(noiseSamples,nTrials));
        background=background(:).';
        hz=zeros(numel(levels),13); phase=hz; amplitude=hz;
        rt=nan(numel(levels),nTrials,3); alpha_deg=rt(:,:,1);
        for k=1:numel(levels)
            level=levels(k);
            hz(k,:)=8+4*rand(1,13);
            if sim==4, hz(k,:)=level-.5+rand(1,13); end
            phase(k,:)=2*pi^2;
            if sim==11 || sim==13, phase(k,:)=2*pi*(-pi+2*pi*rand(1,13)); end
            amplitude(k,:)=100;
            if sim==3, amplitude(k,:)=level; end
            if sim==5 || sim==6, amplitude(k,:)=[repmat(level,1,3) repmat(50,1,10)]; end
            if sim==13
                amplitude(k,:)=[repmat(100,1,3) repmat(300,1,3) repmat(100,1,7)];
                phase(k,1:6)=2*pi*hz(k,1:6).*rand(1,6);
            end
            inhibition=amplitude(k,:).' .* (1+cos((2*pi*hz(k,:).')*time+phase(k,:).'))/2;
            pulse=100; duration=41;
            if sim==7 || sim==10, pulse=level; end
            if sim==11, pulse=80; end
            if sim==7, duration=40; end
            if sim==9, duration=level+1; end
            stimulus=background;
            for tr=1:nTrials
                ind=onsets(tr)+(0:duration-1);
                if any(sim==[5 6 7])
                    stimulus(ind)=stimulus(ind)+pulse;
                else
                    stimulus(ind)=pulse;
                end
            end
            [v,a]=route(stimulus,sim,level);
            [v0,a0]=route(background,sim,level);
            output=relay(v,a,inhibition);
            control=relay(v0,a0,inhibition);
            if repeat==1 && k==1
                check=original(v,a,inhibition);
                validate(family)=max(abs(check-output));
                assert(validate(family)<1e-8,'Mismatch against cortex.compute');
            end
            index=onsets+(1:399);
            rt(k,:,1)=detect(output(index),0);
            rt(k,:,2)=detect(output(index),threshold);
            rt(k,:,3)=detect(output(index)-control(index),threshold);
            if sim==5 || sim==6
                filtered=butter_bandpass_filtering(inhibition(1,:)-1,400,[8 12],4);
                ph=angle(hilbert(filtered));
                alpha_deg(k,:)=rad2deg(ph(onsets));
            end
        end
        target=fullfile(folder,'inputs',sprintf('sim%02d_rep%03d.mat',sim,repeat));
        save([target '.part'],'sim','repeat','levels','background','onsets','hz','phase','amplitude','rt','alpha_deg','-v7');
        movefile([target '.part'],target);
        if mod(repeat,10)==0 || repeat==repeats
            fprintf('Simulation %d: %d/%d saved\n',sim,repeat,repeats);
        end
    end
end
writematrix(validate,fullfile(folder,'native_class_validation.csv'));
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

function output=original(v,a,q)
nodes=cell(1,13);
for n=1:13
    nodes{n}=cortex();
    nodes{n}.osc=q(n,:);
end
edges=[1 2;2 3;3 7;4 5;5 6;6 7;7 8;8 9;9 10;10 11;11 12;12 13];
for n=1:size(edges,1)
    delay=10;
    if n==size(edges,1), delay=25; end
    nodes{edges(n,1)}.insertAfter(nodes{edges(n,2)},delay);
end
nodes{1}.excitatory_input=v;
nodes{4}.excitatory_input=a;
cfg=config_duration();
p=cfg.parameters;
for n=1:13, p.IDs(n)=nodes{n}.ID; end
nodes{13}.compute(p);
output=abs(nodes{13}.bba);
end

function result=detect(x,t)
hit=x>t;
[found,first]=max(hit,[],2);
result=first.'*2.5;
result(~found.')=nan;
end
