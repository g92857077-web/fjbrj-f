import time

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import BooleanProperty, ListProperty, NumericProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget

Window.clearcolor = (0.965, 0.957, 0.945, 1)  # no black flash behind the UI

# ---------- Design tokens ----------
BG = (0.965, 0.957, 0.945, 1)
SURFACE = (1, 1, 1, 1)
SURFACE_ALT = (0.925, 0.93, 0.92, 1)
INK = (0.13, 0.15, 0.14, 1)
INK_SOFT = (0.40, 0.42, 0.41, 1)
ACCENT = (0.42, 0.35, 0.68, 1)
ACCENT_SOFT = (0.88, 0.85, 0.94, 1)
ON_ACCENT = (1, 1, 1, 1)
TRACK_OFF = (0.78, 0.79, 0.78, 1)

SESSIONS = [("Study 30", 30), ("Break 5", 5), ("Meditate 10", 10)]
BREATH_SECONDS = 4
EYE_SECONDS = 1200


# ---------- Reusable widgets ----------
class Card(BoxLayout):
    """White rounded surface with a soft shadow."""

    def __init__(self, **kw):
        kw.setdefault("orientation", "vertical")
        kw.setdefault("padding", dp(20))
        kw.setdefault("spacing", dp(12))
        kw.setdefault("size_hint_y", None)
        super().__init__(**kw)
        with self.canvas.before:
            Color(0, 0, 0, 0.05)
            self._shadow = RoundedRectangle(radius=[dp(24)])
            Color(*SURFACE)
            self._bg = RoundedRectangle(radius=[dp(24)])
        self.bind(pos=self._sync, size=self._sync)
        self.bind(minimum_height=self.setter("height"))

    def _sync(self, *_):
        self._bg.pos, self._bg.size = self.pos, self.size
        self._shadow.pos = (self.x, self.y - dp(2))
        self._shadow.size = self.size


class RoundButton(Widget):
    """Flat rounded button drawn on canvas (no default Kivy skin)."""

    selected = BooleanProperty(False)

    def __init__(self, text="", kind="tonal", on_press_cb=None, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(52))
        super().__init__(**kw)
        self.kind = kind
        self._cb = on_press_cb
        self._down = False
        self.label = Label(text=text, bold=True, font_size=sp(15))
        self.add_widget(self.label)
        with self.canvas.before:
            self._c = Color(*SURFACE_ALT)
            self._r = RoundedRectangle(radius=[dp(26)])
        self.bind(pos=self._layout, size=self._layout, selected=self._paint)
        self._paint()

    @property
    def text(self):
        return self.label.text

    @text.setter
    def text(self, v):
        self.label.text = v

    def _layout(self, *_):
        self._r.pos, self._r.size = self.pos, self.size
        self.label.pos, self.label.size = self.pos, self.size
        self.label.text_size = self.size
        self.label.halign = self.label.valign = "center"
        self.label.halign = "center"
        self.label.valign = "middle"

    def _paint(self, *_):
        k = self.kind
        if k == "primary":
            bg, fg = ACCENT, ON_ACCENT
        elif k == "pill":
            bg, fg = (ACCENT, ON_ACCENT) if self.selected else (SURFACE_ALT, INK)
        elif k == "outline":
            bg, fg = SURFACE_ALT, INK
        else:
            bg, fg = ACCENT_SOFT, ACCENT
        if self._down:
            bg = tuple(max(0, c - 0.07) for c in bg[:3]) + (1,)
        self._c.rgba = bg
        self.label.color = fg

    def on_touch_down(self, t):
        if self.collide_point(*t.pos):
            t.grab(self)
            self._down = True
            self._paint()
            return True
        return super().on_touch_down(t)

    def on_touch_up(self, t):
        if t.grab_current is self:
            t.ungrab(self)
            self._down = False
            self._paint()
            if self.collide_point(*t.pos) and self._cb:
                self._cb()
            return True
        return super().on_touch_up(t)


class Toggle(Widget):
    """Material-style switch."""

    active = BooleanProperty(False)

    def __init__(self, **kw):
        kw.setdefault("size_hint", (None, None))
        kw.setdefault("size", (dp(52), dp(30)))
        super().__init__(**kw)
        with self.canvas:
            self._tc = Color(*TRACK_OFF)
            self._track = RoundedRectangle(radius=[dp(15)])
            Color(1, 1, 1, 1)
            self._knob = Ellipse()
        self.bind(pos=self._draw, size=self._draw, active=self._draw)
        self._draw()

    def _draw(self, *_):
        self._tc.rgba = ACCENT if self.active else TRACK_OFF
        self._track.pos, self._track.size = self.pos, self.size
        d = self.height - dp(8)
        x = self.right - d - dp(4) if self.active else self.x + dp(4)
        self._knob.pos = (x, self.y + dp(4))
        self._knob.size = (d, d)

    def on_touch_down(self, t):
        if self.collide_point(*t.pos):
            self.active = not self.active
            return True
        return super().on_touch_down(t)


class Ring(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.progress = 0.0
        with self.canvas:
            Color(*SURFACE_ALT)
            self.bg = Line(circle=(0, 0, 1, 0, 360), width=dp(9), cap="round")
            Color(*ACCENT)
            self.arc = Line(circle=(0, 0, 1, 0, 0), width=dp(9), cap="round")
        self.bind(pos=self.redraw, size=self.redraw)

    def redraw(self, *_):
        cx, cy = self.center
        r = min(self.width, self.height) / 2 - dp(10)
        self.bg.circle = (cx, cy, r, 0, 360)
        self.arc.circle = (cx, cy, r, 0, max(0.1, 359.9 * self.progress))

    def set_progress(self, value):
        self.progress = max(0.0, min(1.0, value))
        self.redraw()


class BreathingOrb(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.amount = 0.0
        self.bind(pos=self.draw, size=self.draw)

    def draw(self, *_):
        self.canvas.clear()
        cx, cy = self.center
        base = min(self.height / 2 - dp(6), dp(70))
        r = base * (0.55 + 0.45 * self.amount)
        with self.canvas:
            Color(0.62, 0.55, 0.77, 0.18)
            Ellipse(pos=(cx - r * 1.35, cy - r * 1.35), size=(r * 2.7, r * 2.7))
            Color(0.62, 0.55, 0.77, 0.35)
            Ellipse(pos=(cx - r * 1.15, cy - r * 1.15), size=(r * 2.3, r * 2.3))
            Color(*ACCENT)
            Ellipse(pos=(cx - r, cy - r), size=(r * 2, r * 2))

    def set_amount(self, value):
        self.amount = value
        self.draw()


def text(txt, size=14, color=INK_SOFT, bold=False, h=None, halign="center"):
    lab = Label(
        text=txt, font_size=sp(size), color=color, bold=bold,
        size_hint_y=None, height=h or dp(size * 1.9), halign=halign, valign="middle",
    )
    lab.bind(size=lambda w, s: setattr(w, "text_size", s))
    return lab


# ---------- App ----------
class FocusWellness(App):
    def build(self):
        self.title = "Focus & Wellness"
        self.remaining = 1800.0
        self.total = 1800.0
        self.running = False
        self.active = 0
        self.end_time = 0
        self.breathing = False
        self.breath_phase = 0
        self.breath_phase_start = time.monotonic()
        self.sound_on = True
        self.eye_on = False
        self.timer_event = self.breath_event = self.breath_anim = self.eye_event = None

        root = BoxLayout(orientation="vertical")
        with root.canvas.before:
            Color(*BG)
            self._root_bg = RoundedRectangle()
        root.bind(pos=lambda w, _: setattr(self._root_bg, "pos", w.pos),
                  size=lambda w, _: setattr(self._root_bg, "size", w.size))

        scroll = ScrollView(do_scroll_x=False, bar_width=0)
        # top padding clears the status bar / notch
        col = BoxLayout(orientation="vertical", size_hint_y=None,
                        padding=[dp(16), dp(36), dp(16), dp(24)], spacing=dp(16))
        col.bind(minimum_height=col.setter("height"))
        scroll.add_widget(col)
        root.add_widget(scroll)

        # Header
        top = BoxLayout(size_hint_y=None, height=dp(48))
        title = Label(text="Focus & Wellness", font_size=sp(24), bold=True,
                      color=INK, halign="left", valign="middle")
        title.bind(size=lambda w, s: setattr(w, "text_size", s))
        top.add_widget(title)
        self.sound_btn = RoundButton("Sound on", kind="tonal", height=dp(40),
                                     size_hint_x=None, width=dp(104),
                                     on_press_cb=self.toggle_sound)
        top.add_widget(self.sound_btn)
        col.add_widget(top)

        # Timer card
        card = Card()
        self.ring = Ring(size_hint_y=None, height=dp(220))
        ring_box = BoxLayout(size_hint_y=None, height=dp(220))
        ring_box.add_widget(self.ring)
        card.add_widget(ring_box)

        self.clock = Label(text="30:00", font_size=sp(52), bold=True, color=INK,
                           size_hint_y=None, height=dp(64))
        self.mode = text("STUDY 30", 12, INK_SOFT, True)
        self.status = text("A little progress is enough.", 14, INK_SOFT)

        card.add_widget(self.clock)
        card.add_widget(self.mode)
        card.add_widget(self.status)

        pills = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        self.pill_btns = []
        for i, (name, mins) in enumerate(SESSIONS):
            b = RoundButton(name, kind="pill", height=dp(44),
                            on_press_cb=lambda i=i: self.start(i))
            b.selected = (i == 0)
            self.pill_btns.append(b)
            pills.add_widget(b)
        card.add_widget(pills)

        controls = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(10))
        self.pause_btn = RoundButton("Pause", kind="primary", on_press_cb=self.toggle_pause)
        controls.add_widget(self.pause_btn)
        controls.add_widget(RoundButton("Reset", kind="outline", on_press_cb=self.reset))
        card.add_widget(controls)
        col.add_widget(card)

        # Breathing card
        breath = Card()
        breath.add_widget(text("MINDFUL BREATHING", 12, INK_SOFT, True))
        self.orb = BreathingOrb(size_hint_y=None, height=dp(170))
        breath.add_widget(self.orb)
        self.breath_txt = text("Ready", 20, INK, True)
        breath.add_widget(self.breath_txt)
        breath.add_widget(text("4 seconds in · 4 seconds out", 13, INK_SOFT))
        bb = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(10))
        bb.add_widget(RoundButton("Start", kind="primary", on_press_cb=self.start_breathing))
        bb.add_widget(RoundButton("Stop", kind="outline", on_press_cb=self.stop_breathing))
        breath.add_widget(bb)
        col.add_widget(breath)

        # Eye reminder card
        eye_card = Card(orientation="horizontal", padding=[dp(20), dp(14)], spacing=dp(14))
        eye_card.size_hint_y = None
        eye_card.height = dp(76)
        lab = Label(text="Rest your eyes every 20 min", font_size=sp(14), color=INK,
                    halign="left", valign="middle")
        lab.bind(size=lambda w, s: setattr(w, "text_size", s))
        eye_card.add_widget(lab)
        self.eye_switch = Toggle(pos_hint={"center_y": 0.5})
        self.eye_switch.bind(active=self.eye_changed)
        holder = BoxLayout(size_hint_x=None, width=dp(52))
        holder.add_widget(self.eye_switch)
        eye_card.add_widget(holder)
        # horizontal Card must not bind height to minimum_height
        eye_card.unbind(minimum_height=eye_card.setter("height"))
        eye_card.height = dp(76)
        col.add_widget(eye_card)

        col.add_widget(text("Your health comes before productivity.", 13, INK_SOFT))
        self.refresh()
        return root

    def on_start(self):
        self.style_system_bars()

    def style_system_bars(self):
        """Cream status/nav bars with dark icons so the app feels native."""
        try:
            from android.runnable import run_on_ui_thread
            from jnius import autoclass

            @run_on_ui_thread
            def apply():
                Activity = autoclass("org.kivy.android.PythonActivity").mActivity
                win = Activity.getWindow()
                WM = autoclass("android.view.WindowManager$LayoutParams")
                win.addFlags(WM.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS)
                cream = 0xFFF6F4F1 - (1 << 32)  # signed ARGB int
                win.setStatusBarColor(cream)
                win.setNavigationBarColor(cream)
                view = win.getDecorView()
                flags = view.getSystemUiVisibility()
                flags |= 0x2000 | 0x10  # LIGHT_STATUS_BAR | LIGHT_NAVIGATION_BAR
                view.setSystemUiVisibility(flags)

            apply()
        except Exception:
            pass

    # ----- timer logic -----
    def fmt(self, sec):
        sec = max(0, int(sec + 0.999))
        return f"{sec // 60:02d}:{sec % 60:02d}"

    def refresh(self):
        self.clock.text = self.fmt(self.remaining)
        self.ring.set_progress(1 - self.remaining / self.total)

    def start(self, i):
        self.active = i
        for n, b in enumerate(self.pill_btns):
            b.selected = (n == i)
        name, mins = SESSIONS[i]
        self.total = mins * 60
        self.remaining = float(self.total)
        self.mode.text = name.upper()
        self.status.text = "In progress"
        self.refresh()
        self.resume()

    def resume(self):
        if self.remaining <= 0:
            return
        self.running = True
        self.end_time = time.monotonic() + self.remaining
        self.pause_btn.text = "Pause"
        if self.timer_event:
            self.timer_event.cancel()
        self.timer_event = Clock.schedule_interval(self.tick, 0.2)

    def tick(self, dt):
        if not self.running:
            return
        self.remaining = max(0, self.end_time - time.monotonic())
        self.refresh()
        if self.remaining <= 0:
            self.running = False
            self.status.text = "Session complete. Take a breath."
            self.chime()
            if self.timer_event:
                self.timer_event.cancel()
                self.timer_event = None
            return False

    def toggle_pause(self):
        if self.running:
            self.running = False
            if self.timer_event:
                self.timer_event.cancel()
                self.timer_event = None
            self.status.text = "Paused"
            self.pause_btn.text = "Resume"
        elif self.remaining > 0:
            self.status.text = "In progress"
            self.resume()

    def reset(self):
        self.running = False
        if self.timer_event:
            self.timer_event.cancel()
            self.timer_event = None
        self.remaining = float(self.total)
        self.pause_btn.text = "Pause"
        self.status.text = "Ready when you are."
        self.refresh()

    def toggle_sound(self):
        self.sound_on = not self.sound_on
        self.sound_btn.text = "Sound on" if self.sound_on else "Sound off"

    def chime(self):
        if not self.sound_on:
            return
        try:
            from jnius import autoclass
            Context = autoclass("android.content.Context")
            activity = autoclass("org.kivy.android.PythonActivity").mActivity
            vib = activity.getSystemService(Context.VIBRATOR_SERVICE)
            vib.vibrate(400)
        except Exception:
            pass

    # ----- breathing -----
    def start_breathing(self):
        if self.breathing:
            return
        self.breathing = True
        self.breath_phase = 0
        self.breath_phase_start = time.monotonic()
        self.breath_txt.text = "Breathe in"
        self.breath_event = Clock.schedule_interval(self.breath_tick, BREATH_SECONDS)
        self.breath_anim = Clock.schedule_interval(self.animate_breath, 1 / 30)

    def animate_breath(self, dt):
        if not self.breathing:
            return
        elapsed = (time.monotonic() - self.breath_phase_start) / BREATH_SECONDS
        p = min(1.0, max(0.0, elapsed))
        p = p * p * (3 - 2 * p)  # ease in/out
        self.orb.set_amount(p if self.breath_phase == 0 else 1 - p)

    def breath_tick(self, dt):
        if not self.breathing:
            return
        self.breath_phase = 1 - self.breath_phase
        self.breath_phase_start = time.monotonic()
        self.breath_txt.text = "Breathe in" if self.breath_phase == 0 else "Breathe out"

    def stop_breathing(self):
        self.breathing = False
        if self.breath_event:
            self.breath_event.cancel()
            self.breath_event = None
        if self.breath_anim:
            self.breath_anim.cancel()
            self.breath_anim = None
        self.orb.set_amount(0)
        self.breath_txt.text = "Ready"

    # ----- eye reminder -----
    def eye_changed(self, _w, active):
        self.eye_on = active
        if self.eye_event:
            self.eye_event.cancel()
            self.eye_event = None
        if active:
            self.status.text = "Eye-rest reminder enabled."
            self.eye_event = Clock.schedule_once(self.eye_reminder, EYE_SECONDS)
        else:
            self.status.text = "Eye-rest reminder disabled."

    def eye_reminder(self, dt):
        if not self.eye_on:
            return
        self.status.text = "Rest your eyes for 20 seconds."
        self.chime()
        self.eye_event = Clock.schedule_once(self.eye_reminder, EYE_SECONDS)


if __name__ == "__main__":
    FocusWellness().run()
