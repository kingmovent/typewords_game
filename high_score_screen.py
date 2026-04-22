
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.textinput import TextInput

class HighScoreScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', padding=50, spacing=20)

        title = Label(text='TOP 10 ', font_size='40sp', font_name='simhei', size_hint_y=None, height=100)
        self.layout.add_widget(title)

        self.scores_label = Label(text='', font_size='20sp', font_name='simhei', size_hint_y=None, height=400)
        self.layout.add_widget(self.scores_label)

        self.input_label = Label(text='', font_size='24sp', font_name='simhei', size_hint_y=None, height=50)
        self.layout.add_widget(self.input_label)

        self.name_input = TextInput(text='', font_size='24sp', size_hint_y=None, height=50, multiline=False)
        self.name_input.bind(on_text_validate=self.on_name_submit)
        self.name_input.opacity = 0
        self.layout.add_widget(self.name_input)

        back_btn = Button(text='返回主菜单', font_size='30sp', font_name='simhei', size_hint_y=None, height=80, on_press=self.go_to_menu)
        self.layout.add_widget(back_btn)

        self.add_widget(self.layout)

        self.high_scores = []
        self.new_score = None
        self.is_new_high_score = False

    def on_pre_enter(self):
        self.load_high_scores()
        self.update_scores_display()

        if self.new_score is not None:
            self.check_new_high_score()

    def set_new_score(self, score):
        self.new_score = score

    def load_high_scores(self):
        try:
            with open('high_scores.txt', 'r') as f:
                lines = f.readlines()
                self.high_scores = []
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                    parts = line.split(',')
                    if len(parts) == 2:
                        name, score_str = parts
                        try:
                            self.high_scores.append((name, int(score_str)))
                        except ValueError:
                            # Ignore lines with non-integer scores
                            continue
        except FileNotFoundError:
            self.high_scores = []

    def save_high_scores(self):
        with open('high_scores.txt', 'w') as f:
            for name, score in self.high_scores:
                f.write(f'{name},{score}\n')

    def update_scores_display(self):
        if not self.high_scores:
            self.scores_label.text = '暂无得分记录'
        else:
            text = ''
            for i, (name, score) in enumerate(self.high_scores):
                text += f'{i+1}. {name}: {score}\n'
            self.scores_label.text = text

    def check_new_high_score(self):
        if len(self.high_scores) < 10:
            self.is_new_high_score = True
        elif self.new_score > self.high_scores[-1][1]:
            self.is_new_high_score = True
        else:
            self.is_new_high_score = False

        if self.is_new_high_score:
            self.input_label.text = f'恭喜！你的得分 {self.new_score} 入榜了！\n请输入你的名字（3个字母）：'
            self.name_input.opacity = 1
            self.name_input.focus = True
        else:
            self.input_label.text = ''
            self.name_input.opacity = 0

    def on_name_submit(self, instance):
        name = self.name_input.text.upper()
        if len(name) != 3:
            return

        self.high_scores.append((name, self.new_score))
        self.high_scores.sort(key=lambda x: x[1], reverse=True)
        self.high_scores = self.high_scores[:10]

        self.save_high_scores()
        self.update_scores_display()

        self.name_input.text = ''
        self.name_input.opacity = 0
        self.input_label.text = ''
        self.new_score = None
        self.is_new_high_score = False

    def go_to_menu(self, instance):
        self.manager.current = 'menu'
