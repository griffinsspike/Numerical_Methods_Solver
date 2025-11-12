"""
Seçenek 3: Adım adım açıklamalar ve yönlendirilmiş örneklerle çalışma modu.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Optional

from function_repository import build_function
from prompt_utils import ask_yes_no, choose_from_dict, prompt_input
from root_methods import METHOD_CATALOG, display_iterations, run_method


@dataclass(frozen=True)
class MethodExample:
    description: str
    func_expr: str
    derivative_expr: Optional[str]
    params: Dict[str, float]
    tolerance: float
    max_iter: int
    true_root: Optional[float]


@dataclass(frozen=True)
class MethodTutorial:
    steps: List[str]
    example: MethodExample


TUTORIALS: Dict[str, MethodTutorial] = {
    "1": MethodTutorial(
        steps=[
            "Başlangıç olarak [a, b] aralığında f(a) ve f(b) farklı işaretli olmalı.",
            "Orta noktayı hesapla: m = (a + b) / 2.",
            "f(m) * f(a) < 0 ise kök [a, m] aralığında; değilse [m, b] aralığında.",
            "Aralığı daraltarak adımları tekrarla.",
            "Bağıl hata toleransın altına düşünce veya iterasyon sayısı bitince dur.",
        ],
        example=MethodExample(
            description="f(x) = x**3 - x - 2 denklemini [1, 2] aralığında çöz.",
            func_expr="x**3 - x - 2",
            derivative_expr=None,
            params={"a": 1.0, "b": 2.0},
            tolerance=1e-5,
            max_iter=7,
            true_root=1.5213797068,
        ),
    ),
    "2": MethodTutorial(
        steps=[
            "f(a) ve f(b) zıt işaretli olacak şekilde [a, b] aralığı seç.",
            "Doğru denklemi: x_r = b - f(b) * (b - a) / (f(b) - f(a)).",
            "f(x_r) = 0 ise kök bulundu, değilse işaret durumuna göre uç noktayı güncelle.",
            "Her iterasyonda yeni x_r hesaplayarak devam et.",
            "Bağıl hata toleransı sağlandığında veya iterasyon sınırı dolduğunda dur.",
        ],
        example=MethodExample(
            description="f(x) = x**2 - 2 denklemini [1, 2] aralığında çöz.",
            func_expr="x**2 - 2",
            derivative_expr=None,
            params={"a": 1.0, "b": 2.0},
            tolerance=1e-5,
            max_iter=7,
            true_root=2**0.5,
        ),
    ),
    "3": MethodTutorial(
        steps=[
            "İki başlangıç tahmini seç: x0 ve x1.",
            "Yeni tahmin: x2 = x1 - f(x1) * (x1 - x0) / (f(x1) - f(x0)).",
            "x0 <- x1, x1 <- x2 ataması yaparak süreci tekrarla.",
            "Paydanın sıfır olmamasına dikkat et; gerekirse tahminleri yeniden seç.",
            "Bağıl hata toleransı sağlandığında dur.",
        ],
        example=MethodExample(
            description="f(x) = e^{-x} - x denklemini x0 = 0.5, x1 = 1 ile çöz.",
            func_expr="e**(-x) - x",
            derivative_expr=None,
            params={"x0": 0.5, "x1": 1.0},
            tolerance=1e-6,
            max_iter=7,
            true_root=0.5671432904,
        ),
    ),
    "4": MethodTutorial(
        steps=[
            "Başlangıç tahmini x0 belirle.",
            "Her adımda f(x_k) ve f'(x_k) hesapla.",
            "Yeni tahmin: x_{k+1} = x_k - f(x_k) / f'(x_k).",
            "f'(x_k) ≈ 0 olursa yöntem durur, yeni başlangıç seçmek gerekebilir.",
            "Bağıl hata toleransını sağlayana kadar devam et.",
        ],
        example=MethodExample(
            description="f(x) = x**3 - 2*x - 5 denklemini x0 = 2 ile çöz.",
            func_expr="x**3 - 2*x - 5",
            derivative_expr="3*x**2 - 2",
            params={"x0": 2.0},
            tolerance=1e-6,
            max_iter=6,
            true_root=2.0945514815,
        ),
    ),
}


def select_method() -> str:
    labels = {key: value["label"] for key, value in METHOD_CATALOG.items()}
    print("\nHangi yöntemi çalışmak istersiniz?")
    return choose_from_dict(labels)


def run_study_mode() -> None:
    method_choice = select_method()
    tutorial = TUTORIALS[method_choice]

    print("\n--- ADIM ADIM ANLATIM ---")
    for idx, step in enumerate(tutorial.steps, start=1):
        print(f"{idx}. {step}")

    if not ask_yes_no("\nŞimdi kolay bir örnek çözelim mi?"):
        return

    example = tutorial.example
    print("\n--- ÖRNEK ---")
    print(example.description)
    func = build_function(example.func_expr)
    derivative = (
        build_function(example.derivative_expr) if example.derivative_expr else None
    )

    guided_walkthrough(method_choice, example, func, derivative)

    try:
        records = run_method(
            method_choice,
            func,
            derivative=derivative,
            tol=example.tolerance,
            max_iter=example.max_iter,
            true_root=example.true_root,
            params=example.params,
        )
        display_iterations(records)
    except ValueError as exc:
        print(f"Hata: {exc}")


# --------------------------------------------------------------------------- #
# Kılavuzlu çözüm adımları                                                    #
# --------------------------------------------------------------------------- #

FOUR_DECIMAL_PATTERN = re.compile(r"^-?\d+\.\d{4}$")


def guided_walkthrough(
    method_choice: str,
    example: MethodExample,
    func,
    derivative,
) -> None:
    if method_choice in {"1", "2"}:
        interval_walkthrough(example, func)
    elif method_choice == "3":
        secant_walkthrough(example, func)
    elif method_choice == "4":
        newton_walkthrough(example, func, derivative)


def interval_walkthrough(example: MethodExample, func) -> None:
    a = example.params["a"]
    b = example.params["b"]
    print(
        f"\nÖnce çalışma aralığını hatırlayalım: [{format_number(a)}, {format_number(b)}]"
    )
    x_mid = ask_value_in_range(
        f"Lütfen bu aralıkta bir x değeri seçin (4 ondalıklı): ",
        lower=a,
        upper=b,
    )
    ask_function_evaluation(func, x_mid, "f(x) değerini 4 ondalıklı hesaplayın: ")


def secant_walkthrough(example: MethodExample, func) -> None:
    x0 = example.params["x0"]
    x1 = example.params["x1"]
    lower = min(x0, x1)
    upper = max(x0, x1)
    print(
        f"\nBaşlangıç tahminleri için önerilen aralık: [{format_number(lower)}, {format_number(upper)}]"
    )
    user_x0 = ask_value_in_range(
        "Önce x0 değerini seçelim (4 ondalıklı): ",
        lower=lower,
        upper=upper,
    )
    ask_function_evaluation(func, user_x0, "Şimdi f(x0) değerini hesaplayın: ")
    user_x1 = ask_value_in_range(
        "Şimdi x1 değerini seçelim (4 ondalıklı): ",
        lower=lower,
        upper=upper,
    )
    ask_function_evaluation(func, user_x1, "f(x1) değerini hesaplayın: ")


def newton_walkthrough(example: MethodExample, func, derivative_func) -> None:
    x0 = example.params["x0"]
    lower = x0 - 0.5
    upper = x0 + 0.5
    print(
        f"\nBaşlangıç tahmini x0 için uygun aralık: [{format_number(lower)}, {format_number(upper)}]"
    )
    user_x0 = ask_value_in_range(
        "x0 değerini bu aralıkta seçin (4 ondalıklı): ",
        lower=lower,
        upper=upper,
    )
    ask_function_evaluation(func, user_x0, "f(x0) değerini hesaplayın: ")
    if derivative_func is not None:
        ask_function_evaluation(
            derivative_func,
            user_x0,
            "f'(x0) değerini hesaplayın: ",
        )


# --------------------------------------------------------------------------- #
# Yardımcı fonksiyonlar                                                       #
# --------------------------------------------------------------------------- #

def ask_decimal_with_precision(message: str) -> Decimal:
    while True:
        text = prompt_input(message).strip().replace(",", ".")
        if not FOUR_DECIMAL_PATTERN.match(text):
            print("Lütfen 4 ondalıklı formatta değer girin (örn: 1.5000).")
            continue
        return Decimal(text)


def ask_value_in_range(message: str, *, lower: float, upper: float) -> Decimal:
    lower_dec = Decimal(str(lower))
    upper_dec = Decimal(str(upper))
    while True:
        value = ask_decimal_with_precision(message)
        if value < lower_dec or value > upper_dec:
            print(
                f"Aralık dışında seçilemez, {format_number(lower)} ile "
                f"{format_number(upper)} arasında bir değer girin."
            )
            continue
        return value


def ask_function_evaluation(func, x_value: Decimal, message: str) -> None:
    expected = Decimal(str(func(float(x_value)))).quantize(
        Decimal("0.0001"), rounding=ROUND_HALF_UP
    )
    while True:
        user_value = ask_decimal_with_precision(message)
        if user_value == expected:
            print("Doğru hesap!")
            break
        print("Yanlış hesap, tekrar deneyin.")


def format_number(value: float) -> str:
    return f"{value:.4f}"

