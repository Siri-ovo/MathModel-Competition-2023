import numpy as np 
import pandas as pd
import matplotlib.pyplot as plt

#基本参数
mis_pos1 = np.array([20000,0,2000])#导弹的初始位置
mis_speed1 = 300 #导弹的初始速度(m/s)
ftarget = np.array([0,0,0])#假目标（原点）
mis_dir = (ftarget - mis_pos1) / np.linalg.norm(ftarget - mis_pos1)#导弹的方向向量
true_target = np.array([7,200,0])#真目标位置

#无人机参数
fy_pos = np.array([17800,0,1800])#无人机的初始位置
fy_speed = 120#无人机的速度(m/s)
uni_dir = np.array([-1,0,0])#无人机的方向向量
t_release = 1.5 #投放时间
t_nap = 3.6#间隔时间
t_num= t_release + t_nap#总时间

g = 9.8#重力加速度

#爆炸云团参数
cloud_radius = 10 #云团半径
cloud_speed = 3 #云团速度
cloud_valid_time = 20 #云团有效时间

#计算无人机的投放位置
pos_release = fy_pos + np.array([-fy_speed * t_release,0,0])
print(f"无人机投放位置：{pos_release.round(2)}m")

#计算烟幕弹起爆点
x_det = -fy_speed* t_nap 
z_det = -0.5 * g * t_nap**2
pos_det = pos_release + np.array([x_det,0, z_det])
print(f"烟幕弹起爆点：{pos_det.round(2)}m")

#计算云团的位置
def get_cloud_pos(t):
    if t < t_num:
        return False
    cloud_z = pos_det[2] - cloud_speed * (t - t_num)
    return np.array([pos_det[0],pos_det[1],cloud_z])

#计算导弹的位置
def get_M1_pos(t):
    dir_M1 = ftarget - mis_pos1
    dir_unit = dir_M1 / np.linalg.norm(dir_M1)
    pos = mis_pos1 + mis_speed1 * t * dir_unit
    return pos

#计算真目标和导弹连线到点的距离
def line_distance(p1,p2,m):
    v=p2-p1
    w=m-p1
    s = np.dot(w,v) / np.dot(v,v)
    s_clamped = np.clip(s,0,1)
    proj = p1 + s_clamped * v
    return np.linalg.norm(m-proj)


#判断M1是否被有效遮挡
def is_hit(t):
    if not(t_num <= t <= t_num + cloud_valid_time):
        return False
    cloud_pos = get_cloud_pos(t)
    M1_pos = get_M1_pos(t)
    distance = line_distance(M1_pos,true_target,cloud_pos)
    return distance <= cloud_radius

#模拟云团的有效时间
dt = 0.01
t_valid = np.arange(0,t_num+cloud_valid_time+1,dt)
cover = np.array([is_hit(t) for t in t_valid])

mask = cover.astype(int)
changes = np.diff(mask)
entries = t_valid[1:][changes==1]
exits = t_valid[1:][changes==-1]

if len(entries)>len(exits):
    exits = np.append(exits,t_valid[-1])
if len(entries)<len(exits):
    entries = np.insert(entries,0,t_valid[0])
    
cover_valid = list(zip(entries,exits))
total_time = sum([end - start for start, end in cover_valid])

print(f"总有效遮挡时间：{total_time:.2f}s")

import matplotlib.pyplot as plt  # 确保已有这行导入代码
# 新增：设置中文字体（解决乱码）
plt.rcParams['font.sans-serif'] = ['SimHei', 'PingFang SC', 'Microsoft YaHei']  # 适配不同系统的中文字体
plt.rcParams['axes.unicode_minus'] = False  # 避免负号（如坐标轴负数值）显示为乱码
plt.figure(figsize=(10,6))
plt.plot(t_valid,cover, label='覆盖条形图', color='purple', linewidth=4)
for start, end in cover_valid:
    plt.axvspan(start, end, alpha=0.3, color='blue')
plt.axvline(t_num, color='red', linestyle='--', label='投放时间')
plt.axvline(t_num+cloud_valid_time, color='green', linestyle='--', label='投放时间 + 有效时长')
plt.xlabel('时间（秒）')
plt.ylabel('覆盖显示图')
plt.title('有效覆盖条形图结果')
plt.legend()
plt.grid(True)
plt.savefig('cover_indicator.png', dpi=300)
plt.show()
