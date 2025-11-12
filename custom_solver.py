"""
Seçenek 1: Kullanıcının kendi fonksiyonunu ve parametrelerini girerek çözüm üretmesi.
"""

from __future__ import annotations

import random
from typing import Callable, Dict, Optional, Tuple

from function_repository import SAMPLE_FUNCTIONS, build_function
from prompt_utils import ask_float, ask_int, ask_yes_no, choose_from_dict, prompt_input
from root_methods import (
    METHOD_CATALOG,
    determine_max_iterations,
    display_iterations,
    run_method,
)


def ask_method() -> str:
    print("\nHangi yöntemi kullanmak istiyorsunuz?")
    method_labels = {key: value["label"] for key, value in METHOD_CATALOG.items()}
    return choose_from_dict(method_labels)


def ask_function() -> Tuple[Callable[[float], float], Optional[Callable[[float], float]]]:
    print("Fonksiyonu nasıl belirlemek istersiniz?")
    options = {
        "1": "Kendim gireceğim",
        "2": "Hazır örneklerden rastgele seçim",
        "3": "Hazır örneklerden manuel seçim",
    }
    choice = choose_from_dict(options, prompt="Seçim: ")
    if choice == "1":
        func_expr = prompt_input("f(x) = ")
        derivative = None
        if ask_yes_no("Türevi de girmek ister misiniz? (Newton yöntemi için gerekli)"):
            df_expr = prompt_input("f'(x) = ")
            derivative = build_function(df_expr)
        return build_function(func_expr), derivative
    if choice == "2":
        key = random.choice(list(SAMPLE_FUNCTIONS))
        func_expr, df_expr = SAMPLE_FUNCTIONS[key]
        print(f"Seçilen fonksiyon: f(x) = {func_expr}")
        return build_function(func_expr), build_function(df_expr)
    if choice == "3":
        print("Hazır örnekler:")
        for key, (func_expr, _) in SAMPLE_FUNCTIONS.items():
            print(f"{key}) {func_expr}")
        while True:
            key = prompt_input("Örnek numarası: ").strip()
            if key in SAMPLE_FUNCTIONS:
                func_expr, df_expr = SAMPLE_FUNCTIONS[key]
                return build_function(func_expr), build_function(df_expr)
            print("Geçerli bir örnek numarası girin.")
    raise RuntimeError("Geçersiz seçim.")  # Buraya düşülmesi beklenmiyor


def ask_true_root() -> Optional[float]:
    if ask_yes_no("Gerçek kökü biliyor musunuz?"):
        return ask_float("Gerçek kök: ")
    return None


def run_custom_solver() -> None:
    func, derivative = ask_function()
    method_choice = ask_method()
    tol = ask_float("Bağıl hata için tolerans (örn 1e-6): ")
    user_max_iter = ask_int(
        "Maksimum iterasyon sayısı (0 = yaklaşık kök bulunana kadar): ",
        allow_zero=True,
        minimum=1,
    )
    max_iter = determine_max_iterations(user_max_iter)
    true_root = ask_true_root()

    try:
        params: Dict[str, float] = {}
        needed_params = METHOD_CATALOG[method_choice]["parameters"]
        for param in needed_params:
            label = {
                "a": "Kapalı aralığın sol ucu (a): ",
                "b": "Kapalı aralığın sağ ucu (b): ",
                "x0": "Başlangıç tahmini x0: ",
                "x1": "İkinci tahmin x1: ",
            }.get(param, f"{param}: ")
            params[param] = ask_float(label)

        if method_choice == "4" and derivative is None:
            df_expr = prompt_input(
                "Newton yöntemi için türevi girmelisiniz.\n"
                "f'(x) = "
            )
            derivative = build_function(df_expr)

        records = run_method(
            method_choice,
            func,
            derivative=derivative,
            tol=tol,
            max_iter=max_iter,
            true_root=true_root,
            params=params,
        )
        display_iterations(records)
    except ValueError as exc:
        print(f"Hata: {exc}")

