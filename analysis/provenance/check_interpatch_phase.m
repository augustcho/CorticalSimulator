function check_interpatch_phase(root)
% Matched phase sensitivity of the original MATLAB Simulation 3 network.
source = getenv('CS_MODEL_ROOT');
addpath(fullfile(source,'classes'),fullfile(source,'functions'));
config = config_alpha_behavior();
p = config.parameters;
fs = p.srate;
trialSamples = 2*fs;
nTrials = config.end_sec/2-2;
nBatches = 20;
amplitudes = 50:50:200;
conditions = ["Aligned","Independent","Downstream lag"];
edges = [1 2;2 3;3 7;4 5;5 6;6 7;7 8;8 9;9 10;10 11;11 12;12 13];
depth = [0:2 0:2 3:9];
lagSec = 0.010;
records = cell(nBatches,numel(amplitudes),numel(conditions));

for batch = 1:nBatches
    rng(78000+batch,'twister');
    onset = round(fs*(0.2+0.2*rand(nTrials,1)));
    frequency = 8+4*rand(nTrials,1);
    anchor = 2*pi*rand(nTrials,1);
    randomOffsets = [zeros(nTrials,1) 2*pi*rand(nTrials,12)];
    input = [config.background_noise_intensity*abs(randn(nTrials,400)) ...
        zeros(nTrials,trialSamples-400)];
    control = [zeros(1,trialSamples) reshape(input.',1,[]) zeros(1,trialSamples)];
    for trial = 1:nTrials
        input(trial,onset(trial)+(0:config.stim_duration)) = config.stimulus_intensity;
    end
    visual = [zeros(1,trialSamples) reshape(input.',1,[]) zeros(1,trialSamples)];
    auditory = zeros(size(visual));
    events = (1:nTrials)'*trialSamples+onset;
    observe = events+(1:399);
    firstArrival = round(fs*(60+8*config.lantency_btw_ctx+25)/1000);
    pulseWindow = events+firstArrival+(0:config.stim_duration);
    phaseOffsets = {zeros(nTrials,13),randomOffsets,-2*pi*frequency*lagSec.*depth};
    relativeTime = ((1:trialSamples)-onset)/fs;

    for condition = 1:numel(conditions)
        phase = phaseOffsets{condition};
        shapes = cell(1,13);
        for j = 1:13
            rhythm = (cos(2*pi*frequency.*relativeTime+anchor+phase(:,j))+p.bias_r)/2;
            shapes{j} = [zeros(1,trialSamples) reshape(rhythm.',1,[]) zeros(1,trialSamples)];
        end
        for amplitude = amplitudes
            nodes = cell(1,13);
            for j = 1:13
                nodes{j} = cortex();
                nodes{j}.ID = j;
                nodes{j}.osc = amplitude*shapes{j};
            end
            for j = 1:size(edges,1)
                delay = config.lantency_btw_ctx + 15*(j==size(edges,1));
                nodes{edges(j,1)}.insertAfter(nodes{edges(j,2)},delay);
            end
            nodes{1}.Prev_edge = axonal_edge();
            nodes{1}.Prev_edge.axonal_delay = 60;
            nodes{4}.Prev_edge = axonal_edge();
            nodes{4}.Prev_edge.axonal_delay = 18;
            nodes{1}.excitatory_input = visual;
            nodes{4}.excitatory_input = auditory;
            p.osc_amp = amplitude;
            nodes{13}.compute(p);
            response = abs(nodes{13}.bba(observe))>p.output_threshold;
            [hit,first] = max(response,[],2);
            latency = first*1000/fs;
            latency(~hit) = NaN;
            assert(all(latency(hit)>0 & latency(hit)<1000),'Response outside the observation window');
            pulseOutput = abs(nodes{13}.bba(pulseWindow))>p.output_threshold;
            nodes{1}.excitatory_input = control;
            nodes{4}.excitatory_input = auditory;
            nodes{13}.compute(p);
            backgroundOutput = abs(nodes{13}.bba(pulseWindow))>p.output_threshold;
            [stimulusHit,stimulusFirst] = max(pulseOutput & ~backgroundOutput,[],2);
            stimulusLatency = (firstArrival+stimulusFirst-1)*1000/fs;
            stimulusLatency(~stimulusHit) = NaN;
            records{batch,amplitudes==amplitude,condition} = table( ...
                repmat(batch,nTrials,1),(1:nTrials)',repmat(amplitude,nTrials,1), ...
                repmat(conditions(condition),nTrials,1),frequency,anchor,logical(hit),latency,logical(stimulusHit),stimulusLatency,any(backgroundOutput,2), ...
                'VariableNames',{'batch','trial','amplitude','phase_condition','frequency_hz', ...
                'visual_phase_rad','hit','rt_ms','stimulus_hit','stimulus_rt_ms','control_hit'});
        end
    end
    fprintf('Completed batch %d/%d\n',batch,nBatches);
end
writetable(vertcat(records{:}),fullfile(root,'outputs','reviewer1_patch_phase','phase_trials_controlled.csv'));
end
