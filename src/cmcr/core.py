"""Fixed-clock sparse reservoir reference for the first M0-A CPU probe."""

from math import isfinite, pi, sqrt

import numpy as np
import torch
from scipy.spatial import cKDTree


def sphere(n: int, degree: int, *, seed: int, dtype=torch.float32):
    """Return Fibonacci positions, incoming indices [N,k], weights [N,k]."""
    if type(n) is not int or type(degree) is not int or not 1 <= degree < n:
        raise ValueError("require 1 <= degree < n")
    if dtype not in (torch.float32, torch.float64):
        raise ValueError("expected float32 or float64")
    ids = np.arange(n, dtype=np.float64)
    z = 1.0 - 2.0*(ids+0.5)/n
    radius = np.sqrt(1-z*z)
    angle = ids*pi*(3-sqrt(5))
    points = np.column_stack((radius*np.cos(angle), radius*np.sin(angle), z))
    d, i = cKDTree(points).query(points, k=degree+1, workers=1)
    if not np.array_equal(i[:,0], np.arange(n)):
        raise RuntimeError("nearest neighbor should be the node itself")
    arc = 2*np.arcsin(np.clip(0.5*d[:,1:], 0, 1))
    envelope = np.exp(-0.5*(arc/np.median(arc))**2)
    w = np.random.default_rng(seed).normal(size=arc.shape)*envelope
    # Max absolute row sum, not spectral radius.
    w /= np.sum(np.abs(w), axis=1).max()
    return torch.as_tensor(points,dtype=dtype), torch.from_numpy(i[:,1:].copy()), torch.as_tensor(w,dtype=dtype)


class Reservoir:
    """Directed fixed weights, exponential leak and externally supplied forcing."""

    def __init__(self, incoming, weights, tau, *, dt: float, gain: float, initial=None):
        if not isfinite(dt) or dt <= 0 or not isfinite(gain):
            raise ValueError("dt must be finite and positive, gain finite")
        if (incoming.ndim != 2 or incoming.dtype != torch.long
                or weights.shape != incoming.shape or incoming.shape[1] == 0
                or tau.shape != (incoming.shape[0],) or tau.numel() == 0
                or tau.dtype not in (torch.float32, torch.float64)
                or weights.dtype != tau.dtype or weights.device != tau.device
                or incoming.device != tau.device):
            raise ValueError("incompatible graph or time constants")
        n = tau.numel()
        if (not bool(torch.isfinite(tau).all() and (tau>0).all() and torch.isfinite(weights).all())
                or bool((incoming<0).any() or (incoming>=n).any())):
            raise ValueError("invalid graph or time constants")
        self._indices = incoming.detach().clone()
        self._weights = weights.detach().clone()
        self._alpha = -torch.expm1(-dt/tau.detach())
        self._zero = torch.zeros_like(tau)
        self._gain = gain
        self._dt = dt
        self.reset(initial)

    @property
    def tick(self) -> int:
        return self._tick

    @property
    def seconds(self) -> float:
        return self._tick*self._dt

    def state(self):
        return self._state.clone()

    def _validate(self, value):
        if (not isinstance(value, torch.Tensor) or value.shape != self._zero.shape
                or value.dtype != self._zero.dtype or value.device != self._zero.device
                or not bool(torch.isfinite(value).all())):
            raise ValueError("expected a finite node vector on the reservoir dtype/device")

    def reset(self, initial=None, *, tick: int = 0):
        if type(tick) is not int or tick < 0:
            raise ValueError("expected a nonnegative integer tick")
        if initial is not None:
            self._validate(initial)
            if bool((initial.abs()>1).any()):
                raise ValueError("initial values must be in [-1, 1]")
        self._state = self._zero.clone() if initial is None else initial.detach().clone()
        self._tick = tick

    @torch.no_grad()
    def step(self, forcing=None):
        if forcing is not None:
            self._validate(forcing)
        influence = (self._state[self._indices]*self._weights).sum(dim=1)
        drive = influence*self._gain
        if forcing is not None:
            drive = drive+forcing
        self._state = (1-self._alpha)*self._state+self._alpha*torch.tanh(drive)
        self._tick += 1
        return self.state()
