function check_weak_alpha_response(root)
% Hold phase, frequency, trial timing and background fixed across amplitudes.
source = getenv('CS_MODEL_ROOT');
addpath(fullfile(source,'classes'),fullfile(source,'functions'));
archive = fullfile(root,'outputs','wc_behavior','matlab_native','all_same_patches', ...
    'inputs','sim03_rep001.mat');
s = load(archive,'onsets','background','levels','hz','phase');
level = find(s.levels==100);
time = linspace(0,numel(s.background)/400,numel(s.background));
shape = (1+cos(2*pi*s.hz(level,:).'*time+s.phase(level,:).'))/2;
onsets = s.onsets(:);
observe = onsets+(1:399);
intensity = [10 20 30 40 60 100];
amplitude = 0:10:200;
result = zeros(numel(intensity)*numel(amplitude),5);
rng(60401,'twister');
index = 0;
for strength = intensity
    stimulus = s.background;
    pulse = onsets+(0:40);
    stimulus(pulse) = strength;
    visual = [zeros(1,24) stimulus(1:end-24)];
    previous = true(size(onsets));
    for alpha = amplitude
        nodes = cell(1,13);
        for j = 1:13
            nodes{j} = cortex();
            nodes{j}.osc = alpha*shape(j,:);
        end
        edges = [1 2;2 3;3 7;4 5;5 6;6 7;7 8;8 9;9 10;10 11;11 12;12 13];
        for j = 1:size(edges,1)
            nodes{edges(j,1)}.insertAfter(nodes{edges(j,2)},10+15*(j==size(edges,1)));
        end
        nodes{1}.excitatory_input = visual;
        nodes{4}.excitatory_input = zeros(size(visual));
        cfg = config_duration();
        p = cfg.parameters;
        for j = 1:13
            p.IDs(j) = nodes{j}.ID;
        end
        response = nodes{13}.compute(p);
        raw_hits = any(response(observe)>0,2);
        assert(~any(raw_hits & ~previous),'A trial gained a detection at a higher amplitude.');
        previous = raw_hits;
        index = index+1;
        result(index,:) = [strength alpha numel(onsets) sum(raw_hits) ...
            sum(any(response(observe)>100*.05/.43493576552230395,2))];
    end
end
headers = {'stimulus_intensity','alpha_amplitude','trials','native_threshold_hits','positive_threshold_hits'};
writetable(array2table(result,'VariableNames',headers), ...
    fullfile(root,'outputs','weak_alpha_response_matlab.csv'));
disp(array2table(result(ismember(result(:,2),[0 20 50 100 150 200]),:),'VariableNames',headers));
end
