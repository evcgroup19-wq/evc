import hat
import time

h = hat.HATv3()

m1 = h.get_motor(1, "left")   # <-- REQUIRED in your case

m1.set(hat.MotorDirection.FORWARD, 200)

time.sleep(3)

m1.set(hat.MotorDirection.RELEASE)