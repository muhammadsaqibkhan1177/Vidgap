from kivy.app import App
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle, Rectangle
import yt_dlp
import threading
import os

class ModernCard(BoxLayout):
    """Custom container with rounded corners and dark sleek background"""
    def __init__(self, bg_color=(0.15, 0.17, 0.22, 1), radius=15, **kwargs):
        super(ModernCard, self).__init__(**kwargs)
        self.bg_color = bg_color
        self.radius = radius
        with self.canvas.before:
            Color(*self.bg_color)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[self.radius])
        self.bind(size=self._update_rect, pos=self._update_rect)

    def _update_rect(self, instance, value):
        self.rect.size = instance.size
        self.rect.pos = instance.pos


class DashboardScreen(Screen):
    def __init__(self, **kwargs):
        super(DashboardScreen, self).__init__(**kwargs)
        
        root_layout = BoxLayout(orientation='vertical', padding=25, spacing=20)
        
        with root_layout.canvas.before:
            Color(0.09, 0.10, 0.13, 1)
            self.bg_rect = Rectangle(size=root_layout.size, pos=root_layout.pos)
        root_layout.bind(size=self._update_bg, pos=self._update_bg)

        # 1. TOP HEADER SECTION (Fixed markup)
        header_card = ModernCard(bg_color=(0.13, 0.15, 0.20, 1), size_hint_y=None, height=75, padding=15)
        header_layout = BoxLayout(orientation='horizontal')
        
        title_lbl = Label(
            text="[b]VIDGRAB PRO[/b] [size=12]v2.5 Enterprise[/size]",
            markup=True,
            font_size=20,
            color=(0.9, 0.92, 0.98, 1),
            halign='left',
            valign='middle'
        )
        title_lbl.bind(size=title_lbl.setter('text_size'))
        header_layout.add_widget(title_lbl)
        header_card.add_widget(header_layout)
        root_layout.add_widget(header_card)

        # 2. CORE CONTROLS SECTION
        control_card = ModernCard(bg_color=(0.13, 0.15, 0.20, 1), size_hint_y=None, height=260, padding=20)
        control_layout = BoxLayout(orientation='vertical', spacing=15)

        url_label = Label(
            text="Media Resource Locator (URL):",
            font_size=13,
            color=(0.7, 0.75, 0.85, 1),
            size_hint_y=None,
            height=20,
            halign='left'
        )
        url_label.bind(size=url_label.setter('text_size'))
        control_layout.add_widget(url_label)

        self.url_input = TextInput(
            hint_text="https://www.youtube.com/watch?v=...",
            hint_text_color=(0.4, 0.45, 0.55, 1),
            foreground_color=(1, 1, 1, 1),
            background_color=(0.20, 0.23, 0.30, 1),
            cursor_color=(0.1, 0.6, 1, 1),
            size_hint_y=None,
            height=48,
            multiline=False,
            font_size=14,
            padding=[12, 12, 12, 12]
        )
        control_layout.add_widget(self.url_input)

        options_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=45, spacing=15)
        
        qual_label = Label(text="Quality:", font_size=13, color=(0.7, 0.75, 0.85, 1), size_hint_x=0.3, halign='left')
        qual_label.bind(size=qual_label.setter('text_size'))
        options_row.add_widget(qual_label)

        self.quality_spinner = Spinner(
            text='Best Quality',
            values=('Best Quality', '1080p HD', '720p HD', 'Audio Only (MP3)'),
            size_hint_x=0.7,
            background_color=(0.22, 0.25, 0.35, 1),
            color=(1, 1, 1, 1)
        )
        options_row.add_widget(self.quality_spinner)
        control_layout.add_widget(options_row)

        self.download_btn = Button(
            text="INITIALIZE DOWNLOAD",
            font_size=14,
            bold=True,
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=50,
            background_normal='',
            background_color=(0.1, 0.5, 0.85, 1)
        )
        self.download_btn.bind(on_press=self.on_download_click)
        control_layout.add_widget(self.download_btn)

        control_card.add_widget(control_layout)
        root_layout.add_widget(control_card)

        # 3. CONSOLE LOGS & STATUS SECTION
        log_card = ModernCard(bg_color=(0.11, 0.13, 0.17, 1), padding=15)
        log_layout = BoxLayout(orientation='vertical', spacing=10)

        log_title = Label(
            text="Execution Log & Status Console:",
            font_size=12,
            color=(0.6, 0.65, 0.75, 1),
            size_hint_y=None,
            height=20,
            halign='left'
        )
        log_title.bind(size=log_title.setter('text_size'))
        log_layout.add_widget(log_title)

        scroll = ScrollView()
        self.console_log = Label(
            text="[System Ready] Paste a valid video link and click initialize...",
            font_size=13,
            color=(0.4, 0.85, 0.5, 1),
            halign='left',
            valign='top',
            markup=True
        )
        self.console_log.bind(size=self.console_log.setter('text_size'))
        scroll.add_widget(self.console_log)
        log_layout.add_widget(scroll)

        log_card.add_widget(log_layout)
        root_layout.add_widget(log_card)

        self.add_widget(root_layout)

    def _update_bg(self, instance, value):
        self.bg_rect.size = instance.size
        self.bg_rect.pos = instance.pos

    def on_download_click(self, instance):
        url = self.url_input.text.strip()
        
        # Validate if input is actually a URL and not random text/code
        if not url or not url.startswith("http"):
            self.console_log.text += "\n[Error] Invalid URL! Please enter a proper web link."
            return

        selected_quality = self.quality_spinner.text
        self.console_log.text += f"\n[Connecting] Starting download task..."
        self.download_btn.disabled = True

        threading.Thread(target=self.execute_download, args=(url, selected_quality), daemon=True).start()

    def execute_download(self, url, quality):
        try:
            if os.name == 'nt':
                download_path = os.path.join(os.path.expanduser('~'), 'Downloads', '%(title)s.%(ext)s')
            else:
                download_path = '/storage/emulated/0/Download/%(title)s.%(ext)s'

            ydl_opts = {
                'outtmpl': download_path,
            }
            
            if quality == '1080p HD':
                ydl_opts['format'] = 'bestvideo[height<=1080]+bestaudio/best[height<=1080]'
            elif quality == '720p HD':
                ydl_opts['format'] = 'bestvideo[height<=720]+bestaudio/best[height<=720]'
            elif quality == 'Audio Only (MP3)':
                ydl_opts['format'] = 'bestaudio/best'
            else:
                ydl_opts['format'] = 'best'

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            Clock.schedule_once(lambda dt: self.update_console("\n[Success] File downloaded to Downloads folder!"))
        except Exception as e:
            err_msg = f"\n[Failure] Error: {str(e)[:45]}"
            Clock.schedule_once(lambda dt: self.update_console(err_msg))
        finally:
            Clock.schedule_once(lambda dt: self.reset_button())

    def update_console(self, text):
        self.console_log.text += text

    def reset_button(self):
        self.download_btn.disabled = False


class VidGrabProApp(App):
    def build(self):
        self.title = "VidGrab Pro - Enterprise Edition"
        sm = ScreenManager()
        sm.add_widget(DashboardScreen(name='dashboard'))
        return sm


if __name__ == '__main__':
    VidGrabProApp().run()