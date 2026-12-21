function single_runs
old=path;clean=onCleanup(@() path(old));
source=getenv('CS_MODEL_ROOT');
addpath(fullfile(source,'classes'),fullfile(source,'functions'));
a=load('../outputs/JNE_figures/data/simulation_1.mat');
b=load('../outputs/JNE_figures/data/simulation_2.mat');
amplitude=a.result.alpha_bin_avg(:)';phase=b.result.phase_bin_avg(1:20);phase=phase(:)';
for k=2:30
 rng(42000+k,'twister');u=simulate_alpha_power_and_excitability(a.settings);
 rng(43000+k,'twister');v=simulate_alpha_phase_and_excitability(b.settings);
 amplitude(k,:)=u.alpha_bin_avg(:)';phase(k,:)=reshape(v.phase_bin_avg(1:20),1,20);
 save single.mat amplitude phase
end
end
