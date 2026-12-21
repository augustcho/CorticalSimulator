function run_delay_curve_similarity()
% Evaluate the full plotted model curves at each internal delay.
% The 25-ms motor-to-decision link and the sensory afferent delays stay fixed.
out = fileparts(mfilename('fullpath'));
inputDir = fullfile(out, '..', 'wc_behavior', 'matlab_native', 'all_same_patches', 'inputs');
durationDir = fullfile(out, '..', 'wc_behavior', 'matlab_native', 'duration_same_patches');
source = getenv('CS_MODEL_ROOT');
addpath(fullfile(source,'classes'), fullfile(source,'functions'));
delay_ms = [5 7.5 10 12.5 15];
protocol = {3, 100:5:150, 1; 4, 8:13, 100; 9, [1 4 8 12 16 19], 30; 11, 0:2, 1};
rt_ms = cell(size(protocol,1),1);
validation = nan(size(protocol,1), numel(delay_ms));
for task = 1:size(protocol,1)
    sim = protocol{task,1};
    levels = protocol{task,2};
    nRuns = protocol{task,3};
    rt = nan(nRuns, numel(levels), numel(delay_ms), 100);
    for run = 1:nRuns
        if sim==9
            saved = load(fullfile(durationDir, sprintf('native_repeat_%02d.mat',run)));
            saved.levels = saved.durationSamples - 1;
            saved.hz = repmat(saved.hz, numel(saved.levels), 1);
            saved.phase = repmat(saved.phi, numel(saved.levels), 13);
            saved.amplitude = 100*ones(size(saved.hz));
        else
            saved = load(fullfile(inputDir, sprintf('sim%02d_rep%03d.mat', sim,run)));
        end
        time = linspace(0, numel(saved.background)/400, numel(saved.background));
        trialSamples = saved.onsets + (1:399);
        for condition = 1:numel(levels)
            k = find(saved.levels == levels(condition));
            assert(isscalar(k), 'Missing comparison endpoint');
            q = saved.amplitude(k,:).' .* (1 + cos(2*pi*saved.hz(k,:).'*time + saved.phase(k,:).'))/2;
            stimulus = saved.background;
            durationSamples = 41;
            if sim == 9
                durationSamples = levels(condition) + 1;
            end
            pulseSamples = saved.onsets + (0:durationSamples-1);
            pulse = 100;
            if sim==11, pulse=80; end
            stimulus(pulseSamples) = pulse;
            if sim==11 && levels(condition)==2
                a = shift(stimulus,7);
                v = a;
            elseif sim==11 && levels(condition)==1
                a = shift(stimulus,7);
                v = zeros(size(a));
            else
                v = shift(stimulus,24);
                a = zeros(size(v));
            end
            for j = 1:numel(delay_ms)
                trace = relay(v,a,q,delay_ms(j)/2.5);
                [detected,latency] = max(trace(trialSamples)>0,[],2);
                detectedRT = latency.'*2.5;
                detectedRT(~detected.')=nan;
                rt(run,condition,j,:) = detectedRT;
                if delay_ms(j)==10
                    if sim==9
                        assert(max(abs(trace-saved.motorStim(k,:)))<1e-8, 'Archived duration trace mismatch');
                        reference = saved.motorStim(k,:);
                        assert(isequal(trace(trialSamples)>0, reference(trialSamples)>0), ...
                            'Archived duration detections mismatch');
                    else
                        assert(isequaln(detectedRT,saved.rt(k,:,1)), 'Archived 10 ms baseline mismatch');
                    end
                end
                if run==1 && condition==1
                    native = original(v,a,q,delay_ms(j));
                    validation(task,j) = max(abs(trace-native));
                    assert(validation(task,j)<1e-8,'Original MATLAB class mismatch');
                end
            end
        end
    end
    rt_ms{task} = rt;
    fprintf('Simulation %d, %d run pairs complete\n',sim,nRuns);
end
% Recover the exact input-intensity run in the main figure. The original
% function hardcodes 10 ms at the three transitions between cortical stages.
% In the temporary copy below those links use the same varied internal delay.
stock = fullfile(source,'functions','simulate_intensity.m');
intensity = fileread(stock);
intensity = strrep(intensity,'function results = simulate_intensity(config)', ...
    'function results = simulate_intensity_delay(config)');
intensity = strrep(intensity,'insertAfter(CTX{7},10)','insertAfter(CTX{7},dly)');
intensity = strrep(intensity,'insertAfter(CTX{10},10)','insertAfter(CTX{10},dly)');
tmp = tempname;
mkdir(tmp);
cleanup = onCleanup(@() remove_scratch(tmp)); %#ok<NASGU>
fp = fopen(fullfile(tmp,'simulate_intensity_delay.m'),'w');
fprintf(fp,'%s',intensity);
fclose(fp);
addpath(tmp);
archived = load(fullfile(out,'..','wc_behavior','matlab_native','simulation_7_8_native.mat'));
intensity_rt = nan(numel(archived.results.stimulus_intensities),numel(delay_ms));
intensity_rr = intensity_rt;
for j=1:numel(delay_ms)
    rng(74107,'twister');
    cfg = archived.config;
    cfg.lantency_btw_ctx = delay_ms(j);
    x = simulate_intensity_delay(cfg);
    if delay_ms(j)==10
        assert(isequaln(x, archived.results), 'Archived intensity baseline mismatch');
    end
    intensity_rt(:,j) = 1000*x.m_rts(:);
    intensity_rr(:,j) = x.response_rate(:);
end
intensity_levels = archived.results.stimulus_intensities;
save(fullfile(out,'delay_curve_similarity.mat'),'rt_ms','protocol','delay_ms','validation', ...
    'intensity_rt','intensity_rr','intensity_levels');
end

function y = shift(x,n)
y = [zeros(1,n) x(1:end-n)];
end

function y = local(x,q)
d = x-q;
y = x ./ (1+exp(-d));
y(d<=0)=0;
end

function y = relay(v,a,q,steps)
v = local(v,q(1,:));
v = local(shift(v,steps),q(2,:));
v = local(shift(v,steps),q(3,:));
a = local(a,q(4,:));
a = local(shift(a,steps),q(5,:));
a = local(shift(a,steps),q(6,:));
y = local(shift(v+a,steps),q(7,:));
for k = 8:12
    y = local(shift(y,steps),q(k,:));
end
y = local(shift(y,10),q(13,:));
end

function output = original(v,a,q,delay)
nodes = cell(1,13);
for k = 1:13
    nodes{k} = cortex();
    nodes{k}.osc = q(k,:);
end
edges = [1 2;2 3;3 7;4 5;5 6;6 7;7 8;8 9;9 10;10 11;11 12;12 13];
for k = 1:size(edges,1)-1
    nodes{edges(k,1)}.insertAfter(nodes{edges(k,2)},delay);
end
nodes{12}.insertAfter(nodes{13},25);
nodes{1}.excitatory_input = v;
nodes{4}.excitatory_input = a;
cfg = config_duration();
p = cfg.parameters;
for k = 1:13
    p.IDs(k) = nodes{k}.ID;
end
nodes{13}.compute(p);
output = abs(nodes{13}.bba);
end

function remove_scratch(folder)
rmpath(folder);
delete(fullfile(folder, 'simulate_intensity_delay.m'));
rmdir(folder);
end
