"""
Dizgi ifadelerinden matematiksel fonksiyonlar oluşturmak ve örnek denklemler
üreterek çalışmalar için kullanmak üzere yardımcı fonksiyonlar.
"""

from __future__ import annotations

import math
from typing import Callable, Dict, Tuple


ALLOWED_MATH_FUNCS: Dict[str, Callable[..., float]] = {
    name: getattr(math, name)
    for name in [
        "sin",
        "cos",
        "tan",
        "asin",
        "acos",
        "atan",
        "exp",
        "log",
        "log10",
        "sqrt",
        "sinh",
        "cosh",
        "tanh",
        "fabs",
        "floor",
        "ceil",
    ]
}
ALLOWED_CONSTANTS = {"pi": math.pi, "e": math.e}

SAFE_GLOBALS = {**ALLOWED_MATH_FUNCS, **ALLOWED_CONSTANTS}


SAMPLE_FUNCTIONS: Dict[str, Tuple[str, str]] = {
    "1": ("x**3 - 5*x + 1", "3*x**2 - 5"),
    "2": ("cos(x) - x", "-sin(x) - 1"),
    "3": ("e**x - 3*x", "e**x - 3"),
    "4": ("x**2 - 2", "2*x"),
}


def build_function(expr: str) -> Callable[[float], float]:
    """
    Verilen dizgi ifadesini çağrılabilir bir f(x) fonksiyonuna dönüştürür.

    İfade değerlendirilirken `x` değişkeni ve standart matematik fonksiyonları
    kullanılabilir. Değerlendirme başarısız olursa ValueError fırlatılır.
    """

    def func(x: float) -> float:
        try:
            return float(eval(expr, SAFE_GLOBALS, {"x": x}))
        except Exception as exc:  # pragma: no cover - safety net
            raise ValueError(f"Işlev değerlendirilirken hata: {exc}") from exc

    return func

