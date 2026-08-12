#!/usr/bin/env python3
"""
Arcade Mouse Utility - Main Entry Point
High-performance open-source mouse configuration tool

Usage:
    python main.py
"""

import sys
import logging
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(Path.home() / '.arcade_mouse_utility' / 'app.log', mode='a')
    ]
)

logger = logging.getLogger(__name__)


def check_dependencies():
    """Check if required dependencies are installed"""
    missing = []
    
    try:
        import customtkinter
    except ImportError:
        missing.append('customtkinter')
    
    try:
        import pywinusb
    except ImportError:
        logger.info("pywinusb not found - running in simulation mode")
    
    if missing:
        logger.error(f"Missing dependencies: {', '.join(missing)}")
        logger.info("Install with: pip install -r requirements.txt")
        return False
    
    return True


def main():
    """Main entry point"""
    logger.info("=" * 50)
    logger.info("Arcade Mouse Utility v1.0.0")
    logger.info("High-Performance Open-Source Mouse Driver")
    logger.info("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        logger.error("Please install required dependencies")
        sys.exit(1)
    
    # Import and run UI
    try:
        from ui.main_window import run_app
        logger.info("Starting application...")
        run_app()
    except Exception as e:
        logger.error(f"Application error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
