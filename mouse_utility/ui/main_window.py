"""
Main Application Window - High-performance UI
Built with CustomTkinter for modern look and responsive performance
"""

import customtkinter as ctk
import logging
from typing import Optional, Callable
import threading

from core.device_manager import DeviceManager, MouseDevice
from core.dpi_controller import DPIController
from core.poll_rate import PollRateController
from core.button_mapper import ButtonMapper

logger = logging.getLogger(__name__)


class MainWindow(ctk.CTk):
    """
    Main application window with optimized rendering
    Features:
    - Async device operations to prevent UI freezing
    - Efficient widget updates
    - Modern dark theme
    """
    
    def __init__(self):
        super().__init__()
        
        # Configure main window
        self.title("Arcade Mouse Utility")
        self.geometry("900x650")
        self.minsize(800, 600)
        
        # Set appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Initialize core components
        self.device_manager = DeviceManager()
        self.dpi_controller: Optional[DPIController] = None
        self.poll_rate_controller: Optional[PollRateController] = None
        self.button_mapper: Optional[ButtonMapper] = None
        
        # State
        self._device_connected = False
        self._refresh_scheduled = False
        
        # Build UI
        self._create_ui()
        
        # Initialize device manager in background
        self.after(100, self._init_device_manager)
        
        # Handle window close
        self.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _create_ui(self):
        """Create the main user interface"""
        # Configure grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Create sidebar
        self._create_sidebar()
        
        # Create main content area
        self._create_content_area()
        
        # Create status bar
        self._create_status_bar()
    
    def _create_sidebar(self):
        """Create left sidebar with navigation"""
        self.sidebar = ctk.CTkFrame(self, width=180, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_rowconfigure(6, weight=1)
        
        # Logo/Title
        self.logo_label = ctk.CTkLabel(
            self.sidebar,
            text="🖱️\nArcade\nMouse",
            font=ctk.CTkFont(size=20, weight="bold"),
            justify="center"
        )
        self.logo_label.grid(row=0, column=0, pady=(20, 30), padx=10)
        
        # Navigation buttons
        nav_buttons = [
            ("Dashboard", self._show_dashboard),
            ("DPI Settings", self._show_dpi),
            ("Poll Rate", self._show_poll_rate),
            ("Button Map", self._show_buttons),
            ("Profiles", self._show_profiles),
            ("Settings", self._show_settings)
        ]
        
        self.nav_btns = []
        for i, (text, command) in enumerate(nav_buttons, start=1):
            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                command=command,
                height=40,
                anchor="w",
                padx=20
            )
            btn.grid(row=i, column=0, pady=5, padx=10, sticky="ew")
            self.nav_btns.append(btn)
        
        # Device status indicator
        self.device_status_label = ctk.CTkLabel(
            self.sidebar,
            text="● Disconnected",
            text_color="gray",
            font=ctk.CTkFont(size=12)
        )
        self.device_status_label.grid(row=7, column=0, pady=20, padx=10)
    
    def _create_content_area(self):
        """Create main content area"""
        self.content_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
        
        # Container for dynamic content
        self.content_container = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.content_container.grid(row=0, column=0, sticky="nsew")
        
        # Show dashboard initially
        self._show_dashboard()
    
    def _create_status_bar(self):
        """Create bottom status bar"""
        self.status_bar = ctk.CTkFrame(self, height=30, corner_radius=0)
        self.status_bar.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.status_bar.grid_columnconfigure(0, weight=1)
        
        self.status_label = ctk.CTkLabel(
            self.status_bar,
            text="Ready",
            font=ctk.CTkFont(size=11)
        )
        self.status_label.grid(row=0, column=0, padx=20, sticky="w")
        
        self.version_label = ctk.CTkLabel(
            self.status_bar,
            text="v1.0.0 | High Performance Mode",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        self.version_label.grid(row=0, column=1, padx=20, sticky="e")
    
    def _init_device_manager(self):
        """Initialize device manager in background thread"""
        def init():
            success = self.device_manager.initialize()
            if success:
                devices = self.device_manager.scan_devices()
                if devices:
                    self.after(0, lambda: self._on_device_found(devices[0]))
                else:
                    self.after(0, lambda: self._update_status("No device found"))
            else:
                self.after(0, lambda: self._update_status("Initialization failed"))
        
        thread = threading.Thread(target=init, daemon=True)
        thread.start()
    
    def _on_device_found(self, device: MouseDevice):
        """Handle device discovery"""
        self._connect_to_device(device)
    
    def _connect_to_device(self, device: MouseDevice):
        """Connect to discovered device"""
        def connect():
            success = self.device_manager.connect(device)
            if success:
                # Initialize controllers
                self.dpi_controller = DPIController(self.device_manager)
                self.dpi_controller.initialize()
                
                self.poll_rate_controller = PollRateController(self.device_manager)
                self.poll_rate_controller.initialize()
                
                self.button_mapper = ButtonMapper(self.device_manager)
                self.button_mapper.initialize()
                
                self._device_connected = True
                self.after(0, lambda: self._update_device_status(True, device.device_name))
                self.after(0, lambda: self._update_status(f"Connected: {device.device_name}"))
                self.after(0, self._refresh_dashboard)
            else:
                self.after(0, lambda: self._update_status("Connection failed"))
        
        thread = threading.Thread(target=connect, daemon=True)
        thread.start()
    
    def _update_device_status(self, connected: bool, device_name: str = ""):
        """Update device status indicator"""
        if connected:
            self.device_status_label.configure(
                text=f"● Connected\n{device_name[:20]}",
                text_color="#00ff00"
            )
        else:
            self.device_status_label.configure(
                text="● Disconnected",
                text_color="gray"
            )
    
    def _update_status(self, message: str):
        """Update status bar message"""
        self.status_label.configure(text=message)
    
    def _clear_content(self):
        """Clear content area"""
        for widget in self.content_container.winfo_children():
            widget.destroy()
    
    def _show_dashboard(self):
        """Show dashboard view"""
        self._clear_content()
        
        # Title
        title = ctk.CTkLabel(
            self.content_container,
            text="Dashboard",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.grid(row=0, column=0, pady=(0, 20), sticky="w")
        
        # Status cards container
        cards_frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        cards_frame.grid(row=1, column=0, sticky="ew")
        cards_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # DPI Card
        dpi_card = self._create_stat_card(
            cards_frame,
            "Current DPI",
            "1600",
            "📊"
        )
        dpi_card.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        # Poll Rate Card
        poll_card = self._create_stat_card(
            cards_frame,
            "Polling Rate",
            "1000 Hz",
            "⚡"
        )
        poll_card.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        # Profile Card
        profile_card = self._create_stat_card(
            cards_frame,
            "Active Profile",
            "Default",
            "📁"
        )
        profile_card.grid(row=0, column=2, padx=10, pady=10, sticky="ew")
        
        # Quick actions
        actions_frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        actions_frame.grid(row=2, column=0, pady=20, sticky="w")
        
        ctk.CTkLabel(
            actions_frame,
            text="Quick Actions:",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, pady=(0, 10), sticky="w")
        
        ctk.CTkButton(
            actions_frame,
            text="Cycle DPI",
            command=self._cycle_dpi,
            width=120
        ).grid(row=1, column=0, padx=5, pady=5)
        
        ctk.CTkButton(
            actions_frame,
            text="Increase Poll Rate",
            command=self._increase_poll_rate,
            width=120
        ).grid(row=1, column=1, padx=5, pady=5)
        
        ctk.CTkButton(
            actions_frame,
            text="Reset All",
            command=self._reset_all,
            width=120,
            fg_color="#dc3545"
        ).grid(row=1, column=2, padx=5, pady=5)
    
    def _create_stat_card(self, parent, title: str, value: str, icon: str) -> ctk.CTkFrame:
        """Create a statistics card widget"""
        card = ctk.CTkFrame(parent, height=120)
        
        ctk.CTkLabel(
            card,
            text=icon,
            font=ctk.CTkFont(size=32)
        ).pack(pady=(15, 5))
        
        ctk.CTkLabel(
            card,
            text=value,
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack()
        
        ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack()
        
        return card
    
    def _show_dpi(self):
        """Show DPI settings view"""
        self._clear_content()
        
        title = ctk.CTkLabel(
            self.content_container,
            text="DPI Settings",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.grid(row=0, column=0, pady=(0, 20), sticky="w")
        
        info = ctk.CTkLabel(
            self.content_container,
            text="Configure up to 5 DPI levels. Click to switch between them.",
            font=ctk.CTkFont(size=14)
        )
        info.grid(row=1, column=0, pady=(0, 20), sticky="w")
        
        # DPI level selectors would go here
        placeholder = ctk.CTkLabel(
            self.content_container,
            text="[DPI Level Controls]\n\nOptimized slider controls for instant DPI adjustment\nSupports: 100 - 25600 DPI",
            font=ctk.CTkFont(size=16),
            justify="center"
        )
        placeholder.grid(row=2, column=0, pady=40)
    
    def _show_poll_rate(self):
        """Show polling rate settings view"""
        self._clear_content()
        
        title = ctk.CTkLabel(
            self.content_container,
            text="Polling Rate",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.grid(row=0, column=0, pady=(0, 20), sticky="w")
        
        info = ctk.CTkLabel(
            self.content_container,
            text="Higher polling rates reduce input lag but increase CPU usage.\nRecommended: 1000Hz for gaming, 125-500Hz for productivity.",
            font=ctk.CTkFont(size=14)
        )
        info.grid(row=1, column=0, pady=(0, 20), sticky="w")
        
        placeholder = ctk.CTkLabel(
            self.content_container,
            text="[Polling Rate Selector]\n\nAvailable: 125Hz, 250Hz, 500Hz, 1000Hz, 2000Hz, 4000Hz, 8000Hz",
            font=ctk.CTkFont(size=16),
            justify="center"
        )
        placeholder.grid(row=2, column=0, pady=40)
    
    def _show_buttons(self):
        """Show button mapping view"""
        self._clear_content()
        
        title = ctk.CTkLabel(
            self.content_container,
            text="Button Mapping",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.grid(row=0, column=0, pady=(0, 20), sticky="w")
        
        placeholder = ctk.CTkLabel(
            self.content_container,
            text="[Button Configuration]\n\nRemap mouse buttons and create macros\nSupported actions: Click, Double-click, Keyboard keys, Macros",
            font=ctk.CTkFont(size=16),
            justify="center"
        )
        placeholder.grid(row=1, column=0, pady=40)
    
    def _show_profiles(self):
        """Show profiles view"""
        self._clear_content()
        
        title = ctk.CTkLabel(
            self.content_container,
            text="Profiles",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.grid(row=0, column=0, pady=(0, 20), sticky="w")
        
        placeholder = ctk.CTkLabel(
            self.content_container,
            text="[Profile Management]\n\nSave and load multiple configurations\nSwitch profiles automatically by application",
            font=ctk.CTkFont(size=16),
            justify="center"
        )
        placeholder.grid(row=1, column=0, pady=40)
    
    def _show_settings(self):
        """Show settings view"""
        self._clear_content()
        
        title = ctk.CTkLabel(
            self.content_container,
            text="Settings",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.grid(row=0, column=0, pady=(0, 20), sticky="w")
        
        placeholder = ctk.CTkLabel(
            self.content_container,
            text="[Application Settings]\n\nTheme, language, startup options, and advanced configuration",
            font=ctk.CTkFont(size=16),
            justify="center"
        )
        placeholder.grid(row=1, column=0, pady=40)
    
    def _refresh_dashboard(self):
        """Refresh dashboard with current values"""
        if not self._device_connected:
            return
        
        # Update values from controllers
        if self.dpi_controller:
            dpi = self.dpi_controller.get_current_dpi()
            # Would update the DPI card value
        
        if self.poll_rate_controller:
            rate = self.poll_rate_controller.get_current_rate()
            # Would update the poll rate card value
    
    def _cycle_dpi(self):
        """Cycle to next DPI level"""
        if self.dpi_controller:
            self.dpi_controller.next_level()
            self._update_status(f"DPI switched to level {self.dpi_controller.get_active_level()}")
            self._refresh_dashboard()
    
    def _increase_poll_rate(self):
        """Increase polling rate"""
        if self.poll_rate_controller:
            self.poll_rate_controller.next_rate()
            self._update_status(f"Poll rate set to {self.poll_rate_controller.get_current_rate()}Hz")
    
    def _reset_all(self):
        """Reset all settings to defaults"""
        if self.dpi_controller:
            self.dpi_controller.reset_to_defaults()
        if self.button_mapper:
            self.button_mapper.reset_all()
        self._update_status("All settings reset to defaults")
        self._refresh_dashboard()
    
    def _on_close(self):
        """Handle window close event"""
        logger.info("Shutting down...")
        
        # Cleanup
        if self.device_manager:
            self.device_manager.cleanup()
        
        self.destroy()


def run_app():
    """Start the application"""
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    run_app()
