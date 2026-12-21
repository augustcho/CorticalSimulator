TITLE Prescribed nonnegative ramped alpha-frequency inhibitory conductance

NEURON {
    POINT_PROCESS RampedAlphaInhibition
    NONSPECIFIC_CURRENT i
    RANGE g, i, e, gmin, gmax, midpoint, width, origin, omega
    THREADSAFE
}

UNITS {
    (mV) = (millivolt)
    (nA) = (nanoamp)
    (uS) = (microsiemens)
}

PARAMETER {
    e = -80 (mV)
    gmin = 0.00025 (uS)
    gmax = 0.15 (uS)
    midpoint = 740 (ms)
    width = 130 (ms)
    origin = 200 (ms)
    omega = 0.0628318530717959 (/ms)
}

ASSIGNED {
    v (mV)
    i (nA)
    g (uS)
}

BREAKPOINT {
    g = (gmin + (gmax - gmin)/(1 + exp(-(t - midpoint)/width))) * (1 + cos(omega * (t - origin))) / 2
    i = g * (v - e)
}
