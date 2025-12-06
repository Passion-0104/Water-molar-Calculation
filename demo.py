from water_mol_calculator import WaterMolCalculator
import matplotlib.pyplot as plt

def demo_calculation():
    """演示程序功能"""
    print("=== 水摩尔数计算器演示 ===\n")
    
    # 创建计算器实例
    calculator = WaterMolCalculator()
    
    # 示例数据 - 5组不同温度范围的测试条件
    demo_data = [
        {
            'name': '20°C to 90°C',
            'h2o_ppm': 500,
            'pressure_bar': 1.013,  # 标准大气压 (Bar)
            'temperature_c': 55,    # 中间温度 (20-90°C范围)
            'total_volume_m3': 0.001  # 1升
        },
        {
            'name': '90°C to 290°C',
            'h2o_ppm': 2000,
            'pressure_bar': 1.013,
            'temperature_c': 190,   # 中间温度 (90-290°C范围)
            'total_volume_m3': 0.002
        },
        {
            'name': '290°C to 500°C',
            'h2o_ppm': 5000,
            'pressure_bar': 1.013,
            'temperature_c': 395,   # 中间温度 (290-500°C范围)
            'total_volume_m3': 0.0015
        },
        {
            'name': '500°C to 550°C',
            'h2o_ppm': 1500,
            'pressure_bar': 2.0,    # 2 Bar
            'temperature_c': 525,   # 中间温度 (500-550°C范围)
            'total_volume_m3': 0.0012
        }
    ]
    
    print("使用以下示例数据进行计算：\n")
    
    # 处理前四组数据
    total_moles_sum = 0
    for i, data in enumerate(demo_data):
        print(f"--- 第 {i+1} 组数据: {data['name']} ---")
        print(f"水含量: {data['h2o_ppm']} ppm")
        print(f"压强: {data['pressure_bar']} Bar")
        print(f"温度: {data['temperature_c']} °C")
        print(f"总体积: {data['total_volume_m3']} m³")
        
        # 将Bar转换为Pa进行计算 (1 Bar = 100,000 Pa)
        pressure_pa = data['pressure_bar'] * 100000
        
        # 计算摩尔数
        temperature_k = data['temperature_c'] + 273.15
        moles, x_h2o, v_h2o = calculator.calculate_moles(
            data['h2o_ppm'],
            pressure_pa,
            temperature_k,
            data['total_volume_m3']
        )
        
        # 累加摩尔数用于第五组
        total_moles_sum += moles
        
        # 保存结果
        calculator.results.append({
            '组别': f'组{i+1}',
            '条件': data['name'],
            '水含量(ppm)': data['h2o_ppm'],
            '压强(Bar)': data['pressure_bar'],
            '压强(Pa)': pressure_pa,
            '温度(°C)': data['temperature_c'],
            '温度(K)': temperature_k,
            '总体积(m³)': data['total_volume_m3'],
            '体积比例': x_h2o,
            '水的体积(m³)': v_h2o,
            '摩尔数(mol)': moles
        })
        
        print(f"计算结果: {moles:.6f} mol")
        print(f"体积比例: {x_h2o:.8f}")
        print(f"水的体积: {v_h2o:.8f} m³\n")
    
    # 添加第五组数据：前四组摩尔量的总和
    print(f"--- 第 5 组数据: Total Sum ---")
    print(f"前四组摩尔量总和: {total_moles_sum:.6f} mol\n")
    
    # 保存第五组结果
    calculator.results.append({
        '组别': '组5',
        '条件': 'Total Sum',
        '水含量(ppm)': '-',
        '压强(Bar)': '-',
        '压强(Pa)': '-',
        '温度(°C)': '-',
        '温度(K)': '-',
        '总体积(m³)': '-',
        '体积比例': '-',
        '水的体积(m³)': '-',
        '摩尔数(mol)': total_moles_sum
    })
    
    # 显示摘要
    calculator.display_summary()
    
    # 保存结果
    calculator.save_results('demo_results.csv')
    
    # 绘制图表
    calculator.plot_results()
    
    print("\n演示完成！")
    print("- 结果已保存到 demo_results.csv")
    print("- 图表已保存为 water_mol_chart.png 和 water_mol_chart.pdf")

if __name__ == "__main__":
    demo_calculation() 