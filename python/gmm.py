import numpy as np
if not hasattr(np, "in1d"):
    np.in1d = np.isin
import warnings; warnings.filterwarnings("ignore")
from pydynpd import regression
def run(cmd, d, quiet=True):
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = regression.abond(cmd, d, ["id", "t"])
    return r, buf.getvalue()
