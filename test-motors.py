import time


from pyPacketSabertooth import PacketSabertooth
address = 128
port = '/dev/tty.usbserial-A5069RR4'

with PacketSabertooth(port, baud_rate=9600) as st:
  # st.stop()
  # st.motor(2, 100)
  st.turn(0)
  st.drive(50)
  time.sleep(2)
  st.drive(0)quit
  st.turn(100)
  time.sleep(2)
  st.stop()

def basicMotorTest():
  st.motor(1, 50)
  st.motor(2, 50)
  time.sleep(2)
  st.motor(1, 0)
  st.motor(2, 0)

def turnTest():
  st.turn(-70)
  st.drive(-100)
  time.sleep(1)
  st.stop()
  st.turn(70)
  st.drive(100)
  time.sleep(1)
  st.stop()
