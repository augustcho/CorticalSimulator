function finish_check
old=path;clean=onCleanup(@() path(old));
source=getenv('CS_MODEL_ROOT');
addpath(fullfile(source,'classes'),fullfile(source,'functions'));
ref=load('../outputs/wc_behavior/matlab_native/simulation_7_8_native.mat');
levels=0:5:100;
for rep=1:30
 rng(74107+rep-1,'twister');x=intensity_checked(ref.config);
 if rep==1
 save check7.mat x
 assert(isequaln(x.m_rts,ref.results.m_rts)&&isequaln(x.response_rate,ref.results.response_rate))
 end
 rt(rep,:,:)=x.trials;fa(rep,:)=x.fa;
end
save sim7.mat rt fa levels
end
