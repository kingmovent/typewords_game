from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.properties import NumericProperty, StringProperty, BooleanProperty
from kivy.core.window import Window

class Paratrooper(Widget):
    velocity_y = NumericProperty(2)
    drift = NumericProperty(0)
    word = StringProperty('')
    matched = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.word_label = Label(text=self.word,
                                font_size='14sp',
                                markup=True,
                                size_hint=(None, None))
        self.add_widget(self.word_label)
        self.bind(word=self._update_word)

    def _update_word(self, instance, value):
        self.word_label.text = value
        self.highlight_prefix(0)

    def highlight_prefix(self, prefix_len):
        if prefix_len <= 0:
            self.word_label.text = self.word
        else:
            prefix = self.word[:prefix_len]
            rest = self.word[prefix_len:]
            self.word_label.text = f"[color=00ff00]{prefix}[/color]{rest}"

    def update(self):
        if self.matched:
            return
        self.y -= self.velocity_y
        self.x += self.drift
        self.word_label.texture_update()
        self.word_label.size = self.word_label.texture_size
        self.word_label.x = self.x + self.width + 5
        if self.word_label.right > Window.width:
            self.word_label.x = Window.width - self.word_label.width
        self.word_label.center_y = self.center_y
