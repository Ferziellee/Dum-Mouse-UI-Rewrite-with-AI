# Arcade Mouse Utility

A high-performance, open-source mouse configuration tool designed as a modern replacement for proprietary mouse drivers.

## Features

- **High Performance**: Built with efficient Python and native bindings for minimal latency
- **DPI Configuration**: Adjust mouse sensitivity on the fly (100 - 25600 DPI)
- **Polling Rate Control**: Optimize polling rate (125Hz - 8000Hz) for gaming or productivity
- **Button Remapping**: Customize button functions and create macros
- **RGB Lighting Control**: Configure lighting effects (if supported by device)
- **Profile Management**: Save and load multiple configurations
- **Low Resource Usage**: Optimized to run in the background with minimal overhead
- **Modern UI**: Clean, responsive interface using CustomTkinter

## Requirements

- Python 3.8+
- CustomTkinter (for modern UI)
- pywinusb or hidapi (for device communication on Windows)
- tkinter (usually included with Python)

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# On Linux, you may need to install tkinter:
# Ubuntu/Debian: sudo apt-get install python3-tk
# Fedora: sudo dnf install python3-tkinter
```

## Usage

```bash
# Run the application
python main.py
```

## Project Structure

```
mouse_utility/
├── main.py              # Application entry point
├── requirements.txt     # Dependencies
├── README.md           # This file
├── core/
│   ├── __init__.py
│   ├── device_manager.py    # Device detection and communication
│   ├── dpi_controller.py    # DPI adjustment logic
│   ├── poll_rate.py         # Polling rate configuration
│   └── button_mapper.py     # Button remapping functionality
├── ui/
│   ├── __init__.py
│   ├── main_window.py       # Main application window
│   └── (additional widgets)
└── config/
    ├── __init__.py
    └── settings.py          # Configuration management
```

## Performance Optimizations

This rewrite focuses on eliminating lag through:

1. **Async Operations**: Device communication runs in background threads
2. **Efficient Event Handling**: Minimal UI updates, batched operations
3. **Optimized Data Structures**: Using dataclasses and typed collections
4. **Lazy Loading**: Components initialized only when needed
5. **Thread-Safe Config**: Lock-based synchronization for settings

## Supported Devices

- Arcade PRO GM-381 (primary target)
- Other gaming mice with standard HID protocols
- Runs in simulation mode if no compatible device found

## License

MIT License
