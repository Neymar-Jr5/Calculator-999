
import ast
import math
import operator

from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.properties import ListProperty
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup


# ==========================================
# COLORS
# ==========================================

BLACK = (0.02, 0.02, 0.025, 1)
DARK = (0.13, 0.13, 0.14, 1)
GRAY = (0.32, 0.32, 0.34, 1)
LIGHT_GRAY = (0.65, 0.65, 0.67, 1)
ORANGE = (1.0, 0.62, 0.04, 1)
WHITE = (1, 1, 1, 1)


# ==========================================
# CIRCULAR BUTTON
# ==========================================

class CircleButton(Button):

    btn_color = ListProperty(DARK)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)

        self.color = WHITE
        self.font_size = dp(20)
        self.bold = False

        with self.canvas.before:
            self.fill_color = Color(rgba=self.btn_color)
            self.circle = Ellipse()

        with self.canvas.after:
            self.border_color = Color(1, 1, 1, 0.06)
            self.circle_border = Line(
                circle=(0, 0, 1),
                width=dp(0.7)
            )

        self.bind(
            pos=self.update_circle,
            size=self.update_circle,
            btn_color=self.update_color
        )

    def update_circle(self, *args):

        diameter = min(self.width, self.height)

        self.circle.pos = (
            self.center_x - diameter / 2,
            self.center_y - diameter / 2
        )

        self.circle.size = (diameter, diameter)

        self.circle_border.circle = (
            self.center_x,
            self.center_y,
            diameter / 2
        )

    def update_color(self, *args):
        self.fill_color.rgba = self.btn_color


# ==========================================
# PILL BUTTON
# ==========================================

class PillButton(Button):

    btn_color = ListProperty(DARK)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)

        self.color = WHITE
        self.font_size = dp(21)

        with self.canvas.before:
            self.fill_color = Color(rgba=self.btn_color)
            self.shape = RoundedRectangle(
                radius=[dp(35)]
            )

        self.bind(
            pos=self.update_shape,
            size=self.update_shape,
            btn_color=self.update_color
        )

    def update_shape(self, *args):
        self.shape.pos = self.pos
        self.shape.size = self.size
        self.shape.radius = [self.height / 2]

    def update_color(self, *args):
        self.fill_color.rgba = self.btn_color


# ==========================================
# MAIN APP
# ==========================================

class CalculatorApp(App):

    def build(self):

        Window.clearcolor = BLACK

        self.expression = ""
        self.degree_mode = True
        self.current_mode = "basic"

        self.root_layout = BoxLayout(
            orientation="vertical",
            padding=[dp(10), dp(7)],
            spacing=dp(5)
        )

        # HEADER

        header = BoxLayout(
            size_hint_y=None,
            height=dp(48),
            spacing=dp(12)
        )

        self.menu_button = CircleButton(
            text="≡",
            btn_color=DARK,
            size_hint=(None, None),
            size=(dp(43), dp(43)),
            font_size=dp(27)
        )

        self.menu_button.bind(
            on_press=self.open_menu
        )

        header.add_widget(self.menu_button)

        self.header_title = Label(
            text="Calculator",
            color=WHITE,
            font_size=dp(19),
            bold=True,
            halign="left",
            valign="middle"
        )

        header.add_widget(self.header_title)
        self.root_layout.add_widget(header)

        # BODY

        self.body = BoxLayout(
            orientation="vertical"
        )

        self.root_layout.add_widget(self.body)

        self.calculator_view = self.create_calculator()
        self.converter_view = self.create_converter()

        self.body.add_widget(self.calculator_view)

        return self.root_layout

    # ==========================================
    # CALCULATOR VIEW
    # ==========================================

    def create_calculator(self):

        view = BoxLayout(
            orientation="vertical",
            spacing=dp(5)
        )

        # DISPLAY

        display_box = BoxLayout(
            size_hint_y=None,
            height=dp(115),
            padding=[dp(8), dp(5)]
        )

        self.display = Label(
            text="0",
            color=WHITE,
            font_size=dp(43),
            halign="right",
            valign="bottom",
            shorten=True,
            shorten_from="left"
        )

        self.display.bind(
            size=lambda obj, value:
            setattr(obj, "text_size", value)
        )

        display_box.add_widget(self.display)
        view.add_widget(display_box)

        # SCIENTIFIC PANEL

        self.scientific_panel = GridLayout(
            cols=4,
            rows=4,
            spacing=dp(4),
            padding=dp(2),
            size_hint_y=None,
            height=0,
            opacity=0
        )

        science_buttons = [
            "sin", "cos", "tan", "√",
            "log", "ln", "x²", "xʸ",
            "1/x", "n!", "π", "e",
            "(", ")", "DEG", "RAD"
        ]

        self.degree_button = None
        self.rad_button = None

        for char in science_buttons:

            btn = self.make_science_button(char)

            if char == "DEG":
                self.degree_button = btn

            if char == "RAD":
                self.rad_button = btn

            self.scientific_panel.add_widget(btn)

        view.add_widget(self.scientific_panel)

        self.update_angle_buttons()

        # BASIC KEYPAD

        keypad = BoxLayout(
            orientation="vertical",
            spacing=dp(7),
            padding=[dp(2), dp(4)]
        )

        rows = [
            ["AC", "+/-", "%", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"]
        ]

        for row in rows:

            row_box = BoxLayout(
                spacing=dp(7),
                size_hint_y=1
            )

            for char in row:
                row_box.add_widget(
                    self.make_basic_button(char)
                )

            keypad.add_widget(row_box)

        # ZERO ROW

        last_row = BoxLayout(
            spacing=dp(7),
            size_hint_y=1
        )

        zero = PillButton(
            text="0",
            btn_color=DARK,
            size_hint_x=2
        )

        zero.bind(on_press=self.button_pressed)
        last_row.add_widget(zero)

        last_row.add_widget(
            self.make_basic_button(".")
        )

        last_row.add_widget(
            self.make_basic_button("=")
        )

        keypad.add_widget(last_row)

        view.add_widget(keypad)

        return view

    # ==========================================
    # BASIC BUTTON
    # ==========================================

    def make_basic_button(self, char):

        if char in ["÷", "×", "-", "+", "="]:
            color = ORANGE

        elif char in ["AC", "+/-", "%"]:
            color = LIGHT_GRAY

        else:
            color = DARK

        btn = CircleButton(
            text=char,
            btn_color=color,
            font_size=dp(22)
        )

        if char in ["AC", "+/-", "%"]:
            btn.color = BLACK

        btn.bind(on_press=self.button_pressed)

        return btn

    # ==========================================
    # SCIENTIFIC BUTTON
    # ==========================================

    def make_science_button(self, char):

        color = ORANGE if char in [
            "sin", "cos", "tan", "√",
            "log", "ln", "x²", "xʸ",
            "1/x", "n!", "π", "e"
        ] else DARK

        btn = CircleButton(
            text=char,
            btn_color=color,
            font_size=dp(14)
        )

        btn.bind(on_press=self.button_pressed)

        return btn

    # ==========================================
    # MENU
    # ==========================================

    def open_menu(self, instance):

        menu = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            padding=dp(12)
        )

        popup = Popup(
            title="Calculator Modes",
            content=menu,
            size_hint=(0.82, None),
            height=dp(265),
            separator_color=ORANGE
        )

        options = [
            ("Basic Calculator", "basic"),
            ("Scientific Calculator", "scientific"),
            ("Unit Converter", "converter")
        ]

        for text, mode in options:

            btn = Button(
                text=text,
                size_hint_y=None,
                height=dp(55),
                background_normal="",
                background_color=DARK,
                color=WHITE,
                font_size=dp(17)
            )

            btn.bind(
                on_release=lambda button, m=mode:
                self.select_mode(m, popup)
            )

            menu.add_widget(btn)

        popup.open()

    # ==========================================
    # CHANGE MODE
    # ==========================================

    def select_mode(self, mode, popup):

        popup.dismiss()

        self.current_mode = mode
        self.body.clear_widgets()

        if mode == "converter":

            self.header_title.text = "Unit Converter"
            self.body.add_widget(self.converter_view)

        else:

            if mode == "scientific":
                self.header_title.text = "Scientific Calculator"
            else:
                self.header_title.text = "Calculator"

            self.body.add_widget(self.calculator_view)

            if mode == "scientific":

                self.scientific_panel.height = dp(155)
                self.scientific_panel.opacity = 1
                self.scientific_panel.disabled = False

            else:

                self.scientific_panel.height = 0
                self.scientific_panel.opacity = 0
                self.scientific_panel.disabled = True

    # ==========================================
    # ANGLE MODE
    # ==========================================

    def update_angle_buttons(self):

        if self.degree_button is None:
            return

        if self.degree_mode:

            self.degree_button.btn_color = ORANGE
            self.rad_button.btn_color = DARK

        else:

            self.degree_button.btn_color = DARK
            self.rad_button.btn_color = ORANGE

    # ==========================================
    # CALCULATOR BUTTON ACTIONS
    # ==========================================

    def button_pressed(self, instance):

        char = instance.text

        if char == "AC":
            self.expression = ""

        elif char == "+/-":

            if self.expression:
                self.expression += "*-1"
            else:
                self.expression = "-"

        elif char == "=":
            self.calculate()
            return

        elif char == "%":
            self.expression += "/100"

        elif char == "÷":
            self.expression += "/"

        elif char == "×":
            self.expression += "*"

        elif char == "sin":
            self.expression += "sin("

        elif char == "cos":
            self.expression += "cos("

        elif char == "tan":
            self.expression += "tan("

        elif char == "√":
            self.expression += "sqrt("

        elif char == "log":
            self.expression += "log("

        elif char == "ln":
            self.expression += "ln("

        elif char == "x²":
            self.expression += "**2"

        elif char == "xʸ":
            self.expression += "**"

        elif char == "1/x":
            self.expression += "1/("

        elif char == "n!":
            self.expression += "fact("

        elif char == "π":
            self.expression += "pi"

        elif char == "e":
            self.expression += "e"

        elif char == "DEG":

            self.degree_mode = True
            self.update_angle_buttons()
            return

        elif char == "RAD":

            self.degree_mode = False
            self.update_angle_buttons()
            return

        else:
            self.expression += char

        self.update_display()

    # ==========================================
    # SAFE CALCULATION
    # ==========================================

    def calculate(self):

        if not self.expression:
            return

        def factorial(x):

            if not isinstance(x, (int, float)):
                raise ValueError()

            if x < 0 or not float(x).is_integer():
                raise ValueError()

            if x > 170:
                raise ValueError()

            return math.factorial(int(x))

        def trig(function):

            def result(x):

                if self.degree_mode:
                    x = math.radians(x)

                return function(x)

            return result

        functions = {
            "sin": trig(math.sin),
            "cos": trig(math.cos),
            "tan": trig(math.tan),
            "sqrt": math.sqrt,
            "log": math.log10,
            "ln": math.log,
            "fact": factorial
        }

        constants = {
            "pi": math.pi,
            "e": math.e
        }

        binary = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Pow: operator.pow
        }

        unary = {
            ast.UAdd: operator.pos,
            ast.USub: operator.neg
        }

        def evaluate(node):

            if isinstance(node, ast.Expression):
                return evaluate(node.body)

            if isinstance(node, ast.Constant):

                if type(node.value) in (int, float):
                    return node.value

                raise ValueError()

            if isinstance(node, ast.Name):

                if node.id in constants:
                    return constants[node.id]

                raise ValueError()

            if isinstance(node, ast.BinOp):

                op = binary.get(type(node.op))

                if op is None:
                    raise ValueError()

                left = evaluate(node.left)
                right = evaluate(node.right)

                if isinstance(node.op, ast.Pow):
                    if abs(right) > 1000:
                        raise ValueError()

                return op(left, right)

            if isinstance(node, ast.UnaryOp):

                op = unary.get(type(node.op))

                if op is None:
                    raise ValueError()

                return op(evaluate(node.operand))

            if isinstance(node, ast.Call):

                if not isinstance(node.func, ast.Name):
                    raise ValueError()

                name = node.func.id

                if name not in functions:
                    raise ValueError()

                if len(node.args) != 1 or node.keywords:
                    raise ValueError()

                return functions[name](
                    evaluate(node.args[0])
                )

            raise ValueError()

        try:

            if len(self.expression) > 150:
                raise ValueError()

            tree = ast.parse(
                self.expression,
                mode="eval"
            )

            result = evaluate(tree)

            if isinstance(result, complex):
                raise ValueError()

            if not math.isfinite(result):
                raise ValueError()

            if isinstance(result, float):

                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 10)

            self.expression = str(result)

        except Exception:

            self.expression = ""
            self.display.text = "Error"
            return

        self.update_display()

    # ==========================================
    # UPDATE DISPLAY
    # ==========================================

    def update_display(self):
        self.display.text = self.expression or "0"

    # ==========================================
    # UNIT CONVERTER
    # ==========================================

    def create_converter(self):

        view = BoxLayout(
            orientation="vertical",
            padding=dp(8),
            spacing=dp(12)
        )

        heading = Label(
            text="Unit Converter",
            color=ORANGE,
            font_size=dp(25),
            bold=True,
            size_hint_y=None,
            height=dp(55)
        )

        view.add_widget(heading)

        self.unit_data = {

            "Length": {
                "Meter": 1,
                "Kilometer": 1000,
                "Centimeter": 0.01,
                "Millimeter": 0.001,
                "Mile": 1609.344
            },

            "Weight": {
                "Kilogram": 1,
                "Gram": 0.001,
                "Milligram": 0.000001,
                "Ton": 1000,
                "Pound": 0.45359237
            },

            "Volume": {
                "Liter": 1,
                "Milliliter": 0.001,
                "Cubic Meter": 1000,
                "US Gallon": 3.785411784
            },

            "Temperature": {
                "Celsius": "C",
                "Fahrenheit": "F",
                "Kelvin": "K"
            }
        }

        self.category_spinner = Spinner(
            text="Length",
            values=list(self.unit_data.keys()),
            size_hint_y=None,
            height=dp(50),
            background_normal="",
            background_color=DARK,
            color=WHITE,
            font_size=dp(17)
        )

        self.category_spinner.bind(
            text=self.category_changed
        )

        view.add_widget(self.category_spinner)

        self.convert_input = TextInput(
            hint_text="Enter a value",
            multiline=False,
            input_filter="float",
            size_hint_y=None,
            height=dp(55),
            font_size=dp(21),
            foreground_color=WHITE,
            hint_text_color=LIGHT_GRAY,
            background_normal="",
            background_active="",
            background_color=DARK,
            padding=[dp(12), dp(12)]
        )

        view.add_widget(self.convert_input)

        view.add_widget(
            Label(
                text="From",
                color=WHITE,
                size_hint_y=None,
                height=dp(25)
            )
        )

        self.from_spinner = Spinner(
            text="Meter",
            values=list(self.unit_data["Length"].keys()),
            size_hint_y=None,
            height=dp(48),
            background_normal="",
            background_color=DARK,
            color=WHITE
        )

        view.add_widget(self.from_spinner)

        view.add_widget(
            Label(
                text="To",
                color=WHITE,
                size_hint_y=None,
                height=dp(25)
            )
        )

        self.to_spinner = Spinner(
            text="Kilometer",
            values=list(self.unit_data["Length"].keys()),
            size_hint_y=None,
            height=dp(48),
            background_normal="",
            background_color=DARK,
            color=WHITE
        )

        view.add_widget(self.to_spinner)

        convert_button = Button(
            text="CONVERT",
            size_hint_y=None,
            height=dp(55),
            background_normal="",
            background_color=ORANGE,
            color=BLACK,
            font_size=dp(20),
            bold=True
        )

        convert_button.bind(
            on_press=self.convert_units
        )

        view.add_widget(convert_button)

        self.convert_result = Label(
            text="Result will appear here",
            color=WHITE,
            font_size=dp(21),
            bold=True
        )

        view.add_widget(self.convert_result)

        return view

    # ==========================================
    # CATEGORY CHANGED
    # ==========================================

    def category_changed(self, spinner, category):

        units = list(self.unit_data[category].keys())

        self.from_spinner.values = units
        self.to_spinner.values = units

        self.from_spinner.text = units[0]
        self.to_spinner.text = units[1]

        self.convert_result.text = "Result will appear here"

    # ==========================================
    # TEMPERATURE CONVERSION
    # ==========================================

    def temperature_to_celsius(self, value, unit):

        if unit == "C":
            return value

        if unit == "F":
            return (value - 32) * 5 / 9

        if unit == "K":
            return value - 273.15

        raise ValueError()

    def celsius_to_temperature(self, value, unit):

        if unit == "C":
            return value

        if unit == "F":
            return value * 9 / 5 + 32

        if unit == "K":
            return value + 273.15

        raise ValueError()

    # ==========================================
    # CONVERT UNITS
    # ==========================================

    def convert_units(self, instance):

        try:

            value = float(self.convert_input.text)

            category = self.category_spinner.text
            from_unit = self.from_spinner.text
            to_unit = self.to_spinner.text

            units = self.unit_data[category]

            if category == "Temperature":

                celsius = self.temperature_to_celsius(
                    value,
                    units[from_unit]
                )

                result = self.celsius_to_temperature(
                    celsius,
                    units[to_unit]
                )

            else:

                base_value = value * units[from_unit]
                result = base_value / units[to_unit]

            self.convert_result.text = (
                f"Result: {result:.8g} {to_unit}"
            )

        except Exception:

            self.convert_result.text = "Check your value and units"


# ==========================================
# RUN
# ==========================================

if __name__ == "__main__":
    CalculatorApp().run()
