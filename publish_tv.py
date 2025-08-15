from mqtt_homeassistant_utils import HASensor, HADeviceClassSensor
import paho.mqtt.client as mqtt

sensor = HASensor(
    #component="sensor",
    node_id="tb10053",
    unique_id="temperature_sensor",
    name="Temperature Sensor",
    state_topic="sensor/temperature",
    device_class=HADeviceClassSensor.TEMPERATURE,
    value_template='{{ value_json.temperature }}',
    unit_of_measurement="°C"
)

mqtt_client = mqtt.Client()
mqtt_client.connect("docker1.infra.pawprint.space", 1883)
sensor.publish(mqtt_client)

sensor = HASensor(
    #component="sensor",
    node_id="tb10053",
    unique_id="ambient_light_sensor",
    name="Ambient Light Sensor",
    state_topic="sensor/ambient_light",
    device_class=HADeviceClassSensor.ILLUMINANCE,
    value_template='{{ value_json.illuminance }}',
    unit_of_measurement="lx"
)

sensor.publish(mqtt_client)
