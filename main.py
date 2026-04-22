from kivy.app import App
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import NumericProperty, BooleanProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.relativelayout import RelativeLayout
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.widget import Widget
from paratrooper import Paratrooper
from word_library import WordLibrary
from high_score_screen import HighScoreScreen
from random import randint, choice
import math
import string

Window.clearcolor = (0.08, 0.08, 0.14, 1)


class Player(Widget):
    speed = NumericProperty(8)
    angle = NumericProperty(90)
    angle_step = NumericProperty(2.5)
    min_angle = NumericProperty(5)
    max_angle = NumericProperty(175)

    def move_to(self, x_pos):
        self.center_x = max(
            self.width / 2, min(x_pos, self.parent.width - self.width / 2)
        )

    def rotate(self, delta):
        self.angle = min(max(self.angle + delta, self.min_angle), self.max_angle)


class Bullet(Widget):
    velocity_x = NumericProperty(0)
    velocity_y = NumericProperty(0)

    def update(self):
        self.x += self.velocity_x
        self.y += self.velocity_y


class Explosion(Widget):
    def explode(self, duration=0.7, final_size=60):
        start_pos = self.pos
        start_size = self.size
        center_x, center_y = self.center
        end_size = (final_size, final_size)
        end_pos = (center_x - final_size / 2, center_y - final_size / 2)
        anim = Animation(size=end_size, pos=end_pos, opacity=0, duration=duration)
        anim.start(self)


class MenuScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=50, spacing=20)
        game_title = Label(
            text="外外来访",
            font_size="50sp",
            font_name="simhei",
            size_hint_y=None,
            height=120,
        )
        layout.add_widget(game_title)
        title = Label(
            text="DIFFICULTY",
            font_size="40sp",
            font_name="simhei",
            size_hint_y=None,
            height=100,
        )
        layout.add_widget(title)

        easy_btn = Button(
            text="EASY",
            font_size="30sp",
            font_name="simhei",
            size_hint_y=None,
            height=80,
            on_press=self.set_easy,
        )
        layout.add_widget(easy_btn)

        normal_btn = Button(
            text="NORMAL",
            font_size="30sp",
            font_name="simhei",
            size_hint_y=None,
            height=80,
            on_press=self.set_normal,
        )
        layout.add_widget(normal_btn)

        hard_btn = Button(
            text="HARD",
            font_size="30sp",
            font_name="simhei",
            size_hint_y=None,
            height=80,
            on_press=self.set_hard,
        )
        layout.add_widget(hard_btn)

        self.add_widget(layout)

    def set_easy(self, instance):
        self.manager.difficulty_multiplier = 0.5
        self.manager.current = "game"

    def set_normal(self, instance):
        self.manager.difficulty_multiplier = 1.0
        self.manager.current = "game"

    def set_hard(self, instance):
        self.manager.difficulty_multiplier = 1.5
        self.manager.current = "game"


class GameScreen(Screen):
    score = NumericProperty(0)
    game_over = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = RelativeLayout()
        self.player = Player(
            size_hint=(None, None),
            size=(100, 50),
            pos_hint={"center_x": 0.5, "y": 0.03},
        )
        self.layout.add_widget(self.player)
        self.score_label = Label(
            text="SCORE 0",
            font_size="24sp",
            font_name="simhei",
            size_hint=(None, None),
            pos_hint={"x": 0.02, "top": 1.0},
        )
        self.layout.add_widget(self.score_label)
        self.bullets = []
        self.paratroopers = []
        self.paratrooper_counter = 0
        self.spawn_timer = 0
        self.spawn_delay = 1.0
        self.rotation_direction = 0
        self.current_input = ""
        self.word_library = WordLibrary()
        self.current_velocity = 5 / 60.0  # default, will be updated in on_pre_enter
        self.speed_multiplier = 2.0
        self.game_over_label = Label(
            text="",
            font_size="30sp",
            font_name="simhei",
            size_hint=(None, None),
            pos_hint={"x": 0.02, "top": 0.8},
        )
        self.layout.add_widget(self.game_over_label)
        self.word_info_label = Label(
            text="",
            font_size="24sp",
            font_name="simhei",
            size_hint=(None, None),
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            opacity=0,
        )
        self.layout.add_widget(self.word_info_label)
        Clock.schedule_interval(self.update, 1 / 60)
        self.layout.size_hint = (1, 1)
        self.add_widget(self.layout)
        # Initialize self.new_score to prevent AttributeError in on_pre_enter
        self.new_score = None

    def on_pre_enter(self):
        self.layout.pos = (0, 0)
        self.layout.size = self.size
        self.current_velocity = (5 / 60.0) * self.manager.difficulty_multiplier
        # 确保self.height已经正确初始化后再开始生成伞兵
        if self.height > 0:
            self.spawn_timer = self.spawn_delay
        else:
            # 如果self.height还没有正确初始化，则延迟生成第一个伞兵
            self.spawn_timer = self.spawn_delay * 2

    def on_size(self, *args):
        self.layout.size = self.size
        self.player.y = self.layout.height * 0.03

    def update(self, dt):
        if self.game_over:
            return

        # Continuous rotation
        if self.rotation_direction != 0:
            self.player.rotate(self.rotation_direction * self.player.angle_step)

        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_delay:
            self.spawn_timer = 0
            if len(self.paratroopers) < 10:
                self.try_spawn_paratrooper()
            self.spawn_delay = max(0.45, self.spawn_delay - 0.02)

        for bullet in list(self.bullets):
            bullet.update()
            if (
                bullet.y > self.layout.height
                or bullet.top < 0
                or bullet.x > self.layout.width
                or bullet.right < 0
            ):
                self.remove_bullet(bullet)
                continue
            for paratrooper in list(self.paratroopers):
                if bullet.collide_widget(paratrooper):
                    self.remove_bullet(bullet)
                    self.remove_paratrooper(paratrooper)
                    self.score += 10
                    self.score_label.text = f"SCORE {self.score}"
                    hits = self.score // 10
                    if hits <= 10:
                        increase = 0.05
                    elif hits <= 20:
                        increase = 0.02
                    else:
                        increase = 0.01
                    self.speed_multiplier += increase
                    self.current_velocity = (
                        (15 / 60.0)
                        * self.manager.difficulty_multiplier
                        * self.speed_multiplier
                    )
                    # Update all existing paratroopers' speed
                    for p in self.paratroopers:
                        p.velocity_y = self.current_velocity
                    # Add explosion
                    explosion = Explosion(
                        size_hint=(None, None), size=(10, 10), opacity=1
                    )
                    explosion.center = paratrooper.center
                    self.layout.add_widget(explosion)
                    explosion.explode(duration=0.7, final_size=60)
                    Clock.schedule_once(
                        lambda dt, exp=explosion: self.layout.remove_widget(exp), 0.7
                    )
                    # Display word info
                    pos, chinese = self.word_library.get_word_info(paratrooper.word)
                    if pos and chinese:
                        self.word_info_label.text = (
                            f"{paratrooper.word}\n{pos}\n{chinese}"
                        )
                        self.word_info_label.opacity = 1
                        Clock.schedule_once(
                            lambda dt: setattr(self.word_info_label, "opacity", 0), 3
                        )
                    break

        for paratrooper in list(self.paratroopers):
            paratrooper.update()
            if paratrooper.x < 0 or paratrooper.right > self.layout.width:
                paratrooper.drift *= -1
            if paratrooper.y < self.player.top:
                self.end_game()
                return

    def try_spawn_paratrooper(self):
        # 确保self.height已经正确设置
        if self.height <= 0:
            return
        size = randint(20, 30)
        height = size + randint(4, 12)
        if not self.can_spawn_paratrooper(height):
            return
        paratrooper = Paratrooper(size_hint=(None, None), size=(size, height))
        paratrooper.x = randint(0, max(0, int(self.layout.width - paratrooper.width)))
        paratrooper.y = Window.height - paratrooper.height
        paratrooper.velocity_y = self.current_velocity
        paratrooper.drift = choice([-0.5, 0, 0.5])
        paratrooper.word = self.random_word()
        self.layout.add_widget(paratrooper)
        self.paratroopers.append(paratrooper)

    def can_spawn_paratrooper(self, new_height):
        if not self.paratroopers:
            return True
        highest = max(self.paratroopers, key=lambda p: p.y)
        gap = self.height - highest.y
        return gap >= 2 * max(new_height, highest.height)

    def random_word(self):
        return self.word_library.get_random_word()

    def fire_bullet(self):
        bullet = Bullet(size_hint=(None, None), size=(6, 6))
        angle_rad = math.radians(self.player.angle)
        speed = 14
        muzzle_offset = 36
        barrel_base_y = self.player.y + self.player.height * 0.4
        bullet.center_x = self.player.center_x + math.cos(angle_rad) * muzzle_offset
        bullet.center_y = barrel_base_y + math.sin(angle_rad) * muzzle_offset
        bullet.velocity_x = math.cos(angle_rad) * speed
        bullet.velocity_y = math.sin(angle_rad) * speed
        self.layout.add_widget(bullet)
        self.bullets.append(bullet)

    def on_letter_input(self, letter):
        self.current_input += letter
        matched = [
            p for p in self.paratroopers if p.word.startswith(self.current_input)
        ]
        if matched:
            for p in self.paratroopers:
                if p in matched:
                    p.highlight_prefix(len(self.current_input))
                else:
                    p.highlight_prefix(0)
            exact_match = next(
                (p for p in matched if p.word == self.current_input), None
            )
            if exact_match:
                exact_match.matched = True
                self.aim_at(exact_match)
                self.fire_bullet()
                self.clear_input()
        else:
            self.clear_input()

    def clear_input(self):
        self.current_input = ""
        for p in self.paratroopers:
            p.highlight_prefix(0)

    def aim_at(self, paratrooper):
        dx = paratrooper.center_x - self.player.center_x
        dy = paratrooper.center_y - (self.player.y + self.player.height * 0.5)
        angle_deg = math.degrees(math.atan2(dy, dx))
        self.player.angle = min(
            max(angle_deg, self.player.min_angle), self.player.max_angle
        )

    def remove_bullet(self, bullet):
        if bullet in self.bullets:
            self.bullets.remove(bullet)
            self.layout.remove_widget(bullet)

    def remove_paratrooper(self, paratrooper):
        if paratrooper in self.paratroopers:
            self.paratroopers.remove(paratrooper)
            self.layout.remove_widget(paratrooper)

    def on_touch_down(self, touch):
        if self.game_over:
            high_score_screen = self.manager.get_screen("high_score")
            high_score_screen.set_new_score(self.score)
            self.manager.current = "high_score"
            return
        self.player.move_to(touch.x)
        self.fire_bullet()

    def on_touch_move(self, touch):
        self.player.move_to(touch.x)

    def on_key_down(
        self, window, keycode, scancode=None, codepoint=None, modifiers=None
    ):
        if self.game_over and keycode == 32:
            high_score_screen = self.manager.get_screen("high_score")
            high_score_screen.set_new_score(self.score)
            self.manager.current = "high_score"
            return
        if keycode == 275:  # left arrow
            self.rotation_direction = -1
        elif keycode == 276:  # right arrow
            self.rotation_direction = 1
        elif keycode == 32:
            self.fire_bullet()
        elif codepoint and (codepoint.isalpha() or codepoint in "-."):
            self.on_letter_input(codepoint.lower())

    def on_key_up(self, window, keycode, scancode=None, codepoint=None, modifiers=None):
        if keycode in (276, 275):
            self.rotation_direction = 0

    def end_game(self):
        self.game_over = True
        self.game_over_label.text = f"GAME OVER\nSCORE: {self.score} "

    def reset_game(self):
        self.game_over = False
        self.score = 0
        self.score_label.text = "SCORE 0"
        self.spawn_delay = 1.0
        self.spawn_timer = 0
        self.current_velocity = (15 / 60.0) * self.manager.difficulty_multiplier
        self.speed_multiplier = 5.0
        for bullet in list(self.bullets):
            self.remove_bullet(bullet)
        for paratrooper in list(self.paratroopers):
            paratrooper.matched = False
            self.remove_paratrooper(paratrooper)
        self.game_over_label.text = ""


class IOSGameApp(App):
    def build(self):
        Builder.load_file("game.kv")
        self.title = "外外来访"
        # Set window size to iPhone 13 portrait proportions (390x844)
        Window.size = (390, 644)
        Window.resizable = False
        sm = ScreenManager()
        sm.difficulty_multiplier = 1.0  # default
        sm.add_widget(MenuScreen(name="menu"))
        game_screen = GameScreen(name="game")
        sm.add_widget(game_screen)
        high_screen = HighScoreScreen(name="high_score")
        sm.add_widget(high_screen)

        Window.bind(on_key_down=game_screen.on_key_down)
        Window.bind(on_key_up=game_screen.on_key_up)
        return sm


if __name__ == "__main__":
    IOSGameApp().run()
