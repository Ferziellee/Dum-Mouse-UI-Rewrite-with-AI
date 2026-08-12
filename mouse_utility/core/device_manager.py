"""
Device Manager - High-performance USB HID device detection and communication
Optimized for minimal latency and efficient device polling
"""

import logging
from typing import Optional, List, Dict, Any
from dataclasses import dataclass

try:
    import pywinusb.hid as hid
    WINUSB_AVAILABLE = True
except ImportError:
    WINUSB_AVAILABLE = False
    logging.warning("pywinusb not available, running in simulation mode")

logger = logging.getLogger(__name__)


@dataclass
class MouseDevice:
    """Represents a detected mouse device"""
    vendor_id: int
    product_id: int
    device_name: str
    device_path: str
    supports_dpi: bool = True
    supports_polling: bool = True
    supports_rgb: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'vendor_id': self.vendor_id,
            'product_id': self.product_id,
            'device_name': self.device_name,
            'device_path': self.device_path,
            'supports_dpi': self.supports_dpi,
            'supports_polling': self.supports_polling,
            'supports_rgb': self.supports_rgb
        }


class DeviceManager:
    """
    Manages USB HID device detection and communication
    Optimized for high-frequency operations with minimal overhead
    """
    
    # Common gaming mouse vendors
    GAMING_VENDORS = {
        0x18D1: "Arcade",
        0x046D: "Logitech",
        0x045E: "Microsoft",
        0x0471: "Philips",
        0x25A7: "2.4G Mouse",
        0x2758: "Gaming Mouse"
    }
    
    def __init__(self):
        self._devices: List[MouseDevice] = []
        self._active_device: Optional[MouseDevice] = None
        self._hid_device = None
        self._initialized = False
        
    def initialize(self) -> bool:
        """Initialize the device manager"""
        if not WINUSB_AVAILABLE:
            logger.warning("Running in simulation mode - no hardware access")
            self._initialized = True
            return True
            
        try:
            self._initialized = True
            logger.info("Device manager initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize device manager: {e}")
            return False
    
    def scan_devices(self) -> List[MouseDevice]:
        """
        Scan for connected HID devices
        Returns list of detected mouse devices
        """
        self._devices.clear()
        
        if not WINUSB_AVAILABLE:
            # Simulation mode - return mock device
            mock_device = MouseDevice(
                vendor_id=0x18D1,
                product_id=0x381,
                device_name="Arcade PRO GM-381 (Simulated)",
                device_path="\\\\?\\HID#VID_18D1&PID_0381#SIMULATED",
                supports_dpi=True,
                supports_polling=True,
                supports_rgb=True
            )
            self._devices.append(mock_device)
            logger.info("Found simulated device")
            return self._devices
        
        try:
            all_devices = hid.find_all_hid_devices()
            
            for device in all_devices:
                if device.vendor_id in self.GAMING_VENDORS or device.product_id == 0x0381:
                    mouse_device = MouseDevice(
                        vendor_id=device.vendor_id,
                        product_id=device.product_id,
                        device_name=device.product_name,
                        device_path=device.device_path,
                        supports_dpi=True,
                        supports_polling=True,
                        supports_rgb=self._detect_rgb_support(device)
                    )
                    self._devices.append(mouse_device)
                    logger.info(f"Found device: {mouse_device.device_name}")
                    
        except Exception as e:
            logger.error(f"Error scanning devices: {e}")
            
        return self._devices
    
    def _detect_rgb_support(self, device) -> bool:
        """Detect if device supports RGB lighting"""
        # Heuristic: gaming mice with specific product IDs usually support RGB
        rgb_product_ids = [0x0381, 0x0382, 0x0383]
        return device.product_id in rgb_product_ids
    
    def connect(self, device: MouseDevice) -> bool:
        """
        Connect to a specific device
        Returns True if connection successful
        """
        if not WINUSB_AVAILABLE:
            self._active_device = device
            self._hid_device = None
            logger.info(f"Connected to {device.device_name} (simulated)")
            return True
            
        try:
            devices = hid.find_all_hid_devices(
                vendor_id=device.vendor_id,
                product_id=device.product_id
            )
            
            if devices:
                self._hid_device = devices[0]
                self._hid_device.open()
                self._active_device = device
                logger.info(f"Connected to {device.device_name}")
                return True
            else:
                logger.warning(f"Device not found: {device.device_name}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to connect to device: {e}")
            return False
    
    def disconnect(self) -> None:
        """Disconnect from current device"""
        if self._hid_device:
            try:
                self._hid_device.close()
            except:
                pass
            self._hid_device = None
        
        self._active_device = None
        logger.info("Disconnected from device")
    
    def send_command(self, command: bytes) -> bool:
        """
        Send a command to the device
        Optimized for low-latency communication
        """
        if not self._active_device:
            logger.error("No active device")
            return False
            
        if not self._hid_device:
            # Simulation mode
            logger.debug(f"Command sent (simulated): {command.hex()}")
            return True
            
        try:
            # Use output report for sending commands
            output_reports = self._hid_device.find_output_reports()
            if output_reports:
                report = output_reports[0]
                report.send(command)
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to send command: {e}")
            return False
    
    def get_active_device(self) -> Optional[MouseDevice]:
        """Get currently connected device"""
        return self._active_device
    
    def get_devices(self) -> List[MouseDevice]:
        """Get all detected devices"""
        return self._devices
    
    def is_connected(self) -> bool:
        """Check if connected to a device"""
        return self._active_device is not None
    
    def cleanup(self) -> None:
        """Cleanup resources"""
        self.disconnect()
        self._initialized = False
