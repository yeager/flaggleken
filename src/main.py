#!/usr/bin/env python3

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
gi.require_version('Gst', '1.0')

import gtk, adw, gst, os, sys, json, requests, subprocess, tempfile, random
from gi.repository import Gtk, Adw, GObject, Gio, Gdk, GdkPixbuf, Gst
from pathlib import Path
import gettext

# Initialize GStreamer
Gst.init(None)

# Localization
locale_dir = Path(__file__).parent.parent / 'po'
gettext.bindtextdomain('flaggleken', str(locale_dir))
gettext.textdomain('flaggleken')
_ = gettext.gettext

# Flag data with country info and fun facts
FLAGS_DATA = {
    'nordics': {
        'name': _('Nordic Countries'),
        'icon': '🏔️',
        'countries': {
            'sweden': {
                'name': _('Sweden'),
                'flag_url': 'https://flagcdn.com/w320/se.png',
                'capital': _('Stockholm'),
                'fact': _('Home of IKEA and meatballs!')
            },
            'norway': {
                'name': _('Norway'),
                'flag_url': 'https://flagcdn.com/w320/no.png',
                'capital': _('Oslo'),
                'fact': _('Famous for fjords and northern lights!')
            },
            'denmark': {
                'name': _('Denmark'),
                'flag_url': 'https://flagcdn.com/w320/dk.png',
                'capital': _('Copenhagen'),
                'fact': _('Land of LEGO and fairy tales!')
            },
            'finland': {
                'name': _('Finland'),
                'flag_url': 'https://flagcdn.com/w320/fi.png',
                'capital': _('Helsinki'),
                'fact': _('Country of saunas and reindeer!')
            },
            'iceland': {
                'name': _('Iceland'),
                'flag_url': 'https://flagcdn.com/w320/is.png',
                'capital': _('Reykjavik'),
                'fact': _('Island of volcanoes and geysers!')
            }
        }
    },
    'europe': {
        'name': _('European Countries'),
        'icon': '🏰',
        'countries': {
            'germany': {
                'name': _('Germany'),
                'flag_url': 'https://flagcdn.com/w320/de.png',
                'capital': _('Berlin'),
                'fact': _('Famous for cars and Oktoberfest!')
            },
            'france': {
                'name': _('France'),
                'flag_url': 'https://flagcdn.com/w320/fr.png',
                'capital': _('Paris'),
                'fact': _('Home of the Eiffel Tower!')
            },
            'italy': {
                'name': _('Italy'),
                'flag_url': 'https://flagcdn.com/w320/it.png',
                'capital': _('Rome'),
                'fact': _('Birthplace of pizza and pasta!')
            },
            'spain': {
                'name': _('Spain'),
                'flag_url': 'https://flagcdn.com/w320/es.png',
                'capital': _('Madrid'),
                'fact': _('Land of flamenco and paella!')
            },
            'netherlands': {
                'name': _('Netherlands'),
                'flag_url': 'https://flagcdn.com/w320/nl.png',
                'capital': _('Amsterdam'),
                'fact': _('Country of tulips and windmills!')
            },
            'united kingdom': {
                'name': _('United Kingdom'),
                'flag_url': 'https://flagcdn.com/w320/gb.png',
                'capital': _('London'),
                'fact': _('Home of Big Ben and tea time!')
            },
            'switzerland': {
                'name': _('Switzerland'),
                'flag_url': 'https://flagcdn.com/w320/ch.png',
                'capital': _('Bern'),
                'fact': _('Famous for chocolate and mountains!')
            },
            'austria': {
                'name': _('Austria'),
                'flag_url': 'https://flagcdn.com/w320/at.png',
                'capital': _('Vienna'),
                'fact': _('Land of classical music and Mozart!')
            }
        }
    },
    'world': {
        'name': _('World Countries'),
        'icon': '🌍',
        'countries': {
            'united states': {
                'name': _('United States'),
                'flag_url': 'https://flagcdn.com/w320/us.png',
                'capital': _('Washington D.C.'),
                'fact': _('Land of Hollywood and hamburgers!')
            },
            'canada': {
                'name': _('Canada'),
                'flag_url': 'https://flagcdn.com/w320/ca.png',
                'capital': _('Ottawa'),
                'fact': _('Famous for maple syrup and hockey!')
            },
            'japan': {
                'name': _('Japan'),
                'flag_url': 'https://flagcdn.com/w320/jp.png',
                'capital': _('Tokyo'),
                'fact': _('Land of sushi and anime!')
            },
            'australia': {
                'name': _('Australia'),
                'flag_url': 'https://flagcdn.com/w320/au.png',
                'capital': _('Canberra'),
                'fact': _('Home of kangaroos and koalas!')
            },
            'brazil': {
                'name': _('Brazil'),
                'flag_url': 'https://flagcdn.com/w320/br.png',
                'capital': _('Brasília'),
                'fact': _('Famous for carnival and football!')
            },
            'china': {
                'name': _('China'),
                'flag_url': 'https://flagcdn.com/w320/cn.png',
                'capital': _('Beijing'),
                'fact': _('Home of the Great Wall!')
            },
            'india': {
                'name': _('India'),
                'flag_url': 'https://flagcdn.com/w320/in.png',
                'capital': _('New Delhi'),
                'fact': _('Land of spices and the Taj Mahal!')
            },
            'south africa': {
                'name': _('South Africa'),
                'flag_url': 'https://flagcdn.com/w320/za.png',
                'capital': _('Cape Town'),
                'fact': _('Rainbow nation with amazing wildlife!')
            }
        }
    }
}

class TTSManager:
    def __init__(self):
        self.piper_available = self._check_piper()
        
    def _check_piper(self):
        """Check if Piper TTS is available"""
        try:
            subprocess.run(['piper', '--help'], capture_output=True)
            return True
        except:
            return False
    
    def speak(self, text):
        """Speak text using Piper or espeak-ng fallback"""
        if self.piper_available:
            try:
                subprocess.Popen(['piper', '--output-file', '/tmp/tts.wav', text])
                subprocess.Popen(['play', '/tmp/tts.wav'])
                return
            except:
                pass
        
        # Fallback to espeak-ng
        try:
            subprocess.Popen(['espeak-ng', text])
        except:
            pass

class SoundPlayer:
    @staticmethod
    def play_success():
        """Play success sound"""
        try:
            subprocess.Popen(['play', '-n', 'synth', '0.5', 'sine', '800'])
        except:
            pass
    
    @staticmethod
    def play_error():
        """Play gentle error sound"""
        try:
            subprocess.Popen(['play', '-n', 'synth', '0.3', 'sine', '400'])
        except:
            pass
    
    @staticmethod
    def play_celebration():
        """Play celebration sound"""
        try:
            subprocess.Popen(['play', '-n', 'synth', '1.0', 'sine', '523,659,784'])
        except:
            pass
    
    @staticmethod
    def play_achievement():
        """Play achievement unlock sound"""
        try:
            subprocess.Popen(['play', '-n', 'synth', '1.5', 'sine', '440,554,659,880'])
        except:
            pass

class AchievementManager:
    def __init__(self, config_dir):
        self.config_dir = config_dir
        self.data_file = config_dir / 'achievements.json'
        self.achievements = {
            'nordic_explorer': {
                'name': _('Nordic Explorer 🏔️'),
                'description': _('Learn all Nordic flags'),
                'requirement': 'complete_region:nordics',
                'unlocked': False
            },
            'european_expert': {
                'name': _('European Expert 🏰'),
                'description': _('Master all European flags'),
                'requirement': 'complete_region:europe',
                'unlocked': False
            },
            'world_traveler': {
                'name': _('World Traveler 🌍'),
                'description': _('Explore flags from around the world'),
                'requirement': 'complete_region:world',
                'unlocked': False
            },
            'perfect_streak': {
                'name': _('Perfect Streak ⚡'),
                'description': _('Get 10 correct answers in a row'),
                'requirement': 'streak:10',
                'unlocked': False
            },
            'flag_master': {
                'name': _('Flag Master 👑'),
                'description': _('Complete all regions'),
                'requirement': 'all_regions',
                'unlocked': False
            }
        }
        self.data = self._load_data()
    
    def _load_data(self):
        """Load achievement data"""
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r') as f:
                    saved_data = json.load(f)
                # Update achievement status from saved data
                for achievement_id, achievement_data in saved_data.get('achievements', {}).items():
                    if achievement_id in self.achievements:
                        self.achievements[achievement_id]['unlocked'] = achievement_data.get('unlocked', False)
                return saved_data
            except:
                pass
        return {
            'achievements': {},
            'progress': {
                'regions_completed': [],
                'current_streak': 0,
                'total_correct': 0
            }
        }
    
    def _save_data(self):
        """Save achievement data"""
        # Update saved data with current achievements
        self.data['achievements'] = {}
        for achievement_id, achievement_data in self.achievements.items():
            self.data['achievements'][achievement_id] = {
                'unlocked': achievement_data['unlocked']
            }
        
        with open(self.data_file, 'w') as f:
            json.dump(self.data, f, indent=2)
    
    def check_achievements(self):
        """Check for newly unlocked achievements"""
        newly_unlocked = []
        
        # Check region completions
        for region in self.data['progress']['regions_completed']:
            achievement_id = f"{region.replace('nordics', 'nordic')}_{'explorer' if region == 'nordics' else 'expert' if region == 'europe' else 'traveler'}"
            if region == 'nordics':
                achievement_id = 'nordic_explorer'
            elif region == 'europe':
                achievement_id = 'european_expert'
            elif region == 'world':
                achievement_id = 'world_traveler'
                
            if achievement_id in self.achievements and not self.achievements[achievement_id]['unlocked']:
                self.achievements[achievement_id]['unlocked'] = True
                newly_unlocked.append(self.achievements[achievement_id])
        
        # Check streak achievement
        if (self.data['progress']['current_streak'] >= 10 and 
            not self.achievements['perfect_streak']['unlocked']):
            self.achievements['perfect_streak']['unlocked'] = True
            newly_unlocked.append(self.achievements['perfect_streak'])
        
        # Check master achievement
        if (len(self.data['progress']['regions_completed']) >= 3 and 
            not self.achievements['flag_master']['unlocked']):
            self.achievements['flag_master']['unlocked'] = True
            newly_unlocked.append(self.achievements['flag_master'])
        
        if newly_unlocked:
            self._save_data()
        
        return newly_unlocked
    
    def update_progress(self, correct, region=None, region_completed=False):
        """Update progress and check achievements"""
        if correct:
            self.data['progress']['current_streak'] += 1
            self.data['progress']['total_correct'] += 1
        else:
            self.data['progress']['current_streak'] = 0
        
        if region_completed and region not in self.data['progress']['regions_completed']:
            self.data['progress']['regions_completed'].append(region)
        
        self._save_data()
        return self.check_achievements()

class ColoringCanvas(Gtk.DrawingArea):
    def __init__(self, flag_outline):
        super().__init__()
        self.flag_outline = flag_outline  # SVG or simplified flag outline
        self.colors = ['#FF0000', '#00FF00', '#0000FF', '#FFFF00', '#FF00FF', '#00FFFF']
        self.selected_color = self.colors[0]
        self.set_size_request(400, 250)
        self.set_draw_func(self._draw_canvas)
    
    def _draw_canvas(self, area, cr, width, height, user_data):
        """Draw the coloring canvas"""
        # Simple placeholder - would need proper SVG rendering in real app
        cr.set_source_rgb(0.9, 0.9, 0.9)
        cr.rectangle(10, 10, width-20, height-20)
        cr.fill()
        
        cr.set_source_rgb(0, 0, 0)
        cr.set_line_width(3)
        cr.rectangle(10, 10, width-20, height-20)
        cr.stroke()
        
        # Add some simple flag elements to color
        cr.rectangle(width//4, height//3, width//2, height//6)
        cr.stroke()
        
        cr.rectangle(width//4, height//2, width//2, height//6)
        cr.stroke()

class QuizWidget(Gtk.Box):
    def __init__(self, region_data, mode, difficulty, on_answer, tts):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        self.region_data = region_data
        self.mode = mode  # 'flag_to_country' or 'country_to_flag'
        self.difficulty = difficulty  # 'easy', 'medium', 'hard'
        self.on_answer = on_answer
        self.tts = tts
        self.countries = list(region_data['countries'].items())
        self.current_country = None
        self.choices = []
        self.questions_asked = 0
        self.questions_correct = 0
        
        self.set_margin_start(20)
        self.set_margin_end(20)
        self.set_margin_top(20)
        self.set_margin_bottom(20)
        
        self._setup_ui()
        self._next_question()
    
    def _setup_ui(self):
        """Setup quiz UI"""
        # Progress bar
        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.set_show_text(True)
        self.append(self.progress_bar)
        
        # Question area
        self.question_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        self.question_box.set_halign(Gtk.Align.CENTER)
        self.append(self.question_box)
        
        # Flag image or country name
        self.question_image = Gtk.Image()
        self.question_image.set_size_request(200, 130)
        self.question_box.append(self.question_image)
        
        self.question_label = Gtk.Label()
        self.question_label.add_css_class("quiz-question")
        self.question_box.append(self.question_label)
        
        # Choices area
        self.choices_flow = Gtk.FlowBox()
        self.choices_flow.set_selection_mode(Gtk.SelectionMode.NONE)
        self.choices_flow.set_max_children_per_line(2)
        self.choices_flow.set_homogeneous(True)
        self.append(self.choices_flow)
        
        # Fun fact area (initially hidden)
        self.fact_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.fact_box.add_css_class("fun-fact")
        self.fact_box.set_visible(False)
        
        self.fact_label = Gtk.Label()
        self.fact_label.set_wrap(True)
        self.fact_label.set_max_width_chars(50)
        self.fact_box.append(self.fact_label)
        
        speak_fact_btn = Gtk.Button.new_with_label(_("🔊 Read Fun Fact"))
        speak_fact_btn.connect('clicked', self._speak_fact)
        self.fact_box.append(speak_fact_btn)
        
        self.append(self.fact_box)
        
        # Next button (initially hidden)
        self.next_button = Gtk.Button.new_with_label(_("Next Question"))
        self.next_button.set_size_request(-1, 60)
        self.next_button.add_css_class("suggested-action")
        self.next_button.connect('clicked', lambda b: self._next_question())
        self.next_button.set_visible(False)
        self.append(self.next_button)
    
    def _next_question(self):
        """Load next question"""
        self.current_country = random.choice(self.countries)
        country_id, country_data = self.current_country
        
        # Update progress
        self.questions_asked += 1
        total_questions = min(10, len(self.countries))  # Limit to 10 questions
        progress = (self.questions_asked - 1) / total_questions
        self.progress_bar.set_fraction(progress)
        self.progress_bar.set_text(f"{_('Question')} {self.questions_asked}/{total_questions}")
        
        if self.questions_asked > total_questions:
            self._show_results()
            return
        
        # Setup question based on mode
        if self.mode == 'flag_to_country':
            self._setup_flag_question(country_data)
        else:
            self._setup_country_question(country_data)
        
        # Reset UI state
        self.fact_box.set_visible(False)
        self.next_button.set_visible(False)
        
        # Clear previous choices
        child = self.choices_flow.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            self.choices_flow.remove(child)
            child = next_child
        
        # Create choices
        num_choices = 2 if self.difficulty == 'easy' else 4 if self.difficulty == 'medium' else 6
        self.choices = [self.current_country]
        
        # Add wrong choices
        wrong_countries = [c for c in self.countries if c != self.current_country]
        self.choices.extend(random.sample(wrong_countries, min(num_choices - 1, len(wrong_countries))))
        random.shuffle(self.choices)
        
        # Add choice buttons
        for choice in self.choices:
            choice_id, choice_data = choice
            if self.mode == 'flag_to_country':
                button_text = choice_data['name']
            else:
                # Would show flag image for country_to_flag mode
                button_text = choice_data['name']  # Simplified
            
            button = Gtk.Button.new_with_label(button_text)
            button.set_size_request(180, 80)
            button.add_css_class("quiz-choice")
            button.choice_data = choice
            button.connect('clicked', self._on_answer_selected)
            self.choices_flow.append(button)
    
    def _setup_flag_question(self, country_data):
        """Setup flag → country question"""
        self.question_label.set_markup(f"<span size='24000' weight='bold'>{_('Which country has this flag?')}</span>")
        self._load_flag_image(country_data['flag_url'])
    
    def _setup_country_question(self, country_data):
        """Setup country → flag question (simplified to country name)"""
        self.question_image.set_visible(False)
        self.question_label.set_markup(f"<span size='24000' weight='bold'>{_('Find the flag of:')} {country_data['name']}</span>")
    
    def _load_flag_image(self, flag_url):
        """Load flag image from URL"""
        try:
            response = requests.get(flag_url)
            if response.status_code == 200:
                loader = GdkPixbuf.PixbufLoader()
                loader.write(response.content)
                loader.close()
                pixbuf = loader.get_pixbuf()
                scaled = pixbuf.scale_simple(200, 130, GdkPixbuf.InterpType.BILINEAR)
                self.question_image.set_from_pixbuf(scaled)
                self.question_image.set_visible(True)
        except:
            self.question_image.set_from_icon_name("image-x-generic")
    
    def _on_answer_selected(self, button):
        """Handle answer selection"""
        correct = button.choice_data == self.current_country
        
        # Disable all buttons
        child = self.choices_flow.get_first_child()
        while child:
            child.get_child().set_sensitive(False)
            child = child.get_next_sibling()
        
        # Color feedback
        if correct:
            button.add_css_class("quiz-correct")
            SoundPlayer.play_success()
            self.questions_correct += 1
        else:
            button.add_css_class("quiz-wrong")
            # Highlight correct answer
            child = self.choices_flow.get_first_child()
            while child:
                btn = child.get_child()
                if btn.choice_data == self.current_country:
                    btn.add_css_class("quiz-correct")
                    break
                child = child.get_next_sibling()
            SoundPlayer.play_error()
        
        # Show fun fact
        country_id, country_data = self.current_country
        self.fact_label.set_markup(f"<span size='18000'><b>{country_data['name']}</b>\n{_('Capital')}: {country_data['capital']}\n\n💡 {country_data['fact']}</span>")
        self.fact_box.set_visible(True)
        
        self.on_answer(country_id, correct)
        self.next_button.set_visible(True)
    
    def _speak_fact(self, button):
        """Speak the fun fact"""
        country_id, country_data = self.current_country
        fact_text = f"{country_data['name']}. Capital: {country_data['capital']}. {country_data['fact']}"
        self.tts.speak(fact_text)
    
    def _show_results(self):
        """Show quiz results"""
        percentage = (self.questions_correct / (self.questions_asked - 1)) * 100
        
        # Clear UI
        child = self.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            self.remove(child)
            child = next_child
        
        # Results display
        results_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        results_box.set_halign(Gtk.Align.CENTER)
        results_box.set_valign(Gtk.Align.CENTER)
        
        # Trophy/medal based on performance
        if percentage >= 90:
            emoji = "🏆"
            message = _("Amazing! You're a flag expert!")
        elif percentage >= 70:
            emoji = "🥈"
            message = _("Great job! Keep learning!")
        elif percentage >= 50:
            emoji = "🥉"
            message = _("Good work! Practice makes perfect!")
        else:
            emoji = "⭐"
            message = _("Nice try! Every expert was once a beginner!")
        
        trophy_label = Gtk.Label()
        trophy_label.set_markup(f"<span size='80000'>{emoji}</span>")
        results_box.append(trophy_label)
        
        score_label = Gtk.Label()
        score_label.set_markup(f"<span size='32000' weight='bold'>{self.questions_correct}/{self.questions_asked-1} {_('Correct')}</span>")
        results_box.append(score_label)
        
        message_label = Gtk.Label()
        message_label.set_markup(f"<span size='20000'>{message}</span>")
        results_box.append(message_label)
        
        self.append(results_box)
        
        # Play appropriate sound
        if percentage >= 70:
            SoundPlayer.play_celebration()
        else:
            SoundPlayer.play_success()

class FlagExplorerWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title(_("Flag Explorer"))
        self.set_default_size(900, 700)
        
        self.tts = TTSManager()
        self.config_dir = Path.home() / '.config' / 'flaggleken'
        self.config_dir.mkdir(exist_ok=True)
        self.achievements = AchievementManager(self.config_dir)
        
        self._setup_ui()
        self._setup_shortcuts()
    
    def _setup_shortcuts(self):
        """Setup keyboard shortcuts"""
        # Ctrl+Q to quit
        quit_action = Gio.SimpleAction.new("quit", None)
        quit_action.connect("activate", lambda a, p: self.get_application().quit())
        self.add_action(quit_action)
        self.get_application().set_accels_for_action("win.quit", ["<Ctrl>Q"])
        
        # F5 to refresh
        refresh_action = Gio.SimpleAction.new("refresh", None)
        refresh_action.connect("activate", lambda a, p: self._show_region_selection())
        self.add_action(refresh_action)
        self.get_application().set_accels_for_action("win.refresh", ["F5"])
    
    def _setup_ui(self):
        """Setup the user interface"""
        # Header bar
        self.header = Adw.HeaderBar()
        self.set_titlebar(self.header)
        
        # Achievements button
        self.achievements_button = Gtk.Button.new_with_label("🏆 " + _("Achievements"))
        self.achievements_button.connect('clicked', self._show_achievements)
        self.header.pack_start(self.achievements_button)
        
        # Menu button
        menu_button = Gtk.MenuButton()
        menu_button.set_icon_name("open-menu-symbolic")
        self.header.pack_end(menu_button)
        
        # Menu model
        menu = Gio.Menu()
        menu.append(_("Achievements"), "win.achievements")
        menu.append(_("About"), "win.about")
        menu_button.set_menu_model(menu)
        
        # Add actions
        achievements_action = Gio.SimpleAction.new("achievements", None)
        achievements_action.connect("activate", self._show_achievements)
        self.add_action(achievements_action)
        
        about_action = Gio.SimpleAction.new("about", None)
        about_action.connect("activate", self._on_about)
        self.add_action(about_action)
        
        # Main stack
        self.main_stack = Adw.ViewStack()
        self.set_content(self.main_stack)
        
        self._show_region_selection()
    
    def _show_region_selection(self):
        """Show region selection screen"""
        self.main_stack.remove_all()
        
        # Main box
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=30)
        main_box.set_margin_start(40)
        main_box.set_margin_end(40)
        main_box.set_margin_top(40)
        main_box.set_margin_bottom(40)
        
        # Title
        title = Gtk.Label()
        title.set_markup(f"<span size='40000' weight='bold'>{_('Explore World Flags!')}</span>")
        title.add_css_class("title-1")
        main_box.append(title)
        
        subtitle = Gtk.Label()
        subtitle.set_markup(f"<span size='18000'>{_('Learn flags from different regions around the world')}</span>")
        subtitle.add_css_class("subtitle")
        main_box.append(subtitle)
        
        # Region grid
        flow_box = Gtk.FlowBox()
        flow_box.set_selection_mode(Gtk.SelectionMode.NONE)
        flow_box.set_max_children_per_line(3)
        flow_box.set_homogeneous(True)
        main_box.append(flow_box)
        
        for region_id, region_data in FLAGS_DATA.items():
            region_button = self._create_region_button(region_id, region_data)
            flow_box.append(region_button)
        
        page = Adw.ViewStackPage.new()
        page.set_child(main_box)
        page.set_name("region_selection")
        self.main_stack.add_page(page)
    
    def _create_region_button(self, region_id, region_data):
        """Create a region selection button"""
        button = Gtk.Button()
        button.set_size_request(250, 200)
        button.add_css_class("region-button")
        
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        
        # Icon
        icon_label = Gtk.Label()
        icon_label.set_markup(f"<span size='60000'>{region_data['icon']}</span>")
        box.append(icon_label)
        
        # Name
        name_label = Gtk.Label()
        name_label.set_markup(f"<span size='20000' weight='bold'>{region_data['name']}</span>")
        box.append(name_label)
        
        # Country count
        count_label = Gtk.Label()
        count_label.set_markup(f"<span size='16000'>{len(region_data['countries'])} {_('countries')}</span>")
        box.append(count_label)
        
        button.set_child(box)
        button.region_id = region_id
        button.connect('clicked', self._on_region_selected)
        
        return button
    
    def _on_region_selected(self, button):
        """Handle region selection"""
        region_id = button.region_id
        self._show_mode_selection(region_id)
        SoundPlayer.play_success()
    
    def _show_mode_selection(self, region_id):
        """Show mode selection screen"""
        region_data = FLAGS_DATA[region_id]
        
        # Main box
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=30)
        main_box.set_margin_start(40)
        main_box.set_margin_end(40)
        main_box.set_margin_top(40)
        main_box.set_margin_bottom(40)
        
        # Back button
        back_button = Gtk.Button.new_with_label("← " + _("Back to Regions"))
        back_button.add_css_class("flat")
        back_button.connect('clicked', lambda b: self._show_region_selection())
        main_box.append(back_button)
        
        # Title
        title = Gtk.Label()
        title.set_markup(f"<span size='32000' weight='bold'>{region_data['name']} - {_('Choose Activity')}</span>")
        title.add_css_class("title-2")
        main_box.append(title)
        
        # Mode buttons grid
        modes_grid = Gtk.Grid()
        modes_grid.set_row_spacing(15)
        modes_grid.set_column_spacing(15)
        modes_grid.set_halign(Gtk.Align.CENTER)
        main_box.append(modes_grid)
        
        # Quiz modes
        easy_btn = self._create_mode_button(_("🎯 Easy Quiz"), _("2 choices, learn basics"), "quiz", region_id, "easy")
        modes_grid.attach(easy_btn, 0, 0, 1, 1)
        
        medium_btn = self._create_mode_button(_("🎮 Medium Quiz"), _("4 choices, more challenge"), "quiz", region_id, "medium")
        modes_grid.attach(medium_btn, 1, 0, 1, 1)
        
        hard_btn = self._create_mode_button(_("🔥 Hard Quiz"), _("6 choices, expert level"), "quiz", region_id, "hard")
        modes_grid.attach(hard_btn, 2, 0, 1, 1)
        
        # Coloring mode (simplified for this demo)
        # color_btn = self._create_mode_button(_("🎨 Color Flags"), _("Paint flag outlines"), "coloring", region_id, None)
        # modes_grid.attach(color_btn, 0, 1, 1, 1)
        
        # Learn mode
        learn_btn = self._create_mode_button(_("📚 Learn Mode"), _("Explore flags and facts"), "learn", region_id, None)
        modes_grid.attach(learn_btn, 0, 1, 2, 1)
        
        page = Adw.ViewStackPage.new()
        page.set_child(main_box)
        page.set_name("mode_selection")
        self.main_stack.add_page(page)
    
    def _create_mode_button(self, title, description, mode, region_id, difficulty):
        """Create a mode selection button"""
        button = Gtk.Button()
        button.set_size_request(220, 120)
        button.add_css_class("mode-button")
        
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        
        title_label = Gtk.Label()
        title_label.set_markup(f"<span size='16000' weight='bold'>{title}</span>")
        box.append(title_label)
        
        desc_label = Gtk.Label()
        desc_label.set_markup(f"<span size='14000'>{description}</span>")
        desc_label.set_wrap(True)
        desc_label.set_max_width_chars(25)
        box.append(desc_label)
        
        button.set_child(box)
        button.mode = mode
        button.region_id = region_id
        button.difficulty = difficulty
        button.connect('clicked', self._on_mode_selected)
        
        return button
    
    def _on_mode_selected(self, button):
        """Handle mode selection"""
        mode = button.mode
        region_id = button.region_id
        difficulty = button.difficulty
        
        if mode == "quiz":
            self._show_quiz_mode(region_id, difficulty)
        elif mode == "learn":
            self._show_learn_mode(region_id)
        elif mode == "coloring":
            self._show_coloring_mode(region_id)
        
        SoundPlayer.play_success()
    
    def _show_quiz_mode(self, region_id, difficulty):
        """Show quiz mode"""
        region_data = FLAGS_DATA[region_id]
        
        # Main box
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        
        # Header
        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        header_box.set_margin_start(20)
        header_box.set_margin_end(20)
        header_box.set_margin_top(20)
        main_box.append(header_box)
        
        back_button = Gtk.Button.new_with_label("← " + _("Back"))
        back_button.connect('clicked', lambda b: self._show_mode_selection(region_id))
        header_box.append(back_button)
        
        title_label = Gtk.Label()
        title_label.set_markup(f"<span size='24000' weight='bold'>{region_data['name']} - {difficulty.title()} {_('Quiz')}</span>")
        title_label.set_hexpand(True)
        title_label.set_halign(Gtk.Align.CENTER)
        header_box.append(title_label)
        
        # Quiz widget
        def on_answer(country_id, correct):
            newly_unlocked = self.achievements.update_progress(correct, region_id)
            
            # Show achievement notifications
            for achievement in newly_unlocked:
                self._show_achievement_notification(achievement)
        
        quiz_widget = QuizWidget(region_data, 'flag_to_country', difficulty, on_answer, self.tts)
        main_box.append(quiz_widget)
        
        page = Adw.ViewStackPage.new()
        page.set_child(main_box)
        page.set_name("quiz_mode")
        self.main_stack.add_page(page)
    
    def _show_learn_mode(self, region_id):
        """Show learning mode with flag browser"""
        region_data = FLAGS_DATA[region_id]
        countries = list(region_data['countries'].items())
        current_index = 0
        
        # Main box
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        main_box.set_margin_start(20)
        main_box.set_margin_end(20)
        main_box.set_margin_top(20)
        main_box.set_margin_bottom(20)
        
        # Header
        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        header_box.set_margin_bottom(20)
        main_box.append(header_box)
        
        back_button = Gtk.Button.new_with_label("← " + _("Back"))
        back_button.connect('clicked', lambda b: self._show_mode_selection(region_id))
        header_box.append(back_button)
        
        title_label = Gtk.Label()
        title_label.set_markup(f"<span size='24000' weight='bold'>{_('Learn')} {region_data['name']}</span>")
        title_label.set_hexpand(True)
        title_label.set_halign(Gtk.Align.CENTER)
        header_box.append(title_label)
        
        # Content area
        content_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        content_box.set_halign(Gtk.Align.CENTER)
        main_box.append(content_box)
        
        # Flag and info display
        flag_image = Gtk.Image()
        flag_image.set_size_request(300, 200)
        content_box.append(flag_image)
        
        info_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        content_box.append(info_box)
        
        country_name_label = Gtk.Label()
        country_name_label.add_css_class("country-name")
        info_box.append(country_name_label)
        
        capital_label = Gtk.Label()
        info_box.append(capital_label)
        
        fact_label = Gtk.Label()
        fact_label.set_wrap(True)
        fact_label.set_max_width_chars(50)
        info_box.append(fact_label)
        
        # Speak button
        speak_button = Gtk.Button.new_with_label(_("🔊 Read Aloud"))
        speak_button.set_size_request(150, 50)
        speak_button.add_css_class("suggested-action")
        info_box.append(speak_button)
        
        # Navigation
        nav_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=20)
        nav_box.set_halign(Gtk.Align.CENTER)
        main_box.append(nav_box)
        
        prev_button = Gtk.Button.new_with_label("◀ " + _("Previous"))
        prev_button.set_size_request(120, 60)
        nav_box.append(prev_button)
        
        counter_label = Gtk.Label()
        counter_label.add_css_class("counter")
        nav_box.append(counter_label)
        
        next_button = Gtk.Button.new_with_label(_("Next") + " ▶")
        next_button.set_size_request(120, 60)
        nav_box.append(next_button)
        
        def update_display():
            nonlocal current_index
            country_id, country_data = countries[current_index]
            
            # Load flag image
            try:
                response = requests.get(country_data['flag_url'])
                if response.status_code == 200:
                    loader = GdkPixbuf.PixbufLoader()
                    loader.write(response.content)
                    loader.close()
                    pixbuf = loader.get_pixbuf()
                    scaled = pixbuf.scale_simple(300, 200, GdkPixbuf.InterpType.BILINEAR)
                    flag_image.set_from_pixbuf(scaled)
            except:
                flag_image.set_from_icon_name("image-x-generic")
            
            # Update info
            country_name_label.set_markup(f"<span size='28000' weight='bold'>{country_data['name']}</span>")
            capital_label.set_markup(f"<span size='18000'><b>{_('Capital')}:</b> {country_data['capital']}</span>")
            fact_label.set_markup(f"<span size='16000'>💡 {country_data['fact']}</span>")
            
            # Update counter
            counter_label.set_markup(f"<span size='18000' weight='bold'>{current_index + 1} / {len(countries)}</span>")
            
            # Update button states
            prev_button.set_sensitive(current_index > 0)
            next_button.set_sensitive(current_index < len(countries) - 1)
        
        def go_prev(button):
            nonlocal current_index
            if current_index > 0:
                current_index -= 1
                update_display()
                SoundPlayer.play_success()
        
        def go_next(button):
            nonlocal current_index
            if current_index < len(countries) - 1:
                current_index += 1
                update_display()
                SoundPlayer.play_success()
        
        def speak_info(button):
            country_id, country_data = countries[current_index]
            text = f"{country_data['name']}. Capital: {country_data['capital']}. Fun fact: {country_data['fact']}"
            self.tts.speak(text)
        
        prev_button.connect('clicked', go_prev)
        next_button.connect('clicked', go_next)
        speak_button.connect('clicked', speak_info)
        
        # Initialize display
        update_display()
        
        page = Adw.ViewStackPage.new()
        page.set_child(main_box)
        page.set_name("learn_mode")
        self.main_stack.add_page(page)
    
    def _show_achievements(self, action=None, param=None):
        """Show achievements dialog"""
        dialog = Adw.MessageDialog.new(self, _("Achievements"), "")
        
        # Build achievement text
        achievement_text = ""
        unlocked_count = 0
        
        for achievement_id, achievement_data in self.achievements.achievements.items():
            if achievement_data['unlocked']:
                achievement_text += f"✅ {achievement_data['name']}\n"
                unlocked_count += 1
            else:
                achievement_text += f"🔒 {achievement_data['name']}\n"
        
        progress_text = f"{_('Unlocked')}: {unlocked_count}/5\n\n{achievement_text}"
        dialog.set_body(progress_text)
        
        dialog.add_response("ok", _("Awesome!"))
        dialog.set_response_appearance("ok", Adw.ResponseAppearance.SUGGESTED)
        dialog.present()
    
    def _show_achievement_notification(self, achievement):
        """Show achievement unlock notification"""
        dialog = Adw.MessageDialog.new(
            self,
            _("Achievement Unlocked! 🎉"),
            f"🏆 {achievement['name']}\n\n{achievement['description']}"
        )
        dialog.add_response("ok", _("Fantastic!"))
        dialog.set_response_appearance("ok", Adw.ResponseAppearance.SUGGESTED)
        dialog.present()
        SoundPlayer.play_achievement()
    
    def _on_about(self, action, param):
        """Show about dialog"""
        about = Adw.AboutDialog()
        about.set_application_name(_("Flag Explorer"))
        about.set_version("1.0.0")
        about.set_developer_name("Your Name")
        about.set_license_type(Gtk.License.GPL_3_0)
        about.set_comments(_("Learn world flags through fun games and exploration"))
        about.set_website("https://github.com/yeager/flaggleken")
        about.set_issue_url("https://github.com/yeager/flaggleken/issues")
        about.present(self)

class FlagExplorerApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.example.flaggleken")
        self.connect("activate", self._on_activate)
    
    def _on_activate(self, app):
        """Activate callback"""
        # Check if this is first run
        config_dir = Path.home() / '.config' / 'flaggleken'
        first_run_file = config_dir / '.first_run'
        
        if not first_run_file.exists():
            self._show_welcome_dialog()
            config_dir.mkdir(exist_ok=True)
            first_run_file.touch()
        
        # Create and show main window
        window = FlagExplorerWindow(self)
        window.present()
        
        # Load CSS
        self._load_css()
    
    def _show_welcome_dialog(self):
        """Show welcome dialog on first run"""
        dialog = Adw.MessageDialog.new(
            None,
            _("Welcome to Flag Explorer! 🌍"),
            _("Discover flags from around the world! Learn about different countries, their capitals, and fun facts. Can you unlock all achievements?")
        )
        dialog.add_response("ok", _("Let's Explore!"))
        dialog.set_response_appearance("ok", Adw.ResponseAppearance.SUGGESTED)
        dialog.present()
        SoundPlayer.play_celebration()
    
    def _load_css(self):
        """Load custom CSS styles"""
        css_provider = Gtk.CssProvider()
        css = """
        /* ACCESSIBILITY: Large text for children with cognitive disabilities */
        * {
            font-size: 16px;
            font-weight: 500;
        }
        
        .title-1 {
            font-size: 40px;
            font-weight: 700;
            color: #1976D2;
        }
        
        .title-2 {
            font-size: 32px;
            font-weight: 600;
            color: #1976D2;
        }
        
        .subtitle {
            font-size: 18px;
            color: #424242;
        }
        
        button {
            font-size: 18px;
            font-weight: 600;
            min-height: 60px;
            border-radius: 12px;
            border: 3px solid transparent;
        }
        
        .region-button {
            background: linear-gradient(45deg, #E8F5E8, #C8E6C9);
            border: 3px solid #4CAF50;
            margin: 10px;
        }
        
        .region-button:hover {
            background: linear-gradient(45deg, #C8E6C9, #A5D6A7);
            transform: scale(1.05);
        }
        
        .mode-button {
            background: linear-gradient(45deg, #FFF3E0, #FFE0B2);
            border: 3px solid #FF9800;
            margin: 5px;
        }
        
        .mode-button:hover {
            background: linear-gradient(45deg, #FFE0B2, #FFCC02);
            transform: scale(1.05);
        }
        
        .quiz-question {
            font-size: 24px;
            font-weight: 600;
            color: #1976D2;
        }
        
        .quiz-choice {
            background: #F5F5F5;
            border: 3px solid #9E9E9E;
            min-height: 80px;
            font-size: 18px;
            font-weight: 600;
            margin: 5px;
        }
        
        .quiz-choice:hover {
            background: #EEEEEE;
            transform: scale(1.02);
        }
        
        .quiz-correct {
            background: #C8E6C9 !important;
            border-color: #4CAF50 !important;
            color: #1B5E20;
        }
        
        .quiz-wrong {
            background: #FFCDD2 !important;
            border-color: #F44336 !important;
            color: #B71C1C;
        }
        
        .fun-fact {
            background: linear-gradient(45deg, #F3E5F5, #E1BEE7);
            border: 3px solid #9C27B0;
            border-radius: 16px;
            padding: 20px;
            margin: 10px 0;
        }
        
        .country-name {
            font-size: 28px;
            font-weight: 700;
            color: #1976D2;
        }
        
        .counter {
            font-size: 18px;
            font-weight: 600;
            color: #1976D2;
            padding: 10px 20px;
            background: #E3F2FD;
            border-radius: 20px;
            border: 2px solid #2196F3;
        }
        
        .suggested-action {
            background: #4CAF50;
            color: #FFFFFF;
            border: 3px solid #2E7D32;
        }
        
        .suggested-action:hover {
            background: #66BB6A;
        }
        """
        css_provider.load_from_data(css.encode())
        
        display = Gdk.Display.get_default()
        Gtk.StyleContext.add_provider_for_display(
            display, css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

def main():
    app = FlagExplorerApp()
    app.run(sys.argv)

if __name__ == "__main__":
    main()