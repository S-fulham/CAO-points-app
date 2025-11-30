from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.slider import Slider
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner

#UL course data obviosly not close to the amount of courses 
UL_COURSES = [
    {"name": "LM051 – Computer Systems", "tags": ["Maths", "Computer Science", "Physics"], "points": 402},
    {"name": "LM121 – Computer Science Common Entry", "tags": ["Maths", "Computer Science", "Applied Mathematics"], "points": 393},
    {"name": "LM124 – Mathematics", "tags": ["Maths", "Applied Mathematics", "Physics"], "points": 355},
    {"name": "LM118 – Engineering Common Entry", "tags": ["Maths", "Physics", "Engineering"], "points": 478},
    {"name": "LM115 – Construction Management", "tags": ["Construction Studies", "DCG", "Maths"], "points": 316},
    {"name": "LM002 – Arts", "tags": ["English", "History", "Geography"], "points": 300},
    {"name": "LM019 – Social Sciences", "tags": ["Politics & Society", "History", "English"], "points": 368},
    {"name": "LM038 – Psychology and Sociology", "tags": ["Biology", "English", "Maths"], "points": 510},
    {"name": "LM102 – Psychology", "tags": ["Biology", "Maths", "English"], "points": 577},
]

#matches ur subjects to 
def get_top_three_subjects(subject_scores):
    return sorted(subject_scores, key=subject_scores.get, reverse=True)[:3]


def subjects_match(course_tags, user_tags):
    return set(course_tags) == set(user_tags)


def points_match(user_points, course_points, tolerance=40):
    return abs(user_points - course_points) <= tolerance


def find_matching_courses(user_subject_scores, user_points):
    top3 = get_top_three_subjects(user_subject_scores)
    matches = []

    for course in UL_COURSES:
        if subjects_match(course["tags"], top3) and points_match(user_points, course["points"]):
            matches.append(course["name"])

    return matches


# SUBJECT OPTIONS
SUBJECT_OPTIONS = [
    "Accounting","Agricultural Science","Applied Mathematics","Art","Biology","Business",
    "Chemistry","Computer Science","Construction Studies","DCG","Economics","Engineering",
    "English","French","Geography","German","History","Home Economics","Irish","Italian",
    "LCVP","Maths","Music","PE","Physics","Politics & Society","Religious Education",
    "Spanish","Technology"
]

higher_points = {"H1": 100, "H2": 88, "H3": 77, "H4": 66,
"H5": 56, "H6": 46, "H7": 37, "H8": 0}
ordinary_points = {"O1": 56, "O2": 46, "O3": 37, "O4": 28,
"O5": 20, "O6": 12, "O7": 0, "O8": 0}

# SUBJECT WIDGET
class Subject(BoxLayout):
    def __init__(self, name, maths_bonus=False, dropdown=False, **kwargs):
        super().__init__(orientation='vertical', spacing=5, **kwargs)

        self.maths_bonus = maths_bonus
        self.dropdown = dropdown
        self.level = "Higher"
        self.subject_name = name

        if dropdown:
            self.subject_spinner = Spinner(
                text=name,
                values=SUBJECT_OPTIONS,
                size_hint_y=None,
                height=40,
            )
            self.subject_spinner.bind(text=self.update_subject_name)
            self.add_widget(self.subject_spinner)
        else:
            self.add_widget(Label(text=name, size_hint_y=None, height=30))

        self.grade_label = Label(text="Grade: H1", size_hint_y=None, height=30)
        self.add_widget(self.grade_label)

        self.slider = Slider(min=1, max=8, value=8, step=1, orientation='vertical')
        self.slider.bind(value=self.update_grade)
        self.add_widget(self.slider)

        btn_layout = BoxLayout(size_hint_y=None, height=40)
        self.higher_btn = Button(text="Higher", background_color=[0,1,0,1])
        self.ordinary_btn = Button(text="Ordinary")
        self.higher_btn.bind(on_press=self.select_higher)
        self.ordinary_btn.bind(on_press=self.select_ordinary)
        btn_layout.add_widget(self.higher_btn)
        btn_layout.add_widget(self.ordinary_btn)
        self.add_widget(btn_layout)

    def update_subject_name(self, spinner, text):
        self.subject_name = text

    def select_higher(self, instance):
        self.level = "Higher"
        self.higher_btn.background_color = [0,1,0,1]
        self.ordinary_btn.background_color = [1,1,1,1]
        self.update_grade(None, self.slider.value)

    def select_ordinary(self, instance):
        self.level = "Ordinary"
        self.ordinary_btn.background_color = [0,1,0,1]
        self.higher_btn.background_color = [1,1,1,1]
        self.update_grade(None, self.slider.value)

    def update_grade(self, instance, value):
        grade_num = 9 - int(self.slider.value)
        prefix = "H" if self.level=="Higher" else "O"
        self.grade_label.text = f"Grade: {prefix}{grade_num}"

    def get_points(self):
        grade_num = 9 - int(self.slider.value)
        key = f"{'H' if self.level=='Higher' else 'O'}{grade_num}"
        points = higher_points[key] if self.level=="Higher" else ordinary_points[key]

        if self.maths_bonus and self.level=="Higher" and points >= higher_points["H6"]:
            points += 25
        return points


# --------
# MAIN APP
# --------
class CAOApp(App):
    def build(self):
        self.root_layout = BoxLayout(orientation='vertical', spacing=10, padding=10)

        popup_layout = BoxLayout(orientation='vertical', spacing=10)
        popup_layout.add_widget(Label(text="Do you do Higher Level Maths?"))
        btn_yes = Button(text="Yes")
        btn_no = Button(text="No")
        btn_yes.bind(on_press=lambda x:self.start_app(True, popup))
        btn_no.bind(on_press=lambda x:self.start_app(False, popup))
        popup_layout.add_widget(btn_yes)
        popup_layout.add_widget(btn_no)

        popup = Popup(title="Higher Maths?", content=popup_layout, size_hint=(0.8,0.5))
        popup.open()

        return self.root_layout

    def start_app(self, doing_higher, popup):
        self.doing_higher = doing_higher
        popup.dismiss()

        self.subjects = BoxLayout(spacing=10)
        self.subject_widgets = []

        maths_widget = Subject("Maths", maths_bonus=doing_higher, dropdown=False)
        self.subject_widgets.append(maths_widget)
        self.subjects.add_widget(maths_widget)

        for i in range(5):
            subj = Subject("Choose Subject", dropdown=True)
            self.subject_widgets.append(subj)
            self.subjects.add_widget(subj)

        self.root_layout.add_widget(self.subjects)

        self.total_label = Label(text="Total Points: 0", font_size=24)
        self.root_layout.add_widget(self.total_label)

        # this makes the see courses button
        courses_btn = Button(text="See Courses For Me", size_hint=(1, None), height=50)
        courses_btn.bind(on_release=self.show_course_recommendations)
        self.root_layout.add_widget(courses_btn)

        for subj in self.subject_widgets:
            subj.slider.bind(value=lambda instance,val:self.update_total())
            subj.higher_btn.bind(on_press=lambda x:self.update_total())
            subj.ordinary_btn.bind(on_press=lambda x:self.update_total())
            if subj.dropdown:
                subj.subject_spinner.bind(text=lambda instance,val:self.update_total())

        self.update_total()

    def update_total(self):
        total = sum(s.get_points() for s in self.subject_widgets)
        self.total_label.text = f"Total Points: {total}"

    # this is the popup for recomened courses
    def show_course_recommendations(self, *args):
        subject_scores = {}
        for s in self.subject_widgets:
            subject_scores[s.subject_name] = s.get_points()

        user_points = sum(s.get_points() for s in self.subject_widgets)
        results = find_matching_courses(subject_scores, user_points)

        if results:
            course_list = "\n".join(f"• {c}" for c in results)
            text = f"Recommended UL Courses:\n\n{course_list}"
        else:
            text = "No UL courses match your subjects and points.\nTry adjusting your grades or subjects."

        popup = Popup(
            title="Your UL Course Matches",
            content=Label(text=text),
            size_hint=(0.8, 0.8)
        )
        popup.open()


if __name__ == "__main__":
    CAOApp().run()
