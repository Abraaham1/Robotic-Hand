"""
Robotic Hand Control
Author: Abdulrahman
Description: Controls a robotic hand using Arduino via serial communication
"""

import cv2
import mediapipe as mp
import serial
import time
import math

arduino = serial.Serial('COM3', 115200)
time.sleep(2)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

MAX_THUMB = 100  
MAX_FINGER = 80  

def get_angle(a, b, c, max_curl=80):
    ax, ay = a.x, a.y
    bx, by = b.x, b.y
    cx, cy = c.x, c.y

    v1 = (ax - bx, ay - by)
    v2 = (cx - bx, cy - by)

    dot = v1[0]*v2[0] + v1[1]*v2[1]
    mag1 = math.sqrt(v1[0]**2 + v1[1]**2)
    mag2 = math.sqrt(v2[0]**2 + v2[1]**2)

    if mag1 * mag2 == 0:
        return 0

    angle = math.degrees(math.acos(dot / (mag1 * mag2)))

    mapped = int((180 - angle) * max_curl / 180)
    mapped = max(0, min(max_curl, mapped))

    return mapped

while True:
    success, frame = cap.read()
    if not success:
        continue

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        lm = result.multi_hand_landmarks[0].landmark

        thumb  = get_angle(lm[2],  lm[3],  lm[4], MAX_THUMB)
        index  = get_angle(lm[5],  lm[6],  lm[8], MAX_FINGER)
        middle = get_angle(lm[9],  lm[10], lm[12], MAX_FINGER)
        ring   = get_angle(lm[13], lm[14], lm[16], MAX_FINGER)
        pinky  = get_angle(lm[17], lm[18], lm[20], MAX_FINGER)

        packet = f"{thumb},{index},{middle},{ring},{pinky}\n"
        arduino.write(packet.encode())

        mp_draw.draw_landmarks(frame, result.multi_hand_landmarks[0], mp_hands.HAND_CONNECTIONS)

    cv2.imshow("Hand Tracking", frame)
    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
