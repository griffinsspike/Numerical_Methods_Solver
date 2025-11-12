"""
Konsol üzerinden kullanıcı etkileşiminde kullanılan ortak yardımcı fonksiyonlar.
"""

from __future__ import annotations

import sys
from typing import Dict


def prompt_input(message: str) -> str:
    try:
        return input(message)
    except EOFError:
        print("\nGirdi kesildi, çıkılıyor...")
        sys.exit(0)


def ask_float(message: str) -> float:
    while True:
        text = prompt_input(message)
        try:
            return float(text.replace(",", "."))
        except ValueError:
            print("Lütfen sayısal bir değer girin.")


def ask_int(message: str, *, allow_zero: bool = False, minimum: int = 1) -> int:
    while True:
        text = prompt_input(message)
        try:
            value = int(text)
            if value == 0 and allow_zero:
                return value
            if value >= minimum:
                return value
            print(f"En az {minimum} olmalı.")
        except ValueError:
            print("Lütfen bir tam sayı girin.")


def ask_yes_no(message: str) -> bool:
    while True:
        text = prompt_input(message + " (E/H): ").strip().lower()
        if text in {"e", "evet"}:
            return True
        if text in {"h", "hayir", "hayır"}:
            return False
        print("Lütfen E (evet) ya da H (hayır) girin.")


def choose_from_dict(options: Dict[str, str], *, prompt: str = "Seçim: ") -> str:
    for key, label in options.items():
        print(f"{key}) {label}")

    while True:
        choice = prompt_input(prompt).strip()
        if choice in options:
            return choice
        print("Lütfen listeden geçerli bir seçenek girin.")

