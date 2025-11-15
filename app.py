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

        next_btn = Button(text="Next", size_hint=(1, 0.2), font_size=20)
        next_btn.bind(on_press=self.go_next)
        self.root_layout.add_widget(next_btn)

        self.update_total()

    def update_total(self):
        total = sum(s.get_points() for s in self.subjects)
        self.total_label.text = f"Total CAO Points: {total}"

    def go_next(self, instance):
        app = App.get_running_app()
        app.total_points = sum(s.get_points() for s in self.subjects)
        app.root.current = "college"


# --- Screen 2: College Selection ---
class CollegeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=20, spacing=20)
        layout.add_widget(Label(text="Select your college:", font_size=24))
        self.spinner = Spinner(
            text="Select College",
            values=("UCD", "TCD", "UCC", "UL", "Maynooth", "TUD"),
            size_hint=(1, None),
            height=50,
            font_size=20,
        )
        layout.add_widget(self.spinner)
        next_btn = Button(text="Next", size_hint=(1, 0.3), font_size=20, on_press=self.next_screen)
        back_btn = Button(text="Back", size_hint=(1, 0.3), font_size=20, on_press=self.go_back)
        layout.add_widget(next_btn)
        layout.add_widget(back_btn)
        self.add_widget(layout)

    def next_screen(self, *args):
        app = App.get_running_app()
        app.selected_college = self.spinner.text
        app.root.current = "courses"

    def go_back(self, *args):
        App.get_running_app().root.current = "points"


# --- Screen 3: Courses Screen ---
class CoursesScreen(Screen):
    def on_pre_enter(self):
        self.show_courses()

    def show_courses(self):
        self.clear_widgets()
        app = App.get_running_app()
        total_points = app.total_points
        selected_college = app.selected_college

        courses = [
            {"college": "UCD", "course": "Computer Science", "points": 510},
            {"college": "UCD", "course": "Commerce", "points": 495},
            {"college": "TCD", "course": "Law", "points": 555},
            {"college": "TCD", "course": "Computer Science", "points": 566},
            {"college": "UCC", "course": "Engineering", "points": 477},
            {"college": "UL", "course": "Sports Science", "points": 465},
            {"college": "Maynooth", "course": "Business", "points": 473},
            {"college": "TUD", "course": "Media Production", "points": 420},
        ]

        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        layout.add_widget(Label(text=f"Courses in {selected_college} for {total_points} points:", font_size=22))

        available = False
        for c in courses:
            if c["college"] == selected_college and total_points >= c["points"]:
                layout.add_widget(Label(text=f"{c['course']} — {c['points']} points", font_size=20))
                available = True

        if not available:
            layout.add_widget(Label(text="No courses available at your points level.", font_size=20))

        back_btn = Button(
            text="Back", size_hint=(1, 0.3), font_size=20, on_press=lambda x: setattr(app.root, 'current', 'college')
        )
        layout.add_widget(back_btn)
        self.add_widget(layout)


# --- Main App ---
class CAOApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(PointsScreen(name="points"))
        sm.add_widget(CollegeScreen(name="college"))
        sm.add_widget(CoursesScreen(name="courses"))
        return sm


if __name__ == "__main__":
    CAOApp().run()
