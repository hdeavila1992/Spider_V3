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
    This calss allow me to initialize the Mujoco enviroment
        It contains:
        sefl.mode: Model Of MUJOCO save as .xml file;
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
    A simple 2D navigation environment where an agent needs to reach a target position.
    The agent can move in four directions: up, down, left, right.
    """

    def __init__(self,render_mode="human",gym_wrap="False"):
        super(Spider, self).__init__()
        #Mujoco enviroment
        # Create XML file path
        #self.correct=correct
        self.xml_path = './scene.xml'
        self.render_mode=render_mode
        self.wrapper_inside_gym=gym_wrap
        # Load the model from the XML file
        self.model = mujoco.MjModel.from_xml_path(self.xml_path)
        self.data = mujoco.MjData(self.model)
        self.recorder =MuJoCoRecorder(self.model, self.data)
        # Environment parameters
        self.max_steps = 400000000
        #his is Pain and will be used when exceed angular lími
        self.pain=0.0
        #initial pos:
        self.initial_agent_pos=[0.0,0.0,0.0]
        # Action space: 0=up, 1=right, 2=down, 3=left
        #self.action_space = spaces.Box(low=-np.pi/180,high=np.pi/180,shape=(18,),dtype=np.float32) #Potencial
        self.action_space=spaces.MultiDiscrete([3]*18)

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
        self.Initial_acc_sensor=acc_sensor
        self.Initial_gyr_sensor=gyr_sensor
        # Get body ID by name
        body_id = self.model.body('body_spider').id
        self.agent_pos =np.array(self.data.xpos[body_id])
        #Reset initial agent pos.
        self.initial_agent_pos=self.agent_pos.copy()*1.0
        #Reset initial angles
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

        observation =np.concatenate([self.mujoco_angles,self.agent_pos,acc_sensor,gyr_sensor,self.target_pos])
        info = {}
        self.recorder.record_state()

        #self.viewer.sync()
        return observation, info

    def normalize_action_for_virtual_enviroment(self,action,increased_factor=np.pi/360 ):
        action=(np.array(action)-1)*increased_factor
        #action=action-np.pi/2
        return action

    def change_order_vector_for_virtual_enviroment(self,action):
        original_action=action.copy()
        return [original_action[0],original_action[1],original_action[2],
                original_action[6],original_action[7],original_action[8],
                original_action[12],original_action[13],original_action[14],
                original_action[3],original_action[4],original_action[5],
                original_action[9],original_action[10],original_action[11],
                original_action[15],original_action[16],original_action[17]]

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

    def step(self, action,correct=False,increased_factor=np.pi/180 ):
        """Execute one step in the environment."""
        self.current_step += 1
        self.pain=0#<----This is Pain factor
        action=self.normalize_action_for_virtual_enviroment(action,increased_factor)
        if correct==True:
            print("---------------Normalize action----------------")
            print(action)
            action=self.change_order_vector_for_virtual_enviroment(action)
        def limiting_action_space(value: float,limit_inferior=(-60.0/180)*np.pi,limit_superior=(60.0/180)*np.pi):
            if value <= limit_inferior:
                value=limit_inferior
                self.pain+=1
            elif value >= limit_superior:
                value=limit_superior
                self.pain+=1
            return value

        # Move agent based on action
        self.data.ctrl[self.model.actuator('leg1_a_motor').id] =limiting_action_space( self.data.ctrl[self.model.actuator('leg1_a_motor').id]+ action[0])
        self.data.ctrl[self.model.actuator('leg2_a_motor').id] =limiting_action_space( self.data.ctrl[self.model.actuator('leg2_a_motor').id]+ action[1])
        self.data.ctrl[self.model.actuator('leg3_a_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg3_a_motor').id] +action[2])
        #Second leg
        self.data.ctrl[self.model.actuator('leg1_b_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg1_b_motor').id]+ action[3])
        self.data.ctrl[self.model.actuator('leg2_b_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg2_b_motor').id]+ action[4])
        self.data.ctrl[self.model.actuator('leg3_b_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg3_c_motor').id]+ action[5])
        #third leg
        self.data.ctrl[self.model.actuator('leg1_c_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg1_c_motor').id]+action[6])
        self.data.ctrl[self.model.actuator('leg2_c_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg2_c_motor').id]+action[7])
        self.data.ctrl[self.model.actuator('leg3_c_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg3_c_motor').id]+ action[8])
        #fourth leg
        self.data.ctrl[self.model.actuator('leg1_d_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg1_d_motor').id]+action[9])
        self.data.ctrl[self.model.actuator('leg2_d_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg2_d_motor').id]+action[10])
        self.data.ctrl[self.model.actuator('leg3_d_motor').id] =limiting_action_space(self.data.ctrl[self.model.actuator('leg3_d_motor').id]+action[11])
        #fith leg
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
        #We asumen Noisy DATA
        acc_sensor=self.Initial_acc_sensor+0.7*(acc_sensor-self.Initial_acc_sensor)
        gyr_sensor=self.Initial_gyr_sensor+0.7*(gyr_sensor-self.Initial_gyr_sensor)
        self.Initial_acc_sensor=acc_sensor
        self.Initial_gyr_sensor=gyr_sensor

        # Get body ID by name
        body_id = self.model.body('body_spider').id
        self.agent_pos =np.array(self.data.xpos[body_id])
        # Calculate distance to target
        distance = np.linalg.norm(self.agent_pos - self.target_pos)
        #self.target_pos+=-0.004

        # Define reward
        #reward = -0.1  # Small negative reward for each step
        terminated = False
        truncated = False

        # Check if agent reached target
        if distance < 0.1:
            reward = 1000.0  # Positive reward for reaching target
            inf="Alcanzo la Pelota!!"
            terminated = True
        distance_agent_to_target=np.linalg.norm(self.agent_pos-self.target_pos)
        distance_initial_to_target=np.linalg.norm(self.initial_agent_pos-self.target_pos)
        forward_reward=0.0
        if  distance_initial_to_target>distance_agent_to_target:
            forward_reward=(5/distance_agent_to_target)
            self.initial_agent_pos=self.agent_pos*1.0
        #else:
        #    forward_reward=-10#-0.1*np.linalg.norm(self.agent_pos-self.target_pos)

        reward=forward_reward+self.pain#-ANGULAR_FACTOR*np.linalg.norm(np.array(gyr_sensor))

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
            'distance': distance,
            'steps': self.current_step
        }

        #self.viewer.sync()
        self.recorder.record_state()

        return observation, reward, terminated, truncated, info

    def render(self):
        #Render the environment
        # Initialize viewer
        self.recorder.replay_episode()
        """"
        try:
            # Replay episode
            for state in self.recorder.states:
            # Reset to saved state
                self.recorder.data.qpos[:] = state['qpos']
                self.recorder.data.qvel[:] = state['qvel']
                self.recorder.data.time = state['time']

                # Update physics and render
                mujoco.mj_forward(self.recorder.model, self.recorder.data)
                viewer.sync()
        finally:
            pass
    """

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
