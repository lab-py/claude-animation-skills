"""Analytic check: where do the guide's eyes / face point at key times?
Run: ./bl45.sh -b --factory-startup -P v4_lookcheck.py"""
import os, sys
from math import degrees, atan2, hypot
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v4_mascot as M

print('LOOKCHECK: frame  t    yaw_head yaw_cam  pitch_look pitch_cam  err_yaw err_pitch  lock')
for f in (1, 21, 31, 49, 61, 85, 94, 101, 118, 133, 139, 145, 150, 158, 168):
    t = (f - 1) / 24.0
    c = M.channels(t)
    x, y, z = c['pos']
    cx, cy, cz = M.cam_pos(t)
    horiz = hypot(cx - x, cy - y)
    yaw_cam = degrees(atan2(cx - x, -(cy - y)))
    pitch_cam = degrees(atan2((z + 0.035) - cz, horiz))
    # approximate head orientation including body pitch (root yaw exact) and roll ignored
    look_yaw = c['yaw'] + c['gaze_yaw']
    look_pitch = c['pitch'] + c['gaze_pitch']
    print('%3d  %5.2f  %7.2f %7.2f  %9.2f %9.2f  %7.2f %8.2f  %5.2f' % (
        f, t, c['yaw'], yaw_cam, look_pitch, pitch_cam, look_yaw - yaw_cam, look_pitch - pitch_cam,
        M.smooth((t - M.T_TURN0) / (M.T_TURN1 - M.T_TURN0)) if t > M.T_TURN0 else 0.0))
