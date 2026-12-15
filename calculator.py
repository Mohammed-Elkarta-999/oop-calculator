# المكتبات المطلوبة
import sys
import unittest
from abc import ABC, abstractmethod

try:
    import tkinter as tk
except ImportError:
    tk = None


# خطأ في العملية الحسابية
class CalculatorError(Exception):
    pass


# العملية (كلاس مجرد)
class Operation(ABC):
    symbol = ""

    @abstractmethod
    def execute(self, a, b):
        ...


# الجمع
class Add(Operation):
    symbol = "+"

    def execute(self, a, b):
        return a + b


# الطرح
class Subtract(Operation):
    symbol = "-"

    def execute(self, a, b):
        return a - b


# الضرب
class Multiply(Operation):
    symbol = "×"

    def execute(self, a, b):
        return a * b


# القسمة
class Divide(Operation):
    symbol = "÷"

    def execute(self, a, b):
        if b == 0:
            raise CalculatorError("Cannot divide by zero")
        return a / b


# تنسيق الرقم قبل عرضه
def format_number(x):
    if x == int(x) and abs(x) < 1e15:
        return str(int(x))
    return f"{x:.10g}"


# محرك الآلة الحاسبة (المنطق)
class Calculator:

    def __init__(self):
        self.__operations = {op.symbol: op for op in (Add(), Subtract(), Multiply(), Divide())}
        self.clear()

    @property
    def display(self):
        return self.__current

    @property
    def expression(self):
        return self.__expression

    @property
    def has_error(self):
        return self.__error

    # مسح كل شيء
    def clear(self):
        self.__current = "0"
        self.__stored = None
        self.__operation = None
        self.__expression = ""
        self.__new_entry = False
        self.__error = False

    # إدخال رقم
    def input_digit(self, digit):
        if digit not in "0123456789" or len(digit) != 1:
            raise CalculatorError(f"Invalid digit: {digit!r}")
        if self.__error:
            self.clear()
        if self.__new_entry:
            self.__current, self.__new_entry = digit, False
        elif self.__current == "0":
            self.__current = digit
        elif len(self.__current) < 16:
            self.__current += digit

    # إدخال العلامة العشرية
    def input_decimal(self):
        if self.__error:
            self.clear()
        if self.__new_entry:
            self.__current, self.__new_entry = "0.", False
        elif "." not in self.__current:
            self.__current += "."

    # حذف آخر رقم
    def backspace(self):
        if self.__error or self.__new_entry:
            return
        self.__current = self.__current[:-1]
        if self.__current in ("", "-"):
            self.__current = "0"

    # اختيار العملية (+ - × ÷)
    def set_operator(self, symbol):
        if symbol not in self.__operations:
            raise CalculatorError(f"Unknown operator: {symbol!r}")
        if self.__error:
            return
        value = float(self.__current)
        if self.__operation is not None and not self.__new_entry:
            if not self.__apply(value):
                return
        elif self.__operation is None:
            self.__stored = value
        self.__operation = self.__operations[symbol]
        self.__expression = f"{format_number(self.__stored)} {symbol}"
        self.__current = format_number(self.__stored)
        self.__new_entry = True

    # حساب النتيجة
    def equals(self):
        if self.__error or self.__operation is None:
            return
        value = float(self.__current)
        left, symbol = self.__stored, self.__operation.symbol
        if self.__apply(value):
            self.__expression = f"{format_number(left)} {symbol} {format_number(value)} ="
            self.__current = format_number(self.__stored)
            self.__stored, self.__operation = None, None
            self.__new_entry = True

    # تنفيذ العملية المعلقة
    def __apply(self, value):
        try:
            self.__stored = self.__operation.execute(self.__stored, value)
            return True
        except CalculatorError as e:
            self.clear()
            self.__current, self.__expression, self.__error = "Error", str(e), True
            return False


# الواجهة الرسومية
class CalculatorGUI:
    LAYOUT = [
        ("C", 0, 0, 1, 1), ("⌫", 0, 1, 1, 1), ("÷", 0, 2, 1, 1), ("×", 0, 3, 1, 1),
        ("7", 1, 0, 1, 1), ("8", 1, 1, 1, 1), ("9", 1, 2, 1, 1), ("-", 1, 3, 1, 1),
        ("4", 2, 0, 1, 1), ("5", 2, 1, 1, 1), ("6", 2, 2, 1, 1), ("+", 2, 3, 1, 1),
        ("1", 3, 0, 1, 1), ("2", 3, 1, 1, 1), ("3", 3, 2, 1, 1), ("=", 3, 3, 2, 1),
        ("0", 4, 0, 1, 2), (".", 4, 2, 1, 1),
    ]
    KEYS = {"*": "×", "/": "÷", "+": "+", "-": "-"}

    def __init__(self, root, calculator=None):
        self.calc = calculator or Calculator()
        self.root = root
        root.title("Calculator")
        root.resizable(False, False)

        self.expr_label = tk.Label(root, anchor="e", font=("Arial", 12), fg="gray", padx=10)
        self.expr_label.grid(row=0, column=0, sticky="ew")
        self.disp_label = tk.Label(root, anchor="e", font=("Arial", 30, "bold"), padx=10, width=14)
        self.disp_label.grid(row=1, column=0, sticky="ew")

        pad = tk.Frame(root, padx=6, pady=6)
        pad.grid(row=2, column=0)
        for text, r, c, rs, cs in self.LAYOUT:
            tk.Button(pad, text=text, font=("Arial", 18), width=4 * cs - (cs - 1), height=1,
                      command=lambda t=text: self.press(t)).grid(
                row=r, column=c, rowspan=rs, columnspan=cs, sticky="nsew", padx=2, pady=2)

        root.bind("<Key>", self.on_key)
        self.refresh()

    # التعامل مع ضغط الأزرار
    def press(self, text):
        if text.isdigit():
            self.calc.input_digit(text)
        elif text == ".":
            self.calc.input_decimal()
        elif text == "C":
            self.calc.clear()
        elif text == "⌫":
            self.calc.backspace()
        elif text == "=":
            self.calc.equals()
        else:
            self.calc.set_operator(text)
        self.refresh()

    # دعم الكيبورد
    def on_key(self, event):
        ch = event.char
        if ch.isdigit() or ch == ".":
            self.press(ch)
        elif ch in self.KEYS:
            self.press(self.KEYS[ch])
        elif event.keysym in ("Return", "KP_Enter") or ch == "=":
            self.press("=")
        elif event.keysym == "BackSpace":
            self.press("⌫")
        elif event.keysym == "Escape":
            self.press("C")

    # تحديث الشاشة
    def refresh(self):
        self.expr_label.config(text=self.calc.expression)
        self.disp_label.config(text=self.calc.display,
                               fg="red" if self.calc.has_error else "black")


# تشغيل مجموعة أزرار على الآلة
def run(*keys):
    c = Calculator()
    for k in keys:
        if k.isdigit(): c.input_digit(k)
        elif k == ".": c.input_decimal()
        elif k == "C": c.clear()
        elif k == "<": c.backspace()
        elif k == "=": c.equals()
        else: c.set_operator(k)
    return c


# اختبارات العمليات
class TestOperations(unittest.TestCase):
    def test_add(self): self.assertEqual(Add().execute(2, 3), 5)
    def test_subtract(self): self.assertEqual(Subtract().execute(2, 5), -3)
    def test_multiply(self): self.assertEqual(Multiply().execute(4, 2.5), 10)
    def test_divide(self): self.assertEqual(Divide().execute(9, 3), 3)
    def test_divide_by_zero(self):
        with self.assertRaises(CalculatorError): Divide().execute(1, 0)
    def test_zero_cases(self):
        self.assertEqual(Add().execute(0, 0), 0)
        self.assertEqual(Multiply().execute(0, 99), 0)
        self.assertEqual(Divide().execute(0, 5), 0)
    def test_abstract(self):
        with self.assertRaises(TypeError): Operation()
    def test_polymorphism(self):
        results = [op.execute(6, 3) for op in (Add(), Subtract(), Multiply(), Divide())]
        self.assertEqual(results, [9, 3, 18, 2])


# اختبارات الآلة الحاسبة
class TestCalculator(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(run("1", "2", "+", "3", "=").display, "15")

    def test_each_operator(self):
        self.assertEqual(run("9", "-", "4", "=").display, "5")
        self.assertEqual(run("6", "×", "7", "=").display, "42")
        self.assertEqual(run("8", "÷", "4", "=").display, "2")

    def test_chained(self):
        self.assertEqual(run("2", "+", "3", "+", "4", "=").display, "9")

    def test_chain_shows_intermediate(self):
        self.assertEqual(run("2", "+", "3", "×").display, "5")

    def test_consecutive_operators_replace(self):
        self.assertEqual(run("5", "+", "×", "3", "=").display, "15")

    def test_division_by_zero(self):
        c = run("5", "÷", "0", "=")
        self.assertTrue(c.has_error)
        self.assertEqual(c.display, "Error")

    def test_recover_after_error(self):
        c = run("5", "÷", "0", "=")
        c.input_digit("7")
        self.assertFalse(c.has_error)
        self.assertEqual(c.display, "7")

    def test_decimal(self):
        self.assertEqual(run("1", ".", "5", "+", "2", ".", "5", "=").display, "4")

    def test_float_precision(self):
        self.assertEqual(run("0", ".", "1", "+", "0", ".", "2", "=").display, "0.3")

    def test_double_decimal_ignored(self):
        self.assertEqual(run("1", ".", ".", "5").display, "1.5")

    def test_start_with_decimal(self):
        self.assertEqual(run(".", "5").display, "0.5")

    def test_leading_zeros(self):
        self.assertEqual(run("0", "0", "7").display, "7")

    def test_backspace(self):
        self.assertEqual(run("1", "2", "3", "<").display, "12")
        self.assertEqual(run("5", "<").display, "0")

    def test_clear(self):
        c = run("5", "+", "3", "C")
        self.assertEqual((c.display, c.expression), ("0", ""))

    def test_negative_result(self):
        self.assertEqual(run("3", "-", "8", "=").display, "-5")

    def test_continue_after_equals(self):
        self.assertEqual(run("2", "+", "3", "=", "×", "4", "=").display, "20")

    def test_new_number_after_equals(self):
        self.assertEqual(run("2", "+", "3", "=", "9").display, "9")

    def test_equals_without_operator(self):
        self.assertEqual(run("4", "=").display, "4")

    def test_expression_text(self):
        self.assertEqual(run("2", "+", "3", "=").expression, "2 + 3 =")

    def test_invalid_input(self):
        c = Calculator()
        with self.assertRaises(CalculatorError): c.input_digit("a")
        with self.assertRaises(CalculatorError): c.set_operator("^")

    def test_encapsulation(self):
        c = Calculator()
        self.assertFalse(hasattr(c, "current"))
        with self.assertRaises(AttributeError): c.display = "99"

    def test_format_number(self):
        self.assertEqual(format_number(5.0), "5")
        self.assertEqual(format_number(2.5), "2.5")


# نقطة التشغيل
if __name__ == "__main__":
    if "--test" in sys.argv:
        unittest.main(argv=[sys.argv[0]], verbosity=2)
    elif tk is None:
        raise SystemExit("tkinter is not installed (Linux: sudo apt install python3-tk)")
    else:
        window = tk.Tk()
        CalculatorGUI(window)
        window.mainloop()
