import gymnasium as gym
import numpy as np
from gymnasium import spaces
import mujoco
from mujoco import viewer
import os

xml_path="./scene.xml"
ANGULAR_FACTOR=0.4
turtle_effect_counter=[0,0]

class MuJoCoRecorder:
    """
    This class allow me to initialize the Mujoco enviroment
        It contains:
        self.model: Model Of MUJOCO saved as .xml file;
        self.data: contains extra data about the environment;
        self.states=[] Empty list of states
    """
    def __init__(self, model, data):
            self.model = model
            self.data = data
            self.states = []

    def record_state(self):
        """
        Record current state of the simulation
        state={}: Is a dict and contains the data to ve extracte from the mujoco model. this data is the center of mass poss, center of mass velocity and time evolution of the simulation
        """
        state = {'qpos': self.data.qpos.copy(),
            'qvel': self.data.qvel.copy(),
            'time': self.data.time}
        self.states.append(state)

    def replay_episode(self):
        """
        Replay recorded states
                This functio will be use for render() method in gymnasium environment.
            """
        if not self.states:
            print("No states recorded!")
            return
    
        with mujoco.viewer.launch_passive(self.model, self.data) as viewer:
        # Simulation loop
            while viewer.is_running():
                for state in self.states:
                    # Reset to saved state
                    self.data.qpos[:] = state['qpos']
                    self.data.qvel[:] = state['qvel']
                    self.data.time = state['time']
                    # Forward kinematics to update rendering state
                    mujoco.mj_forward(self.model, self.data)
                    viewer.sync()
        # Here you can add your rendering code
                # For example, if using mujoco's built-in viewer:
                # viewer.render()



class Spider(gym.Env):
    """
    A Mujoco-based spider robot environment with 18 actuators controlling six legs, each with three joints.
    The agent's goal is to navigate the spider robot towards a target position using continuous joint control.
    Observations include joint angles, agent position, accelerometer and gyroscope sensor data, and target position.
    """

    def __init__(self,render_mode="human",gym_wrap="False"):
        super(Spider, self).__init__()
        #Mujoco enviroment
        # Create XML file path
        #self.correct=correct
        self.xml_path = './scene.xml'
        self.render_mode=render_mode
        self.wrapper_inside_gym=gym_wrap
        # actuator_names defines the mapping between each actuator and its corresponding leg and joint in the physical spider model.
        # The ordering is: [leg1_a, leg2_a, leg3_a, leg1_b, leg2_b, leg3_b, ..., leg1_f, leg2_f, leg3_f],
        # where each group of three actuators corresponds to a leg (a-f) and its three joints (1-3).
        self.actuator_names = [
            'leg1_a_motor', 'leg2_a_motor', 'leg3_a_motor',
            'leg1_b_motor', 'leg2_b_motor', 'leg3_b_motor',
            'leg1_c_motor', 'leg2_c_motor', 'leg3_c_motor',
            'leg1_d_motor', 'leg2_d_motor', 'leg3_d_motor',
            'leg1_e_motor', 'leg2_e_motor', 'leg3_e_motor',
            'leg1_f_motor', 'leg2_f_motor', 'leg3_f_motor'
        ]
        # Load the model from the XML file
        self.model = mujoco.MjModel.from_xml_path(self.xml_path)
        self.data = mujoco.MjData(self.model)
        self.recorder =MuJoCoRecorder(self.model, self.data)
        #Mujoco time step
        self.Mujoco_simulation_timestep = self.model.opt.timestep
        # Environment parameters
        self.max_steps = 40000000
        # Forward factor
        self.forward_factor = 5.0
        # This is Pain and will be used when exceed angular limits
        self.pain = 0.0
        #initial pos:
        self.initial_agent_pos = [0.0, 0.0, 0.0]
        # Action space: 0=Reduce angle, 1=Do nothing, 2=Increase angles,
        self.action_space = spaces.MultiDiscrete([3] * 18)

        # Observation space: agent position (x,y) and target position (x,y)
        self.observation_space = spaces.Box(low=-np.inf, high=np.inf, shape=(12+18,), dtype=np.float64)
        #In version 2, each of the angles is added as a state. With this, it is expected that the PPO model will create a correlation between
        #extreme leg angles and negative rewards caused by pain “self.pain.”
        #Here we initialize angles as and empty list
        self.mujoco_angles=[]
        # Initialize state variables
        #self.agent_pos = np.array([0.0 0.0 0.0])
        self.target_pos = np.array([5.0, 0.0, 0.0])
        self.current_step = 0
        #self.viewer=mujoco.viewer.launch_passive(self.model, self.data)
        #self.viewer.is_running()

    def reset(self, seed=None, options=None):
        """Reset the environment to initial state."""
        super().reset(seed=seed)

        mujoco.mj_resetData(self.model, self.data)

        # Randomly initialize agent and target positions
        #self.target_pos = self.np_random.integers(0, self.grid_size, size=2)

        self.current_step = 0

        # Return observation and info
        # Step the simulation
        mujoco.mj_step1(self.model, self.data)

        # Get sensor readings
        acc_sensor,gyr_sensor=self.get_sensor_data()
        self.prev_acc_sensor=acc_sensor
        self.prev_gyr_sensor=gyr_sensor
        # Get body ID by name
        body_id = self.model.body('body_spider').id
        self.agent_pos =np.array(self.data.xpos[body_id])
        #Reset initial agent pos.
        self.initial_agent_pos=self.agent_pos.copy()*1.0
        #Reset initial angles
        self.mujoco_angles=self.model_actuator_angles() 
        #Reset initial agent to target distance
        self.distance_initial_to_target=np.linalg.norm(self.initial_agent_pos-self.target_pos)

        observation =np.concatenate([self.mujoco_angles,self.agent_pos,acc_sensor,gyr_sensor,self.target_pos])
        info = {}
        self.recorder.record_state()

        #self.viewer.sync()
        return observation, info

    def model_actuator_angles(self):
        """
        Returns a list of current actuator angles for all spider legs.

        Returns:
            list: A Python list of 18 actuator angles (float), in the order defined by self.actuator_names.
            Shape: (18,)
        """
        return [self.data.ctrl[self.model.actuator(name).id] for name in self.actuator_names]

    def normalize_action_for_virtual_enviroment(self,action,increased_factor=np.pi/360 ):
        action=(np.array(action)-1)*increased_factor
        #action=action-np.pi/2
        return action

    def reorder_action_vector_for_virtual_environment(self, action):
        original_action = action.copy()
        # The following mapping reorders the action vector so that each group of three actions corresponds to the physical order of the spider's legs and joints as expected by the MuJoCo model.
        # This is necessary because the environment expects actions in the order: [leg1_a, leg2_a, leg3_a, leg1_b, leg2_b, leg3_b, ..., leg1_f, leg2_f, leg3_f],
        # but the agent or external code may provide actions in a different order. This mapping ensures correct correspondence between action indices and actuators.
        return [original_action[0], original_action[1], original_action[2],
                original_action[6], original_action[7], original_action[8],
                original_action[12], original_action[13], original_action[14],
                original_action[3], original_action[4], original_action[5],
                original_action[9], original_action[10], original_action[11],
                original_action[15], original_action[16], original_action[17]]

    def get_sensor_data(self):
        # Get sensor readings
        sensor_acc=self.model.sensor("acc_sensor")
        sensor_gyr=self.model.sensor("gyro_sensor")
        #Acelerometer index
        start_idx = int(sensor_acc.adr[0])
        end_idx = int(start_idx + sensor_acc.dim[0])
        #Gyro index
        start_gyr_idx = int(sensor_gyr.adr[0])
        end_gyr_idx = int(start_gyr_idx + sensor_gyr.dim[0])
        # Extract the sensor data
        acc_sensor=np.array(self.data.sensordata[start_idx:end_idx])
        gyr_sensor=np.array(self.data.sensordata[start_gyr_idx:end_gyr_idx])
        return acc_sensor, gyr_sensor

    def step(self, action, correct=False, increased_factor=np.pi/180):
        """Execute one step in the environment."""
        self.current_step += 1
        self.pain = 0  # <----This is Pain factor
        action = self.reorder_action_vector_for_virtual_environment(action)
        if correct == True:
            print("---------------Normalize action----------------")
            print(action)
            action = self.change_order_vector_for_virtual_environment(action)

        def limiting_action_space(value: float, limit_inferior=(-60.0 / 180) * np.pi, limit_superior=(60.0 / 180) * np.pi):
            if value <= limit_inferior:
                value = limit_inferior
                self.pain += 1
            elif value >= limit_superior:
                value = limit_superior
                self.pain += 1
            return value

        # Move agent based on action
        # first leg
        self.data.ctrl[self.model.actuator('leg1_a_motor').id] =limiting_action_space( self.data.ctrl[self.model.actuator('leg1_a_motor').id]+ action[0])
        self.data.ctrl[self.model.actuator('leg2_a_motor').id] =limiting_action_space( self.data.ctrl[self.model.actuator('leg2_a_motor').id]+ action[1])
        self.data.ctrl[self.model.actuator('leg3_a_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg3_a_motor').id] +action[2])
        #Second leg
        self.data.ctrl[self.model.actuator('leg1_b_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg1_b_motor').id]+ action[3])
        self.data.ctrl[self.model.actuator('leg2_b_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg2_b_motor').id]+ action[4])
        self.data.ctrl[self.model.actuator('leg3_b_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg3_b_motor').id]+ action[5])
        #third leg
        self.data.ctrl[self.model.actuator('leg1_c_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg1_c_motor').id]+action[6])
        self.data.ctrl[self.model.actuator('leg2_c_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg2_c_motor').id]+action[7])
        self.data.ctrl[self.model.actuator('leg3_c_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg3_c_motor').id]+ action[8])
        #fourth leg
        self.data.ctrl[self.model.actuator('leg1_d_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg1_d_motor').id]+action[9])
        self.data.ctrl[self.model.actuator('leg2_d_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg2_d_motor').id]+action[10])
        self.data.ctrl[self.model.actuator('leg3_d_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg3_d_motor').id]+action[11])
        #fifth leg
        self.data.ctrl[self.model.actuator('leg1_e_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg1_e_motor').id]+action[12])
        self.data.ctrl[self.model.actuator('leg2_e_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg2_e_motor').id]+action[13])
        self.data.ctrl[self.model.actuator('leg3_e_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg3_e_motor').id]+action[14])
        #sixth leg
        self.data.ctrl[self.model.actuator('leg1_f_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg1_f_motor').id]+action[15])
        self.data.ctrl[self.model.actuator('leg2_f_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg2_f_motor').id]+action[16])
        self.data.ctrl[self.model.actuator('leg3_f_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg3_f_motor').id]+action[17])
        #Mujoco_step
        mujoco.mj_step(self.model, self.data)
        #mujoco list
        self.mujoco_angles=[self.data.ctrl[self.model.actuator('leg1_a_motor').id],
                self.data.ctrl[self.model.actuator('leg2_a_motor').id],
                self.data.ctrl[self.model.actuator('leg3_a_motor').id],
                self.data.ctrl[self.model.actuator('leg1_b_motor').id],
                self.data.ctrl[self.model.actuator('leg2_b_motor').id],
                self.data.ctrl[self.model.actuator('leg3_b_motor').id],
                self.data.ctrl[self.model.actuator('leg1_c_motor').id],
                self.data.ctrl[self.model.actuator('leg2_c_motor').id],
                self.data.ctrl[self.model.actuator('leg3_c_motor').id],
                self.data.ctrl[self.model.actuator('leg1_d_motor').id],
                self.data.ctrl[self.model.actuator('leg2_d_motor').id],
                self.data.ctrl[self.model.actuator('leg3_d_motor').id],
                self.data.ctrl[self.model.actuator('leg1_e_motor').id],
                self.data.ctrl[self.model.actuator('leg2_e_motor').id],
                self.data.ctrl[self.model.actuator('leg3_e_motor').id],
                self.data.ctrl[self.model.actuator('leg1_f_motor').id],
                self.data.ctrl[self.model.actuator('leg2_f_motor').id],
                self.data.ctrl[self.model.actuator('leg3_f_motor').id] ]
        # Get sensor readings
        acc_sensor,gyr_sensor=self.get_sensor_data()
        # Smooth sensor readings to reduce noise; the smoothing factor (0.7) was empirically chosen for stable sensor updates.
        if not hasattr(self, 'prev_acc_sensor') or self.prev_acc_sensor is None or self.prev_acc_sensor.shape != acc_sensor.shape:
            self.prev_acc_sensor = acc_sensor.copy()
        if not hasattr(self, 'prev_gyr_sensor') or self.prev_gyr_sensor is None or self.prev_gyr_sensor.shape != gyr_sensor.shape:
            self.prev_gyr_sensor = gyr_sensor.copy()
        #---------------------------------------------------
        acc_sensor = self.prev_acc_sensor + 0.7 * (acc_sensor - self.prev_acc_sensor)
        gyr_sensor = self.prev_gyr_sensor + 0.7 * (gyr_sensor - self.prev_gyr_sensor)
        #--------------------------------------------------
        self.prev_acc_sensor = acc_sensor
        self.prev_gyr_sensor = gyr_sensor

        # Get body ID by name
        body_id = self.model.body('body_spider').id
        self.agent_pos =np.array(self.data.xpos[body_id])
        # Calculate distance to target
        current_distance = np.linalg.norm(self.agent_pos - self.target_pos)
        #self.target_pos+=-0.004

        # Define reward
        #reward = -0.1  # Small negative reward for each step
        terminated = False
        truncated = False

        # Check if agent reached target
        if current_distance < 0.1:
            reward = 1000.0  # Positive reward for reaching target
            info = "Target reached!!"
            terminated = True
        forward_reward = 0.0
        if current_distance < self.distance_initial_to_target:
            forward_reward = (self.forward_factor / current_distance)
            self.initial_agent_pos = self.agent_pos.copy()
            self.distance_initial_to_target = np.linalg.norm(self.initial_agent_pos-self.target_pos)
        else:
            forward_reward = -1.0 # Small penalty for doing nothing.
        reward = forward_reward + self.pain # -ANGULAR_FACTOR*np.linalg.norm(np.array(gyr_sensor))
        # Check if max steps reached
        if self.current_step >= self.max_steps:
            truncated = True
            terminated=True
        if (gyr_sensor[0]>=np.pi/2 or gyr_sensor[0]<=-np.pi/2):
            turtle_effect_counter[0]+=1
            if turtle_effect_counter[0]>2500:
                reward=-10
                truncated= True
                terminated=True
        if (gyr_sensor[1]>=np.pi/2 or gyr_sensor[1]<=-np.pi/2):
            turtle_effect_counter[1]+=1
            if turtle_effect_counter[0]>2500:
                reward=-10
                truncated= True
                terminated=True

        observation =np.concatenate([self.mujoco_angles,self.agent_pos,acc_sensor,gyr_sensor,self.target_pos])
        info = {
            'distance': current_distance,
            'steps': self.current_step
        }

        #self.viewer.sync()
        self.recorder.record_state()

        return observation, reward, terminated, truncated, info

    def render(self):
        """Render the environment.
        """
        self.recorder.replay_episode() # Replay recorded episode
        #if self.render_mode == "human" and self.wrapper_inside_gym=="False":
        #    if not hasattr(self, 'viewer') or self.viewer is None:
        #        self.viewer = mujoco.viewer.launch_passive(self.model, self.data) # Initialize viewer
        #    if self.viewer.is_running():
         #       self.viewer.sync() # Sync viewer with environment
         #   else:
         #       self.viewer = None # Viewer is not running

"""
# Example usage
if __name__ == "__main__":
    # Create environment
    env = SimpleNavigation2D(grid_size=5)

    # Run one episode
    obs, info = env.reset()
    for _ in range(10):
        # Take random action
        action = env.action_space.sample()

        # Execute step
        obs, reward, terminated, truncated, info = env.step(action)

        # Render environment
        env.render()

        print(f"Action: {action}")
        print(f"Reward: {reward}")
        print(f"Distance to target: {info['distance']:.2f}\n")

        if terminated or truncated:
            break
"""


    # Simulation loop

#env = Spider()
#observation, info = env.reset(seed=42)
#--agent_pos,acc_sensor,gyr_sensor,target_pos--- Order of data 3.. 3.. 3 ..
#print(observation)
#print("todo bien todo bien")
#for _ in range(1000000):
#    action =env.action_space.sample()
#    print(action)
#    observation, reward, terminated, truncated, info = env.step(action,increased_factor=np.pi/(2*180))
    #print(observation)
#    if terminated or truncated:
#        observation, info = env.reset()
#    observation, reward, terminated, truncated, info = env.step(action)

#env.render()
