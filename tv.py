import serial
import time

# The overall framing format is:
#
#  +--------+--------+--------+--------+--------+--------+--------+-----+
#  | Length |  TV ID |  TV ID |  Type  | Command| Params |  ...   | EOF |
#  +--------+--------+--------+--------+--------+--------+--------+-----+
#  |  0     |   1    |   2    |   3    |   4    |   5    |  ...   |  n  |
#  +--------+--------+--------+--------+--------+--------+--------+-----+
#
# Byte 0: Packet length
#     0x30 + packet length
#     Packet length: length of entire transmission in bytes, minus one
# Bytes 1-2: TV ID
#     The TV ID as two ASCII digits (0x30 0x37 = "07" = TV ID #7)
#     TV ID: starts from one, so TV ID #1 would give 0x30 0x31
#     All TVs (broadcast ID) are 0x39 0x39 "99"
# Byte 3: Command type
#     0x73 "s": Set Command
#     0x67 "g": Get Command
#     0x72 "r": Reply Command
#     0x70 "p": RCU Pass-through
#     0x2b "+": Valid command reply
#     0x2d "-": Invalid command reply
# Byte 4: Command
#     See spec
# Byte 5-n: Command parameters
# Byte n: Packet terminator
#     Always 0x0d "\r" carriage return
#     
from enum import IntEnum

import paho.mqtt.client as mqtt

class CommandCode(IntEnum):
    # SET commands
    SET_PICTURE_MODE = 0x81
    SET_CONTRAST = 0x23
    SET_BRIGHTNESS = 0x24
    SET_COLOR = 0x82
    SET_TINT = 0x83
    SET_SHARPNESS = 0x25
    SET_BACKLIGHT = 0x84
    SET_DCR = 0x85
    SET_COLOR_TEMP = 0x86
    SET_INPUT_RESOLUTION = 0x87
    SET_VOLUME = 0x35
    SET_MUTE = 0x36
    SET_AUDIO_SOURCE = 0x88
    SET_SPEAKER = 0x89
    SET_ASPECT_RATIO = 0x31
    SET_PIP_ENABLE = 0x8A
    SET_PIP_MAIN_INPUT = 0x8B
    SET_PIP_SUB_INPUT = 0x8C
    SET_PIP_SIZE = 0x8D
    SET_PIP_POSITION = 0x8E
    SET_VIDEO_SOURCE = 0x22
    SET_AUTO_ADJUSTMENT = 0x8F
    SET_CLOCK_FREQUENCY = 0x90
    SET_PHASE = 0x91
    SET_H_POSITION = 0x92
    SET_V_POSITION = 0x93
    SET_AMBIENT_LIGHT_SENSOR = 0x94
    SET_BLUE_SCREEN = 0x95
    SET_AUTO_DETECT = 0x96
    SET_TOUCH_FEATURE = 0x9E
    SET_LANGUAGE = 0x32
    SET_OVER_SCAN = 0x97
    SET_RTC_YEAR = 0x98
    SET_RTC_MONTH = 0x99
    SET_RTC_DAY = 0x9A
    SET_RTC_HOUR = 0x9B
    SET_RTC_MINUTE = 0x9C
    SET_DAYLIGHT_SAVING_TIME = 0x9D
    SET_H_MONITOR = 0xA4
    SET_V_MONITOR = 0xA5
    SET_H_POSITION_MONITOR = 0xA6
    SET_V_POSITION_MONITOR = 0xA7
    SET_FRAME_COMPENSATION = 0xA8
    SET_POWER_SAVE = 0xA9
    SET_MONITOR_ID = 0x3D
    SET_IMAGE_RETENTION = 0x47
    SET_AUTO_ADJUSTMENT_2 = 0xAA
    SET_DDC_CI = 0xAB
    SET_RESET_USER_DEFAULT = 0xAC
    SET_OSD_INFO_BOX = 0x5B
    SET_STORE_USER_DEFAULT = 0xAD
    SET_FACTORY_RESET = 0x7E
    SET_POWER = 0x21
    SET_KEY_PAD = 0x41
    SET_REMOTE_CONTROL = 0x42
    SET_KEY_PAD_FUNCTION = 0x43
    SET_MENU_KEY_FUNCTION = 0x45
    SET_POWER_KEY_FUNCTION = 0x46

    # GET commands
    GET_PICTURE_MODE = 0xB1
    GET_CONTRAST = 0x61
    GET_BRIGHTNESS = 0x62
    GET_COLOR = 0xB2
    GET_TINT = 0xB3
    GET_SHARPNESS = 0x63
    GET_BACKLIGHT = 0xB4
    GET_DCR = 0xB5
    GET_COLOR_TEMP = 0xB6
    GET_INPUT_RESOLUTION = 0xB7
    GET_VOLUME = 0x66
    GET_MUTE = 0x67
    GET_AUDIO_SOURCE = 0xB8
    GET_SPEAKER = 0xB9
    GET_ASPECT_RATIO = 0x77
    GET_PIP_ENABLE = 0xBA
    GET_PIP_MAIN_INPUT = 0xBB
    GET_PIP_SUB_INPUT = 0xBC
    GET_PIP_SIZE = 0xBD
    GET_VIDEO_SOURCE = 0x6A
    GET_CLOCK_FREQUENCY = 0xC0
    GET_PHASE = 0xC1
    GET_H_POSITION = 0xC2
    GET_V_POSITION = 0xC3
    GET_AMBIENT_LIGHT_SENSOR = 0xC4
    GET_BLUE_SCREEN = 0xC5
    GET_AUTO_DETECT = 0xC6
    GET_TOUCH_FEATURE = 0xCE
    GET_LANGUAGE = 0x78
    GET_OVER_SCAN = 0xC7
    GET_RTC_YEAR = 0xC8
    GET_RTC_MONTH = 0xC9
    GET_RTC_DAY = 0xCA
    GET_RTC_HOUR = 0xCB
    GET_RTC_MINUTE = 0xCC
    GET_DAYLIGHT_SAVING_TIME = 0xCD
    GET_H_MONITOR = 0xD4
    GET_V_MONITOR = 0xD5
    GET_H_POSITION_MONITOR = 0xD6
    GET_V_POSITION_MONITOR = 0xD7
    GET_FRAME_COMPENSATION = 0xD8
    GET_POWER_SAVE = 0xD9
    GET_MONITOR_ID = 0x75
    GET_IMAGE_RETENTION = 0x72
    GET_AUTO_ADJUSTMENT = 0xDA
    GET_DDC_CI = 0xDB
    GET_FW_VERSION = 0xDC
    GET_OSD_INFO_BOX = 0x5D
    GET_POWER = 0x6C
    GET_REMOTE_CONTROL = 0x68
    GET_KEY_PAD_FUNCTION = 0x69
    GET_MENU_KEY_FUNCTION = 0x73
    GET_POWER_KEY_FUNCTION = 0x74
    GET_FIVE_VOLT = 0x6D
    GET_TWELVE_VOLT = 0x6E
    GET_AMBIENT_SENSOR = 0x70
    GET_THERMAL_SENSOR = 0x71
    GET_OPERATING_TIME = 0x76

class CommandType(IntEnum):
    SET = 0x73            # 's'
    GET = 0x67            # 'g'
    REPLY = 0x72          # 'r'
    SET_NO_ID = 0x6E      # 'n' -- this is only used internally because the no ID commands have no command type.
    PASS_THROUGH = 0x70   # 'p'
    VALID_REPLY = 0x2b    # '+'
    INVALID_REPLY = 0x2d  # '-'

class Frame():
    EOF = 0x0d  # Carriage return

    def build_frame(self, type, command, values, tv = 1):
        if type is CommandType.SET_NO_ID:
            frame = bytes([0x35, command] + values + [Frame.EOF])
        else:
            # Length = 1 (length byte) + 2 (TV ID) + 1 (command type) + 1 (command code) + len(values)
            frame_length = 1 + 2 + 1 + 1 + len(values)
            frame = bytes([0x30 + frame_length, 0x30, 0x30 + tv, type, command] + values + [Frame.EOF])
        return frame

class PlanarTV():
    def __init__(self, port, tv_id=1):
        self.port = serial.Serial(timeout=0.3, baudrate=9600, bytesize=serial.EIGHTBITS, parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_ONE, xonxoff=False, rtscts=False)
        self.port.port = port
        self.port.open()
        self.tv_id = tv_id

    def send_command(self, command_type, command_code, value = None):
        frame = Frame()
        if command_type is CommandType.GET:
            if command_code in (CommandCode.GET_AMBIENT_SENSOR, CommandCode.GET_THERMAL_SENSOR, CommandCode.GET_BACKLIGHT):
                 value = [0x00, 0x00, 0x00, 0x00]
            elif command_code is CommandCode.GET_FW_VERSION:
                 value = [0x00] * 11
            else:
                 value = [0x00, 0x00, 0x00]
        elif command_type is CommandType.SET:
            if value is None:
                value = [0x00, 0x00, 0x00]
            
        output = frame.build_frame(command_type, command_code, value, self.tv_id)

        
        self.port.write(output)
        print(f"Sent: {bytes.hex(output)} {str(output)}")
        response = b""
        # FIXME This doesn't work for the SET_NO_ID case, but is needed to retry for the other commands if they're slow.
        while len(response) <= 2:
            response = self.port.read(1800)

        print(f"Received: {bytes.hex(response)} {str(response)}")
        return response[5:-1]  # Skip the first 5 bytes and the last byte (EOF)

if __name__ == "__main__":

    # Every 60 seconds, read the temperature and ambient light sensor values and publish them to MQTT
    while True:
        tv = PlanarTV('/dev/ttyUSB0', 1)
        
        #power_status = tv.send_command(CommandType.GET, CommandCode.GET_POWER)
        #print(power_status)
        #if power_status == b'001':
        #if bytes(power_status, encoding=int) == bytes(0x30, 0x30, 0x31):

            # tv.send_command(CommandType.SET, CommandCode.SET_POWER, [0x30, 0x30, 0x30])
            # tv.send_command(CommandType.SET, CommandCode.SET_VIDEO_SOURCE, [0x30, 0x30, 0x31])  # Set to HDMI
            # time.sleep(10)
            # tv.send_command(CommandType.SET, CommandCode.SET_POWER, [0x30, 0x30, 0x30])

        # tv.send_command(CommandType.GET, CommandCode.GET_POWER)
        
        mqtt_client = mqtt.Client()
        mqtt_client.connect("docker1.infra.pawprint.space", 1883)
        mqtt_client.loop_start()

        temperature = tv.send_command(CommandType.GET, CommandCode.GET_THERMAL_SENSOR)
        print(f"Temperature: {int(temperature)} °C")
        mqtt_client.publish("sensor/temperature", f'{{"temperature": {int(temperature)}}}', qos=1)

        ambient_light = tv.send_command(CommandType.GET, CommandCode.GET_AMBIENT_SENSOR)
        print(f"Ambient Light: {int(ambient_light)} lx")
        mqtt_client.publish("sensor/ambient_light", f'{{"illuminance": {int(ambient_light)}}}', qos=1)
        time.sleep(60)  # Wait for 60 seconds before the next reading
