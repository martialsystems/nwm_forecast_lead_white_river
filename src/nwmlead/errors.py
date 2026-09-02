# Copyright (c) 2026 Martial Systems LLC


class GateError(RuntimeError):
    """Stage hard gate failed."""


class ClaimBanError(GateError):
    """Report text hit a banned claim."""


class FetchError(GateError):
    """Forecast or NWIS 404/empty, or AnA used as the score file."""


class FigureCapError(GateError):
    """This tree stops at two figures."""


class MixColumnError(GateError):
    """Forecast table mixed AnA or v2.1 RMSE."""
