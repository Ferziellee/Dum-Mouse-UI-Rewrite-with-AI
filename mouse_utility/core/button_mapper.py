"""
Button Mapper - High-performance button remapping
Optimized for instant response with minimal overhead
"""

import logging
from typing import Dict, Optional, Callable, List
from enum import IntEnum

logger = logging.getLogger(__name__)


class MouseButton(IntEnum):
    """Standard mouse button mappings"""
    LEFT = 0x01
    RIGHT = 0x02
    MIDDLE = 0x04
    BACK = 0x08
    FORWARD = 0x10
    SIDE_1 = 0x20
    SIDE_2 = 0x40
    DPI_CYCLE = 0x80


class ButtonAction(IntEnum):
    """Available button actions"""
    NONE = 0x00
    CLICK = 0x01
    DOUBLE_CLICK = 0x02
    MIDDLE_CLICK = 0x03
    BACK = 0x04
    FORWARD = 0x05
    DPI_UP = 0x06
    DPI_DOWN = 0x07
    POLLING_UP = 0x08
    POLLING_DOWN = 0x09
    DPI_CYCLE = 0x0A
    MACRO_1 = 0x10
    MACRO_2 = 0x11
    MACRO_3 = 0x12
    KEYBOARD_KEY = 0x20


class ButtonMapper:
    """
    Manages button remapping and macro configuration
    Supports custom key bindings and macros
    """
    
    # Default button mappings
    DEFAULT_MAPPINGS = {
        MouseButton.LEFT: ButtonAction.CLICK,
        MouseButton.RIGHT: ButtonAction.CLICK,
        MouseButton.MIDDLE: ButtonAction.MIDDLE_CLICK,
        MouseButton.BACK: ButtonAction.BACK,
        MouseButton.FORWARD: ButtonAction.FORWARD,
        MouseButton.DPI_CYCLE: ButtonAction.DPI_CYCLE
    }
    
    def __init__(self, device_manager):
        self._device_manager = device_manager
        self._mappings: Dict[MouseButton, ButtonAction] = {}
        self._macros: Dict[int, List[int]] = {}  # macro_id -> key codes
        self._initialized = False
        
    def initialize(self) -> bool:
        """Initialize button mapper with default mappings"""
        self._mappings = self.DEFAULT_MAPPINGS.copy()
        self._macros = {}
        self._initialized = True
        logger.info("Button mapper initialized with default mappings")
        return True
    
    def get_mapping(self, button: MouseButton) -> ButtonAction:
        """Get current action for a button"""
        return self._mappings.get(button, ButtonAction.NONE)
    
    def set_mapping(self, button: MouseButton, action: ButtonAction) -> bool:
        """
        Remap a button to a new action
        Returns True if successful
        """
        if button not in MouseButton:
            logger.error(f"Invalid button: {button}")
            return False
        
        self._mappings[button] = action
        
        # Send command to device
        return self._send_mapping_command(button, action)
    
    def reset_button(self, button: MouseButton) -> bool:
        """Reset a button to its default mapping"""
        if button in self.DEFAULT_MAPPINGS:
            return self.set_mapping(button, self.DEFAULT_MAPPINGS[button])
        return False
    
    def reset_all(self) -> None:
        """Reset all buttons to default mappings"""
        self._mappings = self.DEFAULT_MAPPINGS.copy()
        self._save_all_mappings()
        logger.info("All button mappings reset to defaults")
    
    def create_macro(self, macro_id: int, key_codes: List[int]) -> bool:
        """
        Create a macro with specified key codes
        macro_id: 1-3 (supported by most mice)
        key_codes: list of USB HID key codes to press in sequence
        """
        if not 1 <= macro_id <= 3:
            logger.error("Macro ID must be between 1 and 3")
            return False
        
        if len(key_codes) > 16:
            logger.warning("Macro limited to 16 key presses")
            key_codes = key_codes[:16]
        
        self._macros[macro_id] = key_codes
        
        # Send macro to device
        return self._send_macro_command(macro_id, key_codes)
    
    def get_macro(self, macro_id: int) -> Optional[List[int]]:
        """Get macro key codes"""
        return self._macros.get(macro_id)
    
    def delete_macro(self, macro_id: int) -> bool:
        """Delete a macro"""
        if macro_id in self._macros:
            del self._macros[macro_id]
            return True
        return False
    
    def get_all_mappings(self) -> Dict[str, str]:
        """Get all button mappings as dictionary"""
        return {
            button.name: action.name
            for button, action in self._mappings.items()
        }
    
    def _send_mapping_command(self, button: MouseButton, action: ButtonAction) -> bool:
        """Send button mapping command to device"""
        if not self._device_manager.is_connected():
            logger.debug("Device not connected, simulating button mapping")
            return True
        
        # Command format: [report_id, command, button, action]
        command = bytes([0x05, 0x04, int(button), int(action)])
        
        success = self._device_manager.send_command(command)
        if success:
            logger.debug(f"Mapped {button.name} to {action.name}")
        return success
    
    def _send_macro_command(self, macro_id: int, key_codes: List[int]) -> bool:
        """Send macro configuration to device"""
        if not self._device_manager.is_connected():
            logger.debug("Device not connected, simulating macro creation")
            return True
        
        # Command format varies by device - simplified version
        # In practice, macros may require multiple reports
        command = bytes([0x05, 0x05, macro_id, len(key_codes)]) + bytes(key_codes[:8])
        
        success = self._device_manager.send_command(command)
        if success:
            logger.info(f"Macro {macro_id} created with {len(key_codes)} keys")
        return success
    
    def _save_all_mappings(self) -> bool:
        """Save all mappings to device"""
        if not self._device_manager.is_connected():
            return True
        
        for button, action in self._mappings.items():
            self._send_mapping_command(button, action)
        
        return True
    
    def get_status(self) -> dict:
        """Get current button mapping status"""
        return {
            'mappings': self.get_all_mappings(),
            'macros': {k: v for k, v in self._macros.items()}
        }
