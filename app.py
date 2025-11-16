from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.slider import Slider
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner

# --- CAO points tables ---
higher_points = {"H1": 100, "H2": 88, "H3": 77, "H4": 66, "H5": 56, "H6": 46, "H7": 37, "H8": 0}
ordinary_points = {"O1": 56, "O2": 46, "O3": 37, "O4": 28, "O5": 20, "O6": 12, "O7": 0, "O8": 0}


# --- Subject Widget ---
class Subject(BoxLayout):
    def __init__(self, name, maths_bonus=False, update_callback=None, **kwargs):
        super().__init__(orientation='vertical', spacing=5, **kwargs)
        self.maths_bonus = maths_bonus
        self.update_callback = update_callback

        self.name_input = TextInput(text=name, multiline=False, size_hint_y=None, height=30)
        self.add_widget(self.name_input)

        self.grade_label = Label(text="Grade: H1", size_hint_y=None, height=30)
        self.add_widget(self.grade_label)

        self.slider = Slider(min=1, max=8, step=1, value=8, orientation='vertical')
        self.slider.bind(value=self.update_grade)
        self.add_widget(self.slider)

        level_box = BoxLayout(size_hint_y=None, height=40, spacing=5)
        self.higher_btn = Button(text="Higher", background_color=[0, 1, 0, 1])
        self.ordinary_btn = Button(text="Ordinary", background_color=[1, 1, 1, 1])
        level_box.add_widget(self.higher_btn)
        level_box.add_widget(self.ordinary_btn)
        self.add_widget(level_box)

        self.level = "Higher"
        self.higher_btn.bind(on_press=self.select_higher)
        self.ordinary_btn.bind(on_press=self.select_ordinary)

    def select_higher(self, instance):
        self.level = "Higher"
        self.higher_btn.background_color = [0, 1, 0, 1]
        self.ordinary_btn.background_color = [1, 1, 1, 1]
        self.update_grade(None, self.slider.value)

    def select_ordinary(self, instance):
        self.level = "Ordinary"
        self.ordinary_btn.background_color = [0, 1, 0, 1]
        self.higher_btn.background_color = [1, 1, 1, 1]
        self.update_grade(None, self.slider.value)

    def update_grade(self, instance, value):
        grade = 9 - int(self.slider.value)
        prefix = "H" if self.level == "Higher" else "O"
        self.grade_label.text = f"Grade: {prefix}{grade}"
        if self.update_callback:
            self.update_callback()

    def get_points(self):
        grade = 9 - int(self.slider.value)
        key = f"{'H' if self.level == 'Higher' else 'O'}{grade}"
        points = higher_points[key] if self.level == "Higher" else ordinary_points[key]
        if self.maths_bonus and self.level == "Higher" and points >= higher_points["H6"]:
            points += 25
        return points


# --- Screen 1: Sliders Screen ---
class PointsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.root_layout = BoxLayout(orientation='vertical', spacing=10, padding=10)
        self.add_widget(self.root_layout)
        self.ask_maths_popup()

    def ask_maths_popup(self):
        layout = BoxLayout(orientation='vertical', spacing=10, padding=10)
        layout.add_widget(Label(text="Do you do Higher Level Maths?", font_size=20))
        btn_yes = Button(text="Yes")
        btn_no = Button(text="No")
        btn_yes.bind(on_press=lambda x: self.start_app(True))
        btn_no.bind(on_press=lambda x: self.start_app(False))
        layout.add_widget(btn_yes)
        layout.add_widget(btn_no)
        self.popup = Popup(title="Higher Level Maths", content=layout, size_hint=(0.8, 0.5))
        self.popup.open()

    def start_app(self, doing_higher_maths):
        self.doing_higher_maths = doing_higher_maths
        self.popup.dismiss()

        subjects_layout = GridLayout(cols=6, spacing=10)
        self.subjects = []
        for i in range(6):
            is_maths = self.doing_higher_maths and i == 0
            name = "Maths" if is_maths else f"Subject {i + 1}"
            subj = Subject(name, maths_bonus=is_maths, update_callback=self.update_total)
            self.subjects.append(subj)
            subjects_layout.add_widget(subj)

        self.root_layout.add_widget(subjects_layout)

        self.total_label = Label(text="Total CAO Points: 0", font_size=24)
        self.root_layout.add_widget(self.total_label)

        self.update_total()

    def update_total(self):
        total = sum(s.get_points() for s in self.subjects)
        self.total_label.text = f"Total CAO Points: {total}"


# --- Main App ---
class CAOApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(PointsScreen(name="points"))
        return sm


if __name__ == "__main__":
    CAOApp().run()
