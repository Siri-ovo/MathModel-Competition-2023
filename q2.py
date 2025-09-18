import numpy as np
import pandas as pd
import openpyxl
              
g = 9.8  # 重力加速度，m/s²
mis_speed1 = 300  # 导弹速度，m/s
missile_pos1 = np.array([20000, 0, 2000])  # 导弹初始位置 (x, y, z)
true_target = np.array([7,200,0])#真目标位置 = np.array([0, 200, 0])  # 真目标位置
fy_pos = np.array([17800, 0, 1800])  # 无人机初始位置
missile_distance = np.linalg.norm(missile_pos1)  # 导弹到原点的初始距离

def missile_position(t):
    """计算导弹在t时刻的位置"""
    # 导弹朝原点飞行，计算剩余比例
    remaining_ratio = 1 - (mis_speed1 * t) / missile_distance
    if remaining_ratio < 0:  # 导弹已到达原点
        return np.array([0, 0, 0])
    return missile_pos1 * remaining_ratio

def segment_point_distance(p1, p2, m):
    """计算点C到线段MT的最短距离"""
    MT = p2 - p1
    MC = m - p1
    dot_product = np.dot(MC, MT)
    mt_squared = np.dot(MT, MT)

    # 计算投影参数并限制在[0,1]范围内
    t = max(0, min(1, dot_product / mt_squared))
    proj = p1 + t * MT  # 投影点
    return np.linalg.norm(m - proj)

def calculate_effective_time(theta, v, t_release, t_nap):
    """计算有效遮蔽时间"""
    # 检查速度是否在有效范围内
    if not (70 <= v <= 140):
        return 0.0

    t_num = t_release + t_nap  # 起爆时刻
    end_effective = t_num + 20  # 有效时间结束时刻

    # 计算投放时无人机位置
    x_u = fy_pos [0] + v * np.cos(theta) * t_release
    y_u = fy_pos [1] + v * np.sin(theta) * t_release

    # 计算起爆时烟幕弹位置
    x_b = x_u + v * np.cos(theta) * t_nap
    y_b = y_u + v * np.sin(theta) * t_nap
    z_b = fy_pos [2] - 0.5 * g * t_nap ** 2

    # 采样计算有效时间（步长0.1秒）
    dt = 0.1
    total_effective = 0.0

    for t in np.arange(t_num, end_effective + dt, dt):
        s = t - t_num  # 起爆后经过的时间
        # 烟幕云团中心位置
        smoke_center = np.array([x_b, y_b, z_b - 3 * s])
        # 导弹位置
        missile_pos = missile_position(t)
        # 计算距离
        distance = segment_point_distance(missile_pos, true_target, smoke_center)

        if distance <= 10:  # 在有效遮蔽范围内
            total_effective += dt

    return total_effective

# 参数搜索范围（基于前期分析的近似最优值）
theta_range_xy = np.linspace(3.0, 3.2, 20)  # 飞行方向角（弧度）
v_range_xy = np.linspace(70, 80, 11)  # 飞行速度（m/s）
t_release_range_xy = np.linspace(0, 2, 21)  # 投放时刻（s）
t_nap_range_xy = np.linspace(2.0, 3.0, 21)  # 起爆延时（s）

# 搜索最优参数
max_time_xy = 0.0
best_params = None

for theta in theta_range_xy:
    for v1 in v_range_xy:
        for t_release in t_release_range_xy:
            for t_nap in t_nap_range_xy:
                current_time = calculate_effective_time(theta, v1, t_release, t_nap)
                if current_time > max_time_xy:
                    max_time_xy = current_time
                    best_params = (theta, v1, t_release, t_nap)
                    # 打印搜索进度
                    print(f"当前最优: {max_time_xy:.2f}s, 方向: {np.degrees(theta):.1f}°, 速度: {v1:.1f}m/s")

# 输出最优结果
theta, v1, t_release, t_nap = best_params
print("\n===== 最优投放策略 =====")
print(f"最大有效遮蔽时间: {max_time_xy:.2f}秒")
print(f"无人机飞行方向: {np.degrees(theta):.2f}°")
print(f"无人机飞行速度: {v1:.2f}m/s")
print(f"烟幕弹投放时刻: {t_release:.2f}秒")
print(f"烟幕弹起爆延时: {t_nap:.2f}秒")

# 计算起爆点位置
t_num = t_release + t_nap  # 起爆时刻
x_u = fy_pos [0] + v1 * np.cos(theta) * t_release
y_u = fy_pos [1] + v1 * np.sin(theta) * t_release
x_b = x_u + v1 * np.cos(theta) * t_nap
y_b = y_u + v1 * np.sin(theta) * t_nap
z_b = fy_pos [2] - 0.5 * g * t_nap ** 2
print(f"烟幕弹起爆点位置: ({x_b:.2f}, {y_b:.2f}, {z_b:.2f})米")

workbook = openpyxl.Workbook()
sheet = workbook.active

# 写入参数
sheet.cell(row=1, column=1, value= "飞行航向角(θ)")
sheet.cell(row=1, column=2, value= "飞行速度(v)")
sheet.cell(row=1, column=3, value= "投放时刻")
sheet.cell(row=1, column=4, value="起爆延时")
sheet.cell(row=1, column=5, value="最大有效遮蔽时间")
sheet.cell(row=1, column=6, value="起爆点x方向位置")
sheet.cell(row=1, column=7, value="起爆点y方向位置")
sheet.cell(row=1, column=8, value="起爆点z方向位置")
# 写入结果
sheet.cell(row=2, column=1, value= theta)
sheet.cell(row=2, column=2, value= v1)
sheet.cell(row=2, column=3, value= t_release)
sheet.cell(row=2, column=4, value= t_nap)
sheet.cell(row=2, column=5, value= max_time_xy)
sheet.cell(row=2, column=6, value= x_b)
sheet.cell(row=2, column=7, value= y_b)
sheet.cell(row=2, column=8, value= z_b)

workbook.save("result.xlsx")




