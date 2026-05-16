#!/usr/bin/env python2

import sys
import os
from motorScripts.motorDriver import *
from encoderScripts.encoderDriver import WheelEncoderDriver
from multiprocessing import Process, Manager

from time import sleep
import numpy as np
import matplotlib.pyplot as plt

def run_encoder(shared_dict, pin_r=18, pin_l=19):
    encoder_r = WheelEncoderDriver(pin_r)
    encoder_l = WheelEncoderDriver(pin_l)

    while True:
        shared_dict['ticks_r'] = encoder_r._ticks
        shared_dict['ticks_l'] = encoder_l._ticks
        sleep(0.05)

def clamp(value, min_value=-1.0, max_value=1.0):
    return max(min_value, min(value, max_value))

if __name__ == '__main__':
    dt = 1  # Time interval to measure speed

    manager = Manager()
    shared_data = manager.dict()
    shared_data['ticks_r'] = 0
    shared_data['ticks_l'] = 0

    encoder_process = Process(target=run_encoder, args=(shared_data,))
    encoder_process.start()

    motor = DaguWheelsDriver()

    try:
        print("Measuring speed vs. voltage (PWM duty cycle)...")
        print("Voltage\t\tSpeed_R\t\tSpeed_L")

        voltages = np.linspace(-1.0, 1.0, num=20)
        speeds_r = []
        speeds_l = []

        for voltage in voltages:
            motor.set_wheels_speed(left=voltage, right=voltage)

            # Wait for motor to stabilize
            sleep(2.0)

            # Record initial ticks
            start_r = shared_data['ticks_r']
            start_l = shared_data['ticks_l']
            sleep(dt)
            end_r = shared_data['ticks_r']
            end_l = shared_data['ticks_l']

            # Calculate ticks per second
            ticks_r = (end_r - start_r) / dt
            ticks_l = (end_l - start_l) / dt


            print('{:.2f}\t\t{:.2f}\t\t{:.2f}'.format(voltage, ticks_r, ticks_l))
            speeds_r.append(ticks_r)
            speeds_l.append(ticks_l)

        motor.set_wheels_speed(left=0, right=0)

        # Plotting
        plt.figure()
        plt.plot(voltages, speeds_r, marker='o', label='Right Motor')
        plt.plot(voltages, speeds_l, marker='s', label='Left Motor')
        plt.title("Speed vs Voltage (PWM duty cycle)")
        plt.xlabel("Voltage (duty cycle)")
        plt.ylabel("Speed (ticks/sec)")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig("/home/jetbot/EVC/testScripts/tofScripts/speed_vs_voltage.png", dpi=300) 
        
    except KeyboardInterrupt:
        print("Interrupted by user.")

    finally:
        motor.close()
        encoder_process.terminate()
        encoder_process.join()