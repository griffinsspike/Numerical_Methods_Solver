"""
Basit grafik arayüz: kullanıcıların üç çalışma moduna (özel çözüm, sınav pratiği,
konu çalışması) görsel olarak erişmesini sağlar.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText
from typing import Dict

try:
    import sympy as sp
except ImportError:  # pragma: no cover
    sp = None

from exam_prep import QUESTION_BANK
from function_repository import SAMPLE_FUNCTIONS, build_function
from root_methods import (
    METHOD_CATALOG,
    determine_max_iterations,
    format_error,
    run_method,
)
from study_mode import TUTORIALS, MethodExample


def format_iterations(records) -> str:
    if not records:
        return "Iterasyon yapılmadı."
    lines = []
    header = f"{'k':>3} | {'x_k':>12} | {'Bağıl Hata':>18} | {'Gerçek Hata':>18}"
    lines.append(header)
    lines.append("-" * len(header))
    for rec in records:
        lines.append(
            f"{rec.index:3d} | {rec.approximation:12.6f} | "
            f"{format_error(rec.relative_error):>18} | "
            f"{format_error(rec.true_error):>18}"
        )
    return "\n".join(lines)


def build_interval_text(params: Dict[str, float]) -> str | None:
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


class NumericalMethodsApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Sayısal Yöntemler Çalışma Platformu")
        self.geometry("960x640")
        self.minsize(820, 560)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        custom_frame = ttk.Frame(notebook, padding=12)
        exam_frame = ttk.Frame(notebook, padding=12)
        study_frame = ttk.Frame(notebook, padding=12)

        notebook.add(custom_frame, text="Denklem Çöz")
        notebook.add(exam_frame, text="Sınav Pratiği")
        notebook.add(study_frame, text="Konu Çalış")

        self._build_custom_tab(custom_frame)
        self._build_exam_tab(exam_frame)
        self._build_study_tab(study_frame)

    # ------------------------------------------------------------------ #
    # TAB 1: ÖZEL ÇÖZÜM                                                  #
    # ------------------------------------------------------------------ #

    def _build_custom_tab(self, frame: ttk.Frame) -> None:
        form = ttk.Frame(frame)
        form.pack(side="top", fill="x")

        # Fonksiyon girişleri
        ttk.Label(form, text="f(x) ifadesi:").grid(row=0, column=0, sticky="w")
        self.func_expr_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.func_expr_var, width=40).grid(
            row=0, column=1, sticky="ew"
        )

        ttk.Label(form, text="f'(x) ifadesi (Newton-Raphson yöntemi için):").grid(
            row=1, column=0, sticky="w"
        )
        self.derivative_expr_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.derivative_expr_var, width=40).grid(
            row=1, column=1, sticky="ew"
        )
        ttk.Button(
            form, text="Türevi Hesapla", command=self._compute_derivative
        ).grid(row=1, column=2, padx=(16, 4), sticky="w")

        ttk.Label(form, text="Hazır örnek:").grid(row=0, column=2, padx=(16, 4))
        self.sample_var = tk.StringVar()
        sample_combo = ttk.Combobox(
            form,
            textvariable=self.sample_var,
            values=[f"{key}) {expr}" for key, (expr, _) in SAMPLE_FUNCTIONS.items()],
            state="readonly",
            width=32,
        )
        sample_combo.grid(row=0, column=3, sticky="ew")
        sample_combo.bind("<<ComboboxSelected>>", self._on_sample_selected)

        # Yöntem seçimi
        ttk.Label(form, text="Yöntem:").grid(row=2, column=0, sticky="w", pady=(12, 0))
        self.method_var = tk.StringVar(value="1")
        method_combo = ttk.Combobox(
            form,
            textvariable=self.method_var,
            values=[f"{key}) {val['label']}" for key, val in METHOD_CATALOG.items()],
            state="readonly",
            width=32,
        )
        method_combo.grid(row=2, column=1, sticky="w", pady=(12, 0))
        method_combo.bind("<<ComboboxSelected>>", self._update_param_fields)

        # Parametre alanları (dinamik)
        self.param_entries = {}
        params_frame = ttk.Frame(form)
        params_frame.grid(row=3, column=0, columnspan=4, sticky="ew", pady=(12, 0))
        for idx, param in enumerate(["a", "b", "x0", "x1"]):
            label = ttk.Label(params_frame, text=f"{param}:")
            entry = ttk.Entry(params_frame, width=12)
            self.param_entries[param] = (label, entry)
            label.grid(row=0, column=idx * 2, sticky="e", padx=(0, 4))
            entry.grid(row=0, column=idx * 2 + 1, sticky="w", padx=(0, 12))
        self._update_param_fields()

        # Tolerans, iterasyon, gerçek kök
        ttk.Label(form, text="Tolerans:").grid(row=4, column=0, sticky="w", pady=(12, 0))
        self.tol_var = tk.StringVar(value="0.0001")
        ttk.Entry(form, textvariable=self.tol_var, width=12).grid(
            row=4, column=1, sticky="w", pady=(12, 0)
        )

        ttk.Label(form, text="Maks iterasyon (0=otomatik):").grid(
            row=4, column=2, sticky="e", pady=(12, 0)
        )
        self.iter_var = tk.StringVar(value="0")
        ttk.Entry(form, textvariable=self.iter_var, width=12).grid(
            row=4, column=3, sticky="w", pady=(12, 0)
        )

        ttk.Label(form, text="Gerçek kök (opsiyonel):").grid(
            row=5, column=0, sticky="w", pady=(6, 0)
        )
        self.true_root_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.true_root_var, width=12).grid(
            row=5, column=1, sticky="w", pady=(6, 0)
        )

        run_button = ttk.Button(frame, text="Çözümü Hesapla", command=self._run_custom)
        run_button.pack(pady=10)

        self.custom_output = ScrolledText(frame, height=20)
        self.custom_output.pack(fill="both", expand=True)

    def _on_sample_selected(self, event=None) -> None:
        selected = self.sample_var.get()
        key = selected.split(")")[0] if ")" in selected else None
        if key and key in SAMPLE_FUNCTIONS:
            func_expr, df_expr = SAMPLE_FUNCTIONS[key]
            self.func_expr_var.set(func_expr)
            self.derivative_expr_var.set(df_expr)

    def _update_param_fields(self, event=None) -> None:
        method_key = self.method_var.get().split(")")[0]
        if method_key not in METHOD_CATALOG:
            method_key = "1"
        needed = METHOD_CATALOG[method_key]["parameters"]
        for param, (label, entry) in self.param_entries.items():
            if param in needed:
                label.grid()
                entry.grid()
            else:
                label.grid_remove()
                entry.grid_remove()

    def _run_custom(self) -> None:
        func_expr = self.func_expr_var.get().strip()
        if not func_expr:
            messagebox.showerror("Hata", "Fonksiyon ifadesi boş olamaz.")
            return
        method_key = self.method_var.get().split(")")[0]
        try:
            func = build_function(func_expr)
        except Exception as exc:
            messagebox.showerror("Hata", f"Fonksiyon oluşturulamadı:\n{exc}")
            return

        derivative = None
        derivative_expr = self.derivative_expr_var.get().strip()
        if derivative_expr:
            try:
                derivative = build_function(derivative_expr)
            except Exception as exc:
                messagebox.showerror("Hata", f"Türev fonksiyonu oluşturulamadı:\n{exc}")
                return
        elif method_key == "4":
            messagebox.showerror(
                "Hata", "Newton yöntemi için türev fonksiyonunu girmelisiniz."
            )
            return

        params = {}
        for param in METHOD_CATALOG[method_key]["parameters"]:
            entry = self.param_entries[param][1]
            text = entry.get().strip().replace(",", ".")
            if not text:
                messagebox.showerror("Hata", f"{param} parametresini girin.")
                return
            try:
                params[param] = float(text)
            except ValueError:
                messagebox.showerror("Hata", f"{param} için sayısal değer girin.")
                return

        try:
            tol = float(self.tol_var.get().strip().replace(",", "."))
        except ValueError:
            messagebox.showerror("Hata", "Tolerans sayısal olmalı.")
            return
        try:
            user_iter = int(self.iter_var.get().strip())
        except ValueError:
            messagebox.showerror("Hata", "Iterasyon sayısı tam sayı olmalı.")
            return
        max_iter = determine_max_iterations(user_iter)

        true_root = None
        true_text = self.true_root_var.get().strip()
        if true_text:
            try:
                true_root = float(true_text.replace(",", "."))
            except ValueError:
                messagebox.showerror("Hata", "Gerçek kök sayısal olmalı.")
                return

        try:
            records = run_method(
                method_key,
                func,
                derivative=derivative,
                tol=tol,
                max_iter=max_iter,
                true_root=true_root,
                params=params,
            )
        except Exception as exc:
            messagebox.showerror("Hata", str(exc))
            return

        self.custom_output.delete("1.0", "end")
        self.custom_output.insert("end", format_iterations(records))

    def _compute_derivative(self) -> None:
        if sp is None:
            messagebox.showerror(
                "Eksik Kütüphane",
                "Türev hesaplamak için 'sympy' kütüphanesi gerekir.\n"
                "Lütfen 'pip install sympy' komutuyla yükleyip tekrar deneyin.",
            )
            return

        expr_text = self.func_expr_var.get().strip()
        if not expr_text:
            messagebox.showwarning("Uyarı", "Önce f(x) ifadesini girin.")
            return

        try:
            x = sp.symbols("x")
            sym_expr = sp.sympify(expr_text, locals={"e": sp.E})
            derivative = sp.diff(sym_expr, x)
            derivative = sp.simplify(derivative.rewrite(sp.E))
            derivative_str = str(derivative).replace("E", "e")
            self.derivative_expr_var.set(derivative_str)
        except Exception as exc:  # pragma: no cover
            messagebox.showerror("Hata", f"Türev hesaplanamadı:\n{exc}")

    # ------------------------------------------------------------------ #
    # TAB 2: SINAV PRATİĞİ                                               #
    # ------------------------------------------------------------------ #

    def _build_exam_tab(self, frame: ttk.Frame) -> None:
        control = ttk.Frame(frame)
        control.pack(fill="x")

        ttk.Label(control, text="Yöntem:").grid(row=0, column=0, sticky="w")
        self.exam_method_var = tk.StringVar(value="1")
        exam_method_combo = ttk.Combobox(
            control,
            textvariable=self.exam_method_var,
            values=[f"{key}) {val['label']}" for key, val in METHOD_CATALOG.items()],
            state="readonly",
            width=32,
        )
        exam_method_combo.grid(row=0, column=1, sticky="w")

        ttk.Button(
            control, text="Yeni Soru", command=self._generate_exam_question
        ).grid(row=0, column=2, padx=12)

        self.exam_tol_var = tk.StringVar(value="")
        ttk.Label(control, text="Tolerans (boş=önerilen):").grid(
            row=1, column=0, sticky="w", pady=(8, 0)
        )
        ttk.Entry(control, textvariable=self.exam_tol_var, width=12).grid(
            row=1, column=1, sticky="w", pady=(8, 0)
        )

        self.exam_iter_var = tk.StringVar(value="")
        ttk.Label(control, text="Maks iterasyon (boş=önerilen):").grid(
            row=1, column=2, sticky="e", pady=(8, 0)
        )
        ttk.Entry(control, textvariable=self.exam_iter_var, width=12).grid(
            row=1, column=3, sticky="w", pady=(8, 0)
        )

        ttk.Button(control, text="Soruyu Çöz", command=self._solve_exam_question).grid(
            row=2, column=0, columnspan=4, pady=(12, 0)
        )

        self.exam_question_text = ScrolledText(frame, height=10)
        self.exam_question_text.pack(fill="both", expand=True, pady=(10, 4))

        self.exam_output = ScrolledText(frame, height=10)
        self.exam_output.pack(fill="both", expand=True)

        self.current_question: MethodExample | None = None

    def _generate_exam_question(self) -> None:
        method_key = self.exam_method_var.get().split(")")[0]
        questions = QUESTION_BANK.get(method_key)
        if not questions:
            messagebox.showinfo("Bilgi", "Bu yöntem için kayıtlı soru yok.")
            return

        import random

        question = random.choice(questions)
        self.current_question = MethodExample(
            description=question.description,
            func_expr=question.func_expr,
            derivative_expr=question.derivative_expr,
            params=question.params,
            tolerance=question.tolerance,
            max_iter=question.max_iter,
            true_root=question.true_root,
        )

        interval_text = build_interval_text(question.params)
        text = [
            "Soru:",
            question.description,
            "",
        ]
        if interval_text:
            text.append(interval_text)
            text.append("")
        text.append("Önerilen başlangıç değerleri:")
        for k, v in question.params.items():
            text.append(f"  {k} = {format_error(v)}")
        text.append(f"Tolerans: {format_error(question.tolerance)}")
        text.append(f"Maks iterasyon: {question.max_iter}")
        if question.notes:
            text.append("")
            text.append(f"Not: {question.notes}")

        self.exam_question_text.delete("1.0", "end")
        self.exam_question_text.insert("end", "\n".join(text))
        self.exam_output.delete("1.0", "end")

    def _solve_exam_question(self) -> None:
        if not self.current_question:
            messagebox.showwarning("Uyarı", "Önce bir soru seçin.")
            return

        question = self.current_question
        method_key = self.exam_method_var.get().split(")")[0]

        tol_text = self.exam_tol_var.get().strip()
        iter_text = self.exam_iter_var.get().strip()
        tol = question.tolerance
        if tol_text:
            try:
                tol = float(tol_text.replace(",", "."))
            except ValueError:
                messagebox.showerror("Hata", "Tolerans sayısal olmalı.")
                return
        max_iter = question.max_iter
        if iter_text:
            try:
                user_iter = int(iter_text)
            except ValueError:
                messagebox.showerror("Hata", "Maks iterasyon tam sayı olmalı.")
                return
            max_iter = determine_max_iterations(user_iter)

        func = build_function(question.func_expr)
        derivative = (
            build_function(question.derivative_expr)
            if question.derivative_expr
            else None
        )

        try:
            records = run_method(
                method_key,
                func,
                derivative=derivative,
                tol=tol,
                max_iter=max_iter,
                true_root=question.true_root,
                params=question.params,
            )
        except Exception as exc:
            messagebox.showerror("Hata", str(exc))
            return

        self.exam_output.delete("1.0", "end")
        self.exam_output.insert("end", format_iterations(records))

    # ------------------------------------------------------------------ #
    # TAB 3: KONU ÇALIŞ                                                  #
    # ------------------------------------------------------------------ #

    def _build_study_tab(self, frame: ttk.Frame) -> None:
        top = ttk.Frame(frame)
        top.pack(fill="x")

        ttk.Label(top, text="Yöntem:").grid(row=0, column=0, sticky="w")
        self.study_method_var = tk.StringVar(value="1")
        study_combo = ttk.Combobox(
            top,
            textvariable=self.study_method_var,
            values=[f"{key}) {val['label']}" for key, val in METHOD_CATALOG.items()],
            state="readonly",
            width=32,
        )
        study_combo.grid(row=0, column=1, sticky="w")
        study_combo.bind("<<ComboboxSelected>>", self._update_study_content)

        ttk.Button(
            top, text="Örneği Çalıştır", command=self._run_study_example
        ).grid(row=0, column=2, padx=12)

        self.study_steps = ScrolledText(frame, height=12)
        self.study_steps.pack(fill="both", expand=True, pady=(8, 4))

        self.study_output = ScrolledText(frame, height=12)
        self.study_output.pack(fill="both", expand=True)

        self._update_study_content()

    def _update_study_content(self, event=None) -> None:
        method_key = self.study_method_var.get().split(")")[0]
        tutorial = TUTORIALS.get(method_key)
        if not tutorial:
            self.study_steps.delete("1.0", "end")
            self.study_steps.insert("end", "Bu yöntem için içerik bulunamadı.")
            return

        lines = ["Adım adım anlatım:"]
        for idx, step in enumerate(tutorial.steps, start=1):
            lines.append(f"{idx}. {step}")
        lines.append("")
        lines.append("Örnek problem:")
        lines.append(tutorial.example.description)
        self.study_steps.delete("1.0", "end")
        self.study_steps.insert("end", "\n".join(lines))
        self.study_output.delete("1.0", "end")

    def _run_study_example(self) -> None:
        method_key = self.study_method_var.get().split(")")[0]
        tutorial = TUTORIALS.get(method_key)
        if not tutorial:
            messagebox.showinfo("Bilgi", "Bu yöntem için örnek bulunamadı.")
            return

        example = tutorial.example
        func = build_function(example.func_expr)
        derivative = (
            build_function(example.derivative_expr)
            if example.derivative_expr
            else None
        )

        try:
            records = run_method(
                method_key,
                func,
                derivative=derivative,
                tol=example.tolerance,
                max_iter=example.max_iter,
                true_root=example.true_root,
                params=example.params,
            )
        except Exception as exc:
            messagebox.showerror("Hata", str(exc))
            return

        self.study_output.delete("1.0", "end")
        self.study_output.insert("end", format_iterations(records))


if __name__ == "__main__":
    app = NumericalMethodsApp()
    app.mainloop()

