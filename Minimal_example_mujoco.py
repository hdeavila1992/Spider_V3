import mujoco
import mujoco.viewer
import numpy as np
import os
from math import sin


# Create XML file path
xml_path = './scene.xml'
# Load the model from the XML file
model = mujoco.MjModel.from_xml_path(xml_path)
data = mujoco.MjData(model)

# Time variables for movement
t = 0
dt = model.opt.timestep

# Initialize the viewer
with mujoco.viewer.launch_passive(model, data) as viewer:
    # Simulation loop
    while viewer.is_running():
        # Update time
        t += dt
        
        # Generate sinusoidal movement for joints
        joint1_target = 0.7 * sin(9*t)  # ±0.5 radians movement
        joint2_target = 0.3 * sin(2*t)  # ±0.3 radians movement
        
        # Set actuator controls
        data.ctrl[model.actuator('leg1_a_motor').id] = joint1_target
        data.ctrl[model.actuator('leg2_a_motor').id] = -1.21
        data.ctrl[model.actuator('leg3_a_motor').id] = 1.4
        data.ctrl[model.actuator('leg1_b_motor').id] = 0.44
        #data.ctrl[model.actuator('joint2_pos').id] = joint2_target
        
        # Step the simulation
        mujoco.mj_step(model, data)
        
        # Get sensor readings
        sensor_acc=model.sensor("acc_sensor")
        start_idx = int(sensor_acc.adr)
        end_idx = int(start_idx + sensor_acc.dim)
    # Extract the sensor data
        acc_sensor=data.sensordata[start_idx:end_idx]
        #acc_sensor=data.sensordata[model.sensor("acc_sensor").adr:model.sensor("acc_sensor").adr+3]
        #touch_sensor = data.sensordata[model.sensor('touch_sensor').adr]
        #fingertip_pos = data.sensordata[model.sensor('fingertip_pos').adr:model.sensor('fingertip_pos').adr+3]
        #joint1_pos = data.sensordata[model.sensor('joint1_sensor').adr]
        #joint2_pos = data.sensordata[model.sensor('joint2_sensor').adr]
        
        # Print sensor data if there's contact
        print(acc_sensor)
        #mujoco.mj_resetData(model, data)
        # Update the viewer
        viewer.sync()

# Clean up
#os.remove(xml_path)

