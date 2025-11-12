"""
Ana giriş noktası: kullanıcıya üç moddan birini seçtirir.
"""

from __future__ import annotations

from custom_solver import run_custom_solver
from exam_prep import run_exam_mode
from prompt_utils import choose_from_dict, prompt_input
from study_mode import run_study_mode


MAIN_MENU = {
    "1": "Denklem çözdüreceğim",
    "2": "Sınava hazırlık sorularını çözeceğim",
    "3": "Konu çalışacağım",
    "0": "Çıkış",
}


def main() -> None:
    print("=== Sayısal Yöntemler Çalışma Platformu ===")
    while True:
        print("\nBir seçenek belirleyin:")
        choice = choose_from_dict(MAIN_MENU)
        if choice == "1":
            run_custom_solver()
        elif choice == "2":
            run_exam_mode()
        elif choice == "3":
            run_study_mode()
        elif choice == "0":
            print("Görüşmek üzere!")
            return
        else:
            print("Geçersiz seçim.")

        prompt_input("\nMenüye dönmek için Enter'a basın...")


if __name__ == "__main__":
    main()

