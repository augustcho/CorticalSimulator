% Run the Dropbox Cortical Simulator reference with its original parameters.
export_reference;

function export_reference
source = getenv('CS_MODEL_ROOT');
workspace = fileparts(fileparts(fileparts(mfilename('fullpath'))));
dest = fileparts(mfilename('fullpath'));
prior_path = path;
prior_rng = rng;
restore_path = onCleanup(@() path(prior_path));
restore_rng = onCleanup(@() rng(prior_rng));
addpath(fullfile(source,'functions'),fullfile(source,'classes'));
rng(4110,'twister');
power_config = config_alpha_power_and_excitability();
power_run = simulate_alpha_power_and_excitability(power_config);
rng(4111,'twister');
phase_config = config_alpha_phase_and_excitability();
phase_config.bin_steps=2*pi/21;
phase_run = simulate_alpha_phase_and_excitability(phase_config);
phase_edges = phase_run.pbin_idx(:);
phase_center = (phase_edges(1:end-1)+phase_edges(2:end))/2;
reference.power = struct('amplitude',power_run.alpha_level,'output',power_run.alpha_bin_avg);
reference.phase = struct('radians',phase_center,'output',phase_run.phase_bin_avg(1:numel(phase_center)));
reference.source = 'Dropbox cortical_simulator_v1 native MATLAB';
fileID = fopen(fullfile(dest,'cortical_reference_matlab.json'),'w');
fprintf(fileID,'%s\n',jsonencode(reference));
fclose(fileID);
disp('Native MATLAB reference exported.');
end
