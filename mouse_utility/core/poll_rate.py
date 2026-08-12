"""
Poll Rate Controller - High-performance polling rate configuration
Optimized for minimal input latency
"""

import logging
from typing import Optional, List

logger = logging.getLogger(__name__)


class PollRateController:
    """
    Manages mouse polling rate settings
    Higher polling rates reduce input lag but increase CPU usage
    """
    
    # Standard polling rates (Hz)
    POLL_RATES = [125, 250, 500, 1000, 2000, 4000, 8000]
    
    # Default polling rate
    DEFAULT_RATE = 1000
    
    def __init__(self, device_manager):
        self._device_manager = device_manager
        self._current_rate: int = self.DEFAULT_RATE
        self._initialized = False
        
    def initialize(self) -> bool:
        """Initialize poll rate controller"""
        self._current_rate = self.DEFAULT_RATE
        self._initialized = True
        logger.info(f"Poll rate controller initialized at {self._current_rate}Hz")
        return True
    
    def get_current_rate(self) -> int:
        """Get current polling rate in Hz"""
        return self._current_rate
    
    def set_poll_rate(self, rate: int) -> bool:
        """
        Set polling rate
        Returns True if successful
        """
        if rate not in self.POLL_RATES:
            # Find closest valid rate
            rate = min(self.POLL_RATES, key=lambda x: abs(x - rate))
            logger.warning(f"Poll rate {rate} not standard, using closest: {rate}")
        
        self._current_rate = rate
        
        # Send command to device
        return self._send_rate_command(rate)
    
    def next_rate(self) -> bool:
        """Switch to next higher polling rate"""
        try:
            current_idx = self.POLL_RATES.index(self._current_rate)
            next_idx = min(current_idx + 1, len(self.POLL_RATES) - 1)
            return self.set_poll_rate(self.POLL_RATES[next_idx])
        except ValueError:
            return self.set_poll_rate(self.DEFAULT_RATE)
    
    def previous_rate(self) -> bool:
        """Switch to next lower polling rate"""
        try:
            current_idx = self.POLL_RATES.index(self._current_rate)
            prev_idx = max(current_idx - 1, 0)
            return self.set_poll_rate(self.POLL_RATES[prev_idx])
        except ValueError:
            return self.set_poll_rate(self.DEFAULT_RATE)
    
    def get_available_rates(self) -> List[int]:
        """Get list of available polling rates"""
        return self.POLL_RATES.copy()
    
    def _send_rate_command(self, rate: int) -> bool:
        """Send polling rate configuration command to device"""
        if not self._device_manager.is_connected():
            logger.debug("Device not connected, simulating poll rate change")
            return True
        
        # Map rate to command value
        rate_map = {
            125: 0x01,
            250: 0x02,
            500: 0x03,
            1000: 0x04,
            2000: 0x05,
            4000: 0x06,
            8000: 0x07
        }
        
        cmd_value = rate_map.get(rate, 0x04)
        command = bytes([0x05, 0x03, cmd_value])
        
        success = self._device_manager.send_command(command)
        if success:
            logger.info(f"Polling rate set to {rate}Hz")
        return success
    
    def get_status(self) -> dict:
        """Get current poll rate status"""
        return {
            'current_rate': self._current_rate,
            'available_rates': self.POLL_RATES,
            'interval_ms': 1000 / self._current_rate
        }
