"""
Seçenek 2: Özenle seçilmiş sorular ve önerilen parametrelerle sınav tarzı pratik.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List, Optional

from function_repository import build_function
from prompt_utils import ask_float, ask_int, ask_yes_no, choose_from_dict
from root_methods import (
    METHOD_CATALOG,
    determine_max_iterations,
    display_iterations,
    format_error,
    run_method,
)


@dataclass(frozen=True)
class ExamQuestion:
    description: str
    func_expr: str
    derivative_expr: Optional[str]
    params: Dict[str, float]
    tolerance: float
    max_iter: int
    true_root: Optional[float]
    notes: Optional[str] = None


QUESTION_BANK: Dict[str, List[ExamQuestion]] = {
    "1": [
        ExamQuestion(
            description="f(x) = x**3 - 7*x + 6 fonksiyonu için [0, 1.5] aralığında kök bulun.",
            func_expr="x**3 - 7*x + 6",
            derivative_expr=None,
            params={"a": 0.0, "b": 1.5},
            tolerance=1e-5,
            max_iter=6,
            true_root=1.0,
            notes="Aralık içinde tek kök var, işaret değişimi sağlanıyor.",
        ),
        ExamQuestion(
            description="f(x) = cos(x) - x fonksiyonu için [0, 1] aralığında kök bulun.",
            func_expr="cos(x) - x",
            derivative_expr=None,
            params={"a": 0.0, "b": 1.0},
            tolerance=1e-6,
            max_iter=7,
            true_root=0.7390851332,
            notes="Standart örnek: f(0)=1, f(1)≈-0.459.",
        ),
    ],
    "2": [
        ExamQuestion(
            description="f(x) = x**3 - 4*x + 1 fonksiyonu için [0, 1] aralığında kök bulun.",
            func_expr="x**3 - 4*x + 1",
            derivative_expr=None,
            params={"a": 0.0, "b": 1.0},
            tolerance=1e-5,
            max_iter=6,
            true_root=0.2541016884,
            notes="Regula-Falsi yönteminde uç noktalar güncellenirken dikkat edin.",
        ),
        ExamQuestion(
            description="f(x) = e^{-x} - x fonksiyonu için [0, 1] aralığında kök bulun.",
            func_expr="e**(-x) - x",
            derivative_expr=None,
            params={"a": 0.0, "b": 1.0},
            tolerance=1e-6,
            max_iter=7,
            true_root=0.5671432904,
            notes="Denklemin çözümü Lambert W fonksiyonuna dayanır.",
        ),
    ],
    "3": [
        ExamQuestion(
            description="f(x) = e^{-x} - x denklemi için x0 = 0, x1 = 1 başlangıçlarıyla kök bulun.",
            func_expr="e**(-x) - x",
            derivative_expr=None,
            params={"x0": 0.0, "x1": 1.0},
            tolerance=1e-6,
            max_iter=7,
            true_root=0.5671432904,
            notes="Secant yöntemi türev istemeden hızlı yakınsar.",
        ),
        ExamQuestion(
            description="f(x) = x**2 - 2 denklemi için x0 = 1, x1 = 2 başlangıçlarıyla kök bulun.",
            func_expr="x**2 - 2",
            derivative_expr=None,
            params={"x0": 1.0, "x1": 2.0},
            tolerance=1e-6,
            max_iter=6,
            true_root=2**0.5,
            notes="Gerçek kök √2 ≈ 1.41421356'dır.",
        ),
    ],
    "4": [
        ExamQuestion(
            description="f(x) = x**3 - 2*x - 5 denklemi için x0 = 2 başlangıcıyla kök bulun.",
            func_expr="x**3 - 2*x - 5",
            derivative_expr="3*x**2 - 2",
            params={"x0": 2.0},
            tolerance=1e-6,
            max_iter=6,
            true_root=2.0945514815,
            notes="Türevi sıfıra yaklaşmıyor, Newton hızlı yakınlar.",
        ),
        ExamQuestion(
            description="f(x) = cos(x) - x denklemi için x0 = 0.7 başlangıcıyla kök bulun.",
            func_expr="cos(x) - x",
            derivative_expr="-sin(x) - 1",
            params={"x0": 0.7},
            tolerance=1e-6,
            max_iter=6,
            true_root=0.7390851332,
            notes="Newton yöntemi için iyi bir başlangıç.",
        ),
    ],
}


def select_method() -> str:
    labels = {key: value["label"] for key, value in METHOD_CATALOG.items()}
    print("\nHangi yöntemle sınav sorusu çözmek istersiniz?")
    return choose_from_dict(labels)


def pick_question(method_choice: str) -> ExamQuestion:
    return random.choice(QUESTION_BANK[method_choice])


def run_exam_mode() -> None:
    method_choice = select_method()
    question = pick_question(method_choice)
    print("\n--- SORU ---")
    print(question.description)
    if question.notes:
        print(f"Not: {question.notes}")
    interval_text = build_interval_text(question.params)
    if interval_text:
        print(interval_text)
    print("Önerilen başlangıç değerleri:")
    for param_name, value in question.params.items():
        print(f"  {param_name} = {format_error(value)}")
    print(f"Önerilen tolerans: {format_error(question.tolerance)}")
    print(f"Maksimum iterasyon: {question.max_iter}")

    if ask_yes_no("Önerilen toleransı kullanmak ister misiniz?"):
        tol = question.tolerance
    else:
        tol = ask_float("Kendi toleransınız: ")

    if ask_yes_no("Önerilen iterasyon sınırını kullanmak ister misiniz?"):
        max_iter = question.max_iter
    else:
        user_limit = ask_int(
            "Maksimum iterasyon sayısı (0 = varsayılan sınıra kadar): ",
            allow_zero=True,
            minimum=1,
        )
        max_iter = determine_max_iterations(user_limit)

    func = build_function(question.func_expr)
    derivative = (
        build_function(question.derivative_expr) if question.derivative_expr else None
    )

    try:
        records = run_method(
            method_choice,
            func,
            derivative=derivative,
            tol=tol,
            max_iter=max_iter,
            true_root=question.true_root,
            params=question.params,
        )
        display_iterations(records)
    except ValueError as exc:
        print(f"Hata: {exc}")


def build_interval_text(params: Dict[str, float]) -> Optional[str]:
    if "a" in params and "b" in params:
        return (
            f"Önerilen aralık: [{format_error(params['a'])}, "
            f"{format_error(params['b'])}]"
        )
    if "x0" in params and "x1" in params:
        return (
            f"Önerilen başlangıç aralığı: [{format_error(params['x0'])}, "
            f"{format_error(params['x1'])}]"
        )
    if "x0" in params:
        return f"Önerilen başlangıç noktası: x0 = {format_error(params['x0'])}"
    return None

