from gym_enviroment_AudacIA_six_leggedRobot_vreal import Spider
import time
# Clase del robot araña
class SpiderBot:
    def __init__(self):
        self.legs = {
            "front_left": [90, 90, 90],
            "front_right": [90, 90, 90],
            "middle_left": [90, 90, 90],
            "middle_right": [90, 90, 90],
            "back_left": [90, 90, 90],
            "back_right": [90, 90, 90]
            
        }
        self.legs_pass = {
            "front_left": [90, 90, 90],
            "front_right": [90, 90, 90],
            "middle_left": [90, 90, 90],
            "middle_right": [90, 90, 90],
            "back_left": [90, 90, 90],
            "back_right": [90, 90, 90]
            
        }
    def action_leg(self):
            self.action=[self.legs["front_left"][0],self.legs["front_left"][1],self.legs["front_left"][2],
                     self.legs["front_right"][0],self.legs["front_right"][1],self.legs["front_right"][2],
                     self.legs["middle_left"][0],self.legs["middle_left"][1],self.legs["middle_left"][2],
                     self.legs["middle_right"][0],self.legs["middle_right"][1],self.legs["middle_right"][2],
                     self.legs["back_left"][0],self.legs["back_left"][1],self.legs["back_left"][2],
                     self.legs["back_right"][0],self.legs["back_right"][1],self.legs["back_right"][2]]


    def move_leg(self, leg_name, angles):
        if leg_name in self.legs:
            #from
            #middle
            #back
            self.legs[leg_name][0]=angles[0]
            self.legs[leg_name][1]=angles[1]
            self.legs[leg_name][2]=angles[2]
            self.action_leg()
        else:
            print("Error: Nombre de pata no válido")


    def actionzsequence(self,time_step=None):
        #self.move_all_legs([90, 90 , 90])
        #time.sleep(1)
        print("Ajustando postura...")
        bot.move_leg("middle_right", [90, 90, 50])
        bot.move_leg("back_right", [90, 90, 50])
        bot.move_leg("front_right", [90, 90, 50])
        bot.move_leg("back_left", [90, 90, 110])
        bot.move_leg("middle_left", [130, 90, 90])
        total_time_step=0
        if time_step is not None:           
            while total_time_step<=1:
                total_time_step+=time_step

        #time.sleep(0.5)
        print("¡Alerta! Se detectó algo cerca.")
        print("Realizando saludo...")
        for _ in range(4):
            bot.move_leg("front_left", [60, 0, 180])
            #time.sleep(0.075)
            bot.move_leg("front_left", [120, 0, 180])
            #time.sleep(0.075)
        self.move_all_legs([90, 90 , 90])
        #time.sleep(0.5)
        print("Relajando servos...")
        bot.servo.relax()
        print("Rutina terminada, regresando a estado de reposo.")

"""

env=Spider()
env.IP="192.168.193.104"
env.PORT=5000
env.terminate_step=100

observation, info = env.reset(seed=42)
print(observation)
print("Todo bien Todo bien")



if __name__ == "__main__":
    bot = SpiderBot()

    print("La araña se levanta...")
    #bot.move_all_legs([90, 90, 90])
    #time.sleep(0.12)

    print("Ajustando postura...")
    bot.move_leg("middle_right", [90, 90, 50])
    bot.move_leg("back_right", [90, 90, 50])
    bot.move_leg("front_right", [90, 90, 50])
    bot.move_leg("back_left", [90, 90, 110])
    bot.move_leg("middle_left", [130, 90, 90])
    observation, reward, terminated, truncated, info=env.step(bot.action)
    #time.sleep(0.12)

    print("Realizando un pequeño baile...")
    for _ in range(3):
        bot.move_leg("front_left", [70, 80, 90])
        bot.move_leg("front_right", [110, 100, 90])
        observation, reward, terminated, truncated, info=env.step(bot.action)
        print(bot.action)
        #time.sleep(0.075)
        bot.move_leg("front_left", [110, 100, 90])
        bot.move_leg("front_right", [70, 80, 90])
        observation, reward, terminated, truncated, info=env.step(bot.action)
        print(bot.action)
        #time.sleep(0.075)

    print("Realizando saludo...")
    for _ in range(4):
        bot.move_leg("front_left", [60, 5, 170])
        observation, reward, terminated, truncated, info=env.step(bot.action)
        print(bot.action)
        #time.sleep(0.035)
        bot.move_leg("front_left", [120, 5, 170])
        observation, reward, terminated, truncated, info=env.step(bot.action)
        print(bot.action)
        #time.sleep(0.035)

    print("Regresando a la posición original...")
    #bot.move_all_legs([90, 90, 90])
    print(bot.action)
    #time.sleep(0.10)

    print("Relajando servos...")
    #bot.servo.relax()
    observation, info = env.reset(seed=42)
    print("La araña está en reposo...")

"""