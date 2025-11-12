"""
Kök bulma algoritmaları.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple


METHOD_CATALOG: Dict[str, Dict[str, object]] = {
    "1": {"label": "Bisection Method", "parameters": ("a", "b")},
    "2": {"label": "Regula-Falsi Method", "parameters": ("a", "b")},
    "3": {"label": "Secant Method", "parameters": ("x0", "x1")},
    "4": {"label": "Newton-Raphson Method", "parameters": ("x0",)},
}


@dataclass
class IterationRecord:
    index: int
    approximation: float
    relative_error: Optional[float]
    true_error: Optional[float]


def compute_errors(
    current: float,
    previous: Optional[float],
    true_root: Optional[float],
) -> Tuple[Optional[float], Optional[float]]:
    rel_error = None
    if previous is not None and current != 0:
        rel_error = abs((current - previous) / current)

    true_error = None
    if true_root is not None and true_root != 0:
        true_error = abs((true_root - current) / true_root)

    return rel_error, true_error


def should_stop(
    rel_error: Optional[float], tol: float, iteration: int, max_iter: int
) -> bool:
    if max_iter and iteration >= max_iter:
        return True
    if rel_error is not None and rel_error < tol:
        return True
    return False


def determine_max_iterations(user_limit: int) -> int:
    if user_limit == 0:
        # Kullanıcı "yaklaşana kadar devam et" isteyebilir; yine de
        # sınırsız döngüleri önlemek için üst sınırı küçük tutuyoruz.
        return 7
    return user_limit


def bisection(
    f: Callable[[float], float],
    a: float,
    b: float,
    tol: float,
    max_iter: int,
    true_root: Optional[float],
) -> List[IterationRecord]:
    if f(a) * f(b) >= 0:
        raise ValueError("Bisection yöntemi için f(a) ve f(b) farklı işaretli olmalı.")

    records: List[IterationRecord] = []
    fa = f(a)
    fb = f(b)
    previous = None

    for i in range(1, max_iter + 1 if max_iter else 51):
        mid = (a + b) / 2
        fm = f(mid)
        rel_err, true_err = compute_errors(mid, previous, true_root)
        records.append(IterationRecord(i, mid, rel_err, true_err))

        if should_stop(rel_err, tol, i, max_iter):
            break
        if fm == 0:
            break

        if fa * fm < 0:
            b, fb = mid, fm
        else:
            a, fa = mid, fm

        previous = mid

    return records


def regula_falsi(
    f: Callable[[float], float],
    a: float,
    b: float,
    tol: float,
    max_iter: int,
    true_root: Optional[float],
) -> List[IterationRecord]:
    if f(a) * f(b) >= 0:
        raise ValueError(
            "Regula-Falsi yöntemi için f(a) ve f(b) farklı işaretli olmalı."
        )

    records: List[IterationRecord] = []
    fa = f(a)
    fb = f(b)
    previous = None

    for i in range(1, max_iter + 1 if max_iter else 51):
        xr = b - fb * (b - a) / (fb - fa)
        fxr = f(xr)
        rel_err, true_err = compute_errors(xr, previous, true_root)
        records.append(IterationRecord(i, xr, rel_err, true_err))

        if should_stop(rel_err, tol, i, max_iter):
            break
        if fxr == 0:
            break

        if fa * fxr < 0:
            b, fb = xr, fxr
        else:
            a, fa = xr, fxr

        previous = xr

    return records


def secant(
    f: Callable[[float], float],
    x0: float,
    x1: float,
    tol: float,
    max_iter: int,
    true_root: Optional[float],
) -> List[IterationRecord]:
    records: List[IterationRecord] = []
    previous = x1

    for i in range(1, max_iter + 1 if max_iter else 51):
        f_x0 = f(x0)
        f_x1 = f(x1)
        if f_x1 - f_x0 == 0:
            raise ValueError("Secant yöntemi: payda 0 oldu, ilerlenemiyor.")
        next_x = x1 - f_x1 * (x1 - x0) / (f_x1 - f_x0)
        rel_err, true_err = compute_errors(next_x, previous, true_root)
        records.append(IterationRecord(i, next_x, rel_err, true_err))

        if should_stop(rel_err, tol, i, max_iter):
            break

        x0, x1 = x1, next_x
        previous = next_x

    return records


def newton_raphson(
    f: Callable[[float], float],
    df: Callable[[float], float],
    x0: float,
    tol: float,
    max_iter: int,
    true_root: Optional[float],
) -> List[IterationRecord]:
    records: List[IterationRecord] = []
    current = x0
    previous = None

    for i in range(1, max_iter + 1 if max_iter else 51):
        f_current = f(current)
        df_current = df(current)
        if df_current == 0:
            raise ValueError("Türevin değeri 0 oldu, Newton yöntemi duruyor.")
        next_x = current - f_current / df_current
        rel_err, true_err = compute_errors(next_x, previous, true_root)
        records.append(IterationRecord(i, next_x, rel_err, true_err))

        if should_stop(rel_err, tol, i, max_iter):
            break

        previous = next_x
        current = next_x

    return records


def display_iterations(records: List[IterationRecord]) -> None:
    if not records:
        print("Hiç iterasyon yapılmadı.")
        return

    print("\nIterasyon sonuçları:")
    header = "{:>5} | {:>14} | {:>18} | {:>18}".format(
        "k", "x_k", "Bağıl Hata", "Gerçek Hata"
    )
    print(header)
    print("-" * len(header))
    for rec in records:
        rel_err = format_error(rec.relative_error)
        true_err = format_error(rec.true_error)
        print(
            f"{rec.index:5d} | {rec.approximation:14.8f} | {rel_err:>18} | {true_err:>18}"
        )


def run_method(
    method_choice: str,
    f: Callable[[float], float],
    *,
    derivative: Optional[Callable[[float], float]],
    tol: float,
    max_iter: int,
    true_root: Optional[float],
    params: Dict[str, float],
) -> List[IterationRecord]:
    if method_choice == "1":
        return bisection(
            f, params["a"], params["b"], tol, max_iter, true_root
        )
    if method_choice == "2":
        return regula_falsi(
            f, params["a"], params["b"], tol, max_iter, true_root
        )
    if method_choice == "3":
        return secant(
            f, params["x0"], params["x1"], tol, max_iter, true_root
        )
    if method_choice == "4":
        if derivative is None:
            raise ValueError("Newton yöntemi için türev fonksiyonu gerekli.")
        return newton_raphson(
            f, derivative, params["x0"], tol, max_iter, true_root
        )
    raise ValueError("Bilinmeyen yöntem seçimi.")


def format_error(value: Optional[float]) -> str:
    if value is None:
        return "-"
    if value == 0:
        return "0"

    abs_value = abs(value)
    if 1e-4 <= abs_value < 1e4:
        return format_decimal(value)

    exponent = int(math.floor(math.log10(abs_value)))
    scale = 10 ** exponent
    base = value / scale
    sign = "-" if base < 0 else ""
    base_abs = abs(base)
    base_text = format_decimal(base_abs, decimals=4)

    if base_text == "1":
        return f"{sign}10 üzeri {exponent}"
    return f"{sign}{base_text} x 10 üzeri {exponent}"


def format_decimal(value: float, *, decimals: int = 6) -> str:
    text = f"{value:.{decimals}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    if text in {"-0", "-0.0", ""}:
        text = "0"
    return text

