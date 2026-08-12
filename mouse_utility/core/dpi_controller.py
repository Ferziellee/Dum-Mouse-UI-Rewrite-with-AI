"""
DPI Controller - High-performance DPI adjustment
Optimized for instant DPI changes with minimal latency
"""

import logging
from typing import Optional, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class DPILevel:
    """Represents a DPI level configuration"""
    level: int
    dpi: int
    active: bool = False
    
    def to_dict(self):
        return {
            'level': self.level,
            'dpi': self.dpi,
            'active': self.active
        }


class DPIController:
    """
    Manages DPI settings for gaming mice
    Supports multiple DPI levels and instant switching
    """
    
    # Common DPI steps for gaming mice
    DPI_STEPS = [100, 200, 400, 800, 1000, 1200, 1600, 2000, 2400, 3200, 4000, 5000, 6400, 7200, 10000, 12800, 16000, 25600]
    
    # Default DPI levels
    DEFAULT_LEVELS = [800, 1600, 2400, 3200, 6400]
    
    def __init__(self, device_manager):
        self._device_manager = device_manager
        self._current_dpi: int = 1600
        self._levels: List[DPILevel] = []
        self._active_level: int = 0
        self._initialized = False
        
    def initialize(self) -> bool:
        """Initialize DPI controller with default levels"""
        self._levels = [
            DPILevel(level=i, dpi=dpi, active=(i == 0))
            for i, dpi in enumerate(self.DEFAULT_LEVELS)
        ]
        self._current_dpi = self.DEFAULT_LEVELS[0]
        self._active_level = 0
        self._initialized = True
        logger.info(f"DPI controller initialized with {len(self._levels)} levels")
        return True
    
    def get_current_dpi(self) -> int:
        """Get current DPI setting"""
        return self._current_dpi
    
    def get_active_level(self) -> int:
        """Get current active DPI level index"""
        return self._active_level
    
    def get_levels(self) -> List[DPILevel]:
        """Get all configured DPI levels"""
        return self._levels
    
    def set_dpi(self, dpi: int, level: Optional[int] = None) -> bool:
        """
        Set DPI value
        If level is specified, updates that specific level
        Otherwise updates current active level
        """
        if dpi not in self.DPI_STEPS:
            # Find closest valid DPI
            dpi = min(self.DPI_STEPS, key=lambda x: abs(x - dpi))
            logger.warning(f"DPI {dpi} not standard, using closest: {dpi}")
        
        target_level = level if level is not None else self._active_level
        
        if 0 <= target_level < len(self._levels):
            self._levels[target_level].dpi = dpi
            if target_level == self._active_level:
                self._current_dpi = dpi
            
            # Send command to device
            return self._send_dpi_command(dpi, target_level)
        
        logger.error(f"Invalid DPI level: {target_level}")
        return False
    
    def switch_level(self, level: int) -> bool:
        """
        Switch to a different DPI level
        Returns True if successful
        """
        if 0 <= level < len(self._levels):
            # Update active status
            for i, lvl in enumerate(self._levels):
                lvl.active = (i == level)
            
            self._active_level = level
            self._current_dpi = self._levels[level].dpi
            
            # Send command to device
            return self._send_level_command(level)
        
        logger.error(f"Invalid level: {level}")
        return False
    
    def next_level(self) -> bool:
        """Switch to next DPI level (circular)"""
        next_lvl = (self._active_level + 1) % len(self._levels)
        return self.switch_level(next_lvl)
    
    def previous_level(self) -> bool:
        """Switch to previous DPI level (circular)"""
        prev_lvl = (self._active_level - 1) % len(self._levels)
        return self.switch_level(prev_lvl)
    
    def add_level(self, dpi: int) -> bool:
        """Add a new DPI level"""
        if len(self._levels) >= 5:
            logger.warning("Maximum 5 DPI levels supported")
            return False
        
        new_level = DPILevel(
            level=len(self._levels),
            dpi=dpi,
            active=False
        )
        self._levels.append(new_level)
        return True
    
    def remove_level(self, level: int) -> bool:
        """Remove a DPI level (must have at least 2 levels)"""
        if len(self._levels) <= 2:
            logger.warning("Minimum 2 DPI levels required")
            return False
        
        if 0 <= level < len(self._levels):
            self._levels.pop(level)
            # Re-index levels
            for i, lvl in enumerate(self._levels):
                lvl.level = i
            return True
        
        return False
    
    def reset_to_defaults(self) -> None:
        """Reset DPI levels to defaults"""
        self.initialize()
        logger.info("DPI levels reset to defaults")
    
    def _send_dpi_command(self, dpi: int, level: int) -> bool:
        """Send DPI configuration command to device"""
        if not self._device_manager.is_connected():
            logger.debug("Device not connected, simulating DPI change")
            return True
        
        # Command format: [report_id, command, level, dpi_low, dpi_high, ...]
        # This is a generic format - actual protocol may vary by manufacturer
        command = bytes([0x05, 0x01, level, dpi & 0xFF, (dpi >> 8) & 0xFF])
        
        success = self._device_manager.send_command(command)
        if success:
            logger.debug(f"DPI set to {dpi} at level {level}")
        return success
    
    def _send_level_command(self, level: int) -> bool:
        """Send level switch command to device"""
        if not self._device_manager.is_connected():
            logger.debug("Device not connected, simulating level switch")
            return True
        
        # Command to switch active DPI level
        command = bytes([0x05, 0x02, level])
        
        success = self._device_manager.send_command(command)
        if success:
            logger.debug(f"Switched to DPI level {level}")
        return success
    
    def get_status(self) -> dict:
        """Get current DPI status"""
        return {
            'current_dpi': self._current_dpi,
            'active_level': self._active_level,
            'total_levels': len(self._levels),
            'levels': [lvl.to_dict() for lvl in self._levels]
        }
