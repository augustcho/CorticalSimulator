function run_paired_duration()
% Native MATLAB Cortex patches, with common inputs across all six durations.
folder = fileparts(mfilename('fullpath'));
src = getenv('CS_MODEL_ROOT');
oldPath = path;
cleanup = onCleanup(@() path(oldPath)); %#ok<NASGU>
addpath(fullfile(src,'classes'),fullfile(src,'functions'));
cfg = config_duration();
params = cfg.parameters;
fs = params.srate;
n = fs*cfg.end_sec;
trialSamples = 2*fs;
nTrials = cfg.end_sec/2-2;
time = linspace(0,cfg.end_sec,n);
rng(74109,'twister');
for repeat=1:cfg.n_repeats
    background = zeros(trialSamples,nTrials+2);
    onsets = zeros(nTrials,1);
    for trial=1:nTrials
        tp = round(fs*(0.2+0.2*rand));
        onsets(trial)=trial*trialSamples+tp;
        background(:,trial+1)=cfg.background_noise_intensity*abs(randn(trialSamples,1));
    end
    background=reshape(background,1,[]);
    hz=8+4*rand(1,13);
    phi=2*pi^2;
    inhibition=100*(1+cos((2*pi*hz(:))*time+phi))/2;
    motorControl = evaluate(background,inhibition,cfg);
    motorStim = zeros(numel(cfg.stim_durations),n);
    for i=1:numel(cfg.stim_durations)
        stimulus=background;
        for trial=1:nTrials
            stimulus(onsets(trial):onsets(trial)+cfg.stim_durations(i))=cfg.stimulus_intensity;
        end
        motorStim(i,:) = evaluate(stimulus,inhibition,cfg);
    end
    durationSamples=cfg.stim_durations+1;
    file=fullfile(folder,sprintf('native_repeat_%02d.mat',repeat));
    save(file,'background','onsets','hz','phi','motorStim','motorControl','durationSamples','fs','-v7');
    fprintf('Duration repeat %d/%d saved\n',repeat,cfg.n_repeats);
end
end

function output=evaluate(visual,inhibition,cfg)
nodes=cell(1,13);
for i=1:13
    nodes{i}=cortex();
    nodes{i}.osc=inhibition(i,:);
end
edges=[1 2;2 3;3 7;4 5;5 6;6 7;7 8;8 9;9 10;10 11;11 12;12 13];
for row=1:size(edges,1)
    delay=cfg.lantency_btw_ctx;
    if row==size(edges,1), delay=25; end
    nodes{edges(row,1)}.insertAfter(nodes{edges(row,2)},delay);
end
nodes{1}.Prev_edge=axonal_edge();
nodes{1}.Prev_edge.axonal_delay=60;
nodes{4}.Prev_edge=axonal_edge();
nodes{4}.Prev_edge.axonal_delay=18;
nodes{1}.excitatory_input=visual;
nodes{4}.excitatory_input=zeros(size(visual));
p=cfg.parameters;
for i=1:13, p.IDs(i)=nodes{i}.ID; end
nodes{13}.compute(p);
output=abs(nodes{13}.bba);
end
