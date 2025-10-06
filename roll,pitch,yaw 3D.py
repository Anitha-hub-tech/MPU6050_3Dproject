import sys
import math
import serial
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import deque
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

# ----- CONFIG -----
PORT = 'COM9'   # <- change if needed
BAUD = 115200
WINDOW = 200    # number of samples shown

ser = serial.Serial(PORT, BAUD, timeout=1)

pitch_buf = deque(maxlen=WINDOW)
roll_buf  = deque(maxlen=WINDOW)
yaw_buf   = deque(maxlen=WINDOW)
x_idx     = deque(maxlen=WINDOW)

fig = plt.figure(figsize=(10,6))

# Top: time-series lines
ax1 = fig.add_subplot(2,1,1)
(line_pitch,) = ax1.plot([], [], label="Pitch (°)")
(line_roll,)  = ax1.plot([], [], label="Roll (°)")
(line_yaw,)   = ax1.plot([], [], label="Yaw (°)")
ax1.set_xlim(0, WINDOW)
ax1.set_ylim(-180, 180)
ax1.set_xlabel("Samples")
ax1.set_ylabel("Angle (°)")
ax1.set_title("MPU6050 Pitch (Y), Roll (X), Yaw (Z)")
ax1.legend(loc="upper right")

# Bottom: 3D visualization
ax2 = fig.add_subplot(2,1,2, projection='3d')
ax2.set_xlim([-2,2])
ax2.set_ylim([-2,2])
ax2.set_zlim([-2,2])
ax2.set_title("3D Pyramid Tilt (Pitch, Roll, Yaw)")
ax2.set_box_aspect([1,1,1])

# ----- DEFINE PYRAMID -----
b = 1.0  # base half-length
base = [
    np.array([-b, -b, 0]),
    np.array([ b, -b, 0]),
    np.array([ b,  b, 0]),
    np.array([-b,  b, 0])
]
apex = np.array([0,0,1.5])

# Faces of pyramid (4 sides + base)
faces = [
    [base[0], base[1], apex],
    [base[1], base[2], apex],
    [base[2], base[3], apex],
    [base[3], base[0], apex],
    [base[0], base[1], base[2], base[3]]  # base
]

# Assign colors to each face
face_colors = ['red', 'green', 'blue', 'yellow', 'orange']

# Create Poly3DCollection with different colors
pyramid_poly = Poly3DCollection(faces, facecolors=face_colors, alpha=0.8)
ax2.add_collection3d(pyramid_poly)

# ----- ROTATION LOGIC -----
def rotation_matrix(pitch, roll, yaw):
    p = np.radians(pitch)
    r = np.radians(roll)
    y = np.radians(yaw)

    # Roll = X-axis
    Rx = np.array([[1, 0, 0],
                   [0, np.cos(r), -np.sin(r)],
                   [0, np.sin(r),  np.cos(r)]])

    # Pitch = Y-axis
    Ry = np.array([[ np.cos(p), 0, np.sin(p)],
                   [ 0,         1, 0        ],
                   [-np.sin(p), 0, np.cos(p)]])

    # Yaw = Z-axis
    Rz = np.array([[np.cos(y), -np.sin(y), 0],
                   [np.sin(y),  np.cos(y), 0],
                   [0,          0,         1]])

    # Combined rotation: yaw → pitch → roll
    return Rz @ Ry @ Rx

def update_pyramid(pitch, roll, yaw):
    rot = rotation_matrix(pitch, roll, yaw)
    rotated_faces = []
    for face in faces:
        rotated_faces.append([rot.dot(v) for v in face])
    pyramid_poly.set_verts(rotated_faces)

# ----- SERIAL DATA PARSE -----
def parse_line(line):
    try:
        parts = line.strip().split(',')
        if len(parts) != 3:
            return None, None, None
        pitch = float(parts[0])
        roll  = float(parts[1])
        yaw   = float(parts[2])
        return pitch, roll, yaw
    except:
        return None, None, None

def init():
    line_pitch.set_data([], [])
    line_roll.set_data([], [])
    line_yaw.set_data([], [])
    update_pyramid(0,0,0)
    return (line_pitch, line_roll, line_yaw, pyramid_poly)

def update(frame):
    for _ in range(5):
        raw = ser.readline().decode(errors='ignore')
        if not raw:
            break
        pitch, roll, yaw = parse_line(raw)
        if pitch is None:
            continue
        pitch_buf.append(pitch)
        roll_buf.append(roll)
        yaw_buf.append(yaw)
        x_idx.append(len(x_idx)+1 if x_idx else 1)

    xs = list(range(len(x_idx)))
    line_pitch.set_data(xs, list(pitch_buf))
    line_roll.set_data(xs, list(roll_buf))
    line_yaw.set_data(xs, list(yaw_buf))
    ax1.set_xlim(max(0,len(xs)-WINDOW), max(WINDOW,len(xs)))

    if pitch_buf and roll_buf and yaw_buf:
        update_pyramid(pitch_buf[-1], roll_buf[-1], yaw_buf[-1])

    return (line_pitch, line_roll, line_yaw, pyramid_poly)

ani = animation.FuncAnimation(fig, update, init_func=init, interval=30, blit=False)
plt.tight_layout()
plt.show()
